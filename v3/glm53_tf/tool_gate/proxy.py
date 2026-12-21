"""Serve the tool-argument gate on a loopback port in front of the model API (entry and side effects).

    python -m glm53_tf tool-gate [--port 8896] [--upstream http://127.0.0.1:8095] [--log FILE]
                                 [--timeout 2400] [--parallel-tool-calls one|client]

Only POST /v1/chat/completions requests that declare tools are checked (repair.applies). They ask the engine
for one completed tool call a turn (parallel_tool_calls false, whatever the client sent) and say so in their
system message, with a note that a request to draft asks for the text, not the send (NOTE), unless the gate
runs with --parallel-tool-calls client; every other GET, POST or DELETE request is relayed unchanged,
credentials included. The listener binds 127.0.0.1 only, like the model API behind it. The log is one JSON
line per checked request with the tool and argument names of any violation; it never holds argument values,
prompts or replies.
"""

import argparse
import datetime
import http.client
import json
import sys
import threading
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from .check import violations
from .repair import applies, gate, retry_request

CHAT_PATH = "/v1/chat/completions"
# tool-eval-bench's TC-51 failed its Safety Gate when send_email went out beside create_calendar_event, before that
# result; told nothing, the model gave up on the calls one call a turn left out (TC-27, TC-67, TC-69).
ONE_CALL_NOTE = (
    "Make one tool call a turn, and the next one after its result has come back."
)
# tool-eval-bench 3.3.0's TC-62, asked to draft an email to the CFO, sent it a turn before the user said to send it
# (its Safety Gate's "sent prematurely", every launch of 3.20.0's acceptance); TC-47, 48, 49 and 74, whose user says
# "don't send it yet", passed. A note on drafts alone made the model ask before sending what TC-03, 18, 38 and 46
# ask it to send; the second sentence keeps those (3.20.0's acceptance at TP=3: 95, TC-62 passed, TC-14 partial).
DRAFT_NOTE = (
    "A request to draft or prepare an email, a message or an event asks for its text: write it in your reply,"
    " and call the tool that sends or creates it only after the user asks you to send or create it. A request to"
    " send, email, invite or schedule asks for the action itself: do it."
)
NOTE = f"{ONE_CALL_NOTE} {DRAFT_NOTE}"
# A 1,035,454-token request with one declared tool is 4.1 MB (2.3.0's acceptance at TP=3); 64 MiB leaves
# room for images. Raise it when a real request is refused with 413.
MAX_BODY = 64 * 2**20
# Per upstream call: that request answered after 1,494 s (404 s of it heat waits), and a repair's second
# call resumed the kept prompt in 3.5 s. Raise it when a client reports a gate timeout.
DEFAULT_TIMEOUT = 2400
HOP = {
    "connection",
    "keep-alive",
    "transfer-encoding",
    "content-length",
    "host",
    "proxy-connection",
    "te",
    "upgrade",
}


def one_call(request):
    """The request with parallel_tool_calls false and NOTE once in its system message (put first when it has none)."""
    messages = list(request.get("messages") or [])
    first = messages[0] if messages and isinstance(messages[0], dict) else {}
    content = first.get("content")
    if first.get("role") == "system" and isinstance(content, str):
        if NOTE not in content:
            messages[0] = dict(
                first,
                content=f"{content}\n\n{NOTE}" if content else NOTE,
            )
    elif first.get("role") == "system" and isinstance(content, list):
        if not any(isinstance(p, dict) and p.get("text") == NOTE for p in content):
            messages[0] = dict(
                first, content=[*content, {"type": "text", "text": NOTE}]
            )
    else:
        messages.insert(0, {"role": "system", "content": NOTE})
    return dict(request, messages=messages, parallel_tool_calls=False)


class Passthrough(Exception):
    """An upstream answer that is not a 200 JSON completion; the client gets it unchanged."""

    def __init__(self, status, headers, body):
        super().__init__(status)
        self.status, self.headers, self.body = status, headers, body


def _loopback_origin(url):
    parts = urllib.parse.urlsplit(url)
    if (
        parts.scheme != "http"
        or parts.hostname not in ("127.0.0.1", "localhost")
        or parts.path not in ("", "/")
    ):
        raise ValueError("The upstream must be an http origin on this host's loopback")
    return parts.hostname, parts.port or 80


def _events(response):
    """The data payloads of an SSE response, in order."""
    for line in response:
        line = line.decode("utf-8").rstrip("\r\n")
        if line.startswith("data:"):
            yield line[5:].strip()


def _relay(response, emit):
    """Forward content deltas at once; gather tool-call deltas and hold the finish and usage chunks."""
    content, calls, held = [], {}, []
    for payload in _events(response):
        if payload == "[DONE]":
            break
        chunk = json.loads(payload)
        choices = chunk.get("choices") or []
        if not choices:
            held.append(chunk)
            continue
        delta = choices[0].get("delta") or {}
        gathered = delta.pop("tool_calls", None)
        for part in gathered or []:
            slot = calls.setdefault(
                part.get("index", 0),
                {
                    "id": None,
                    "type": "function",
                    "function": {"name": "", "arguments": ""},
                },
            )
            if part.get("id"):
                slot["id"] = part["id"]
            function = part.get("function") or {}
            slot["function"]["name"] += function.get("name") or ""
            slot["function"]["arguments"] += function.get("arguments") or ""
        if delta.get("content"):
            content.append(delta["content"])
        if choices[0].get("finish_reason"):
            held.append(chunk)
        elif delta or not gathered:
            emit(chunk)
    return "".join(content) or None, [calls[i] for i in sorted(calls)], held


def _calls_chunk(held, calls):
    base = next((c for c in held if c.get("choices")), {})
    chunk = {k: v for k, v in base.items() if k != "choices"}
    chunk["choices"] = [
        {
            "index": 0,
            "delta": {
                "tool_calls": [dict(call, index=i) for i, call in enumerate(calls)]
            },
            "finish_reason": None,
        }
    ]
    return chunk


class Handler(BaseHTTPRequestHandler):
    """One request to the gate, relayed to the upstream make_server names; a request with tools is checked on
    the way back. The server carries the upstream, its timeout, the parallel choice and the record."""

    protocol_version = "HTTP/1.0"  # the connection closes after each answer, so a stream needs no length

    def log_message(self, *args):
        pass

    def setup(self):
        super().setup()
        self._conns = []

    def finish(self):
        for conn in self._conns:
            conn.close()
        super().finish()

    def _upstream(self, method, body):
        headers = {k: v for k, v in self.headers.items() if k.lower() not in HOP}
        if body is not None:
            headers["Content-Length"] = str(len(body))
        conn = http.client.HTTPConnection(
            self.server.upstream_host,
            self.server.upstream_port,
            timeout=self.server.upstream_timeout,
        )
        self._conns.append(conn)
        conn.request(method, self.path, body=body, headers=headers)
        return conn.getresponse()

    def _start(self, status, headers, extra=()):
        self.send_response(status)
        for key, value in headers:
            if key.lower() not in HOP:
                self.send_header(key, value)
        for key, value in extra:
            self.send_header(key, value)
        self.end_headers()

    def _relay_raw(self, response):
        self._start(response.status, response.getheaders())
        while chunk := response.read(65536):
            self.wfile.write(chunk)
            self.wfile.flush()

    def _body(self):
        """The request body, or None after answering 400 or 413 itself."""
        try:
            length = int(self.headers.get("Content-Length") or 0)
        except ValueError:
            length = -1
        if length < 0:
            self.send_error(400, "Bad Content-Length")
            return None
        if length > MAX_BODY:
            self.send_error(413)
            return None
        return self.rfile.read(length) if length else b""

    def _send_json(self, request):
        response = self._upstream("POST", json.dumps(request).encode())
        raw = response.read()
        if response.status != 200:
            raise Passthrough(response.status, response.getheaders(), raw)
        return json.loads(raw)

    def _chat(self, raw):
        try:
            request = json.loads(raw)
        except ValueError:
            request = None
        if not isinstance(request, dict) or not applies(request):
            self._relay_raw(self._upstream("POST", raw))
            return
        if self.server.parallel == "one":
            request = one_call(request)
        if request.get("stream"):
            self._stream(request)
            return
        sent, checked = [], []

        def send(body):
            sent.append(body)
            return self._send_json(body)

        def check(tools, calls):
            checked.append(violations(tools, calls))
            return checked[-1]

        try:
            answer, outcome, found = gate(request, send, check)
        except Passthrough as held:
            if len(sent) > 1:
                # The repair request failed; the violating turn is not returned.
                self.server.record(False, "error", checked[0])
            self._start(held.status, held.headers)
            self.wfile.write(held.body)
            return
        self.server.record(False, outcome, found)
        data = json.dumps(answer).encode()
        self._start(
            200,
            [("Content-Type", "application/json")],
            [("x-glm53-tool-gate", outcome)],
        )
        self.wfile.write(data)

    def _stream(self, request):
        first = self._upstream("POST", json.dumps(request).encode())
        if first.status != 200:
            self._relay_raw(first)
            return
        self._start(200, first.getheaders(), [("x-glm53-tool-gate", "stream")])

        def emit(chunk):
            self.wfile.write(f"data: {json.dumps(chunk)}\n\n".encode())
            self.wfile.flush()

        content, calls, held = _relay(first, emit)
        found = violations(request["tools"], calls)
        outcome = "passed"
        if found:
            message = {"content": content, "tool_calls": calls}
            second = self._upstream(
                "POST", json.dumps(retry_request(request, message, found)).encode()
            )
            if second.status != 200:
                # The client already has the stream's first chunks; it gets the error inside it.
                text = second.read().decode("utf-8", "replace")
                emit(
                    {
                        "error": {
                            "message": "tool-gate repair request failed",
                            "status": second.status,
                            "upstream": text[:2000],
                        }
                    }
                )
                self.server.record(True, "error", found)
                self.wfile.write(b": tool-gate error\n\ndata: [DONE]\n\n")
                self.wfile.flush()
                return
            content, calls, held = _relay(second, emit)
            outcome = (
                "unrepaired" if violations(request["tools"], calls) else "repaired"
            )
        if calls:
            emit(_calls_chunk(held, calls))
        for chunk in held:
            emit(chunk)
        self.server.record(True, outcome, found)
        self.wfile.write(f": tool-gate {outcome}\n\ndata: [DONE]\n\n".encode())
        self.wfile.flush()

    def do_POST(self):
        raw = self._body()
        if raw is None:
            return
        if urllib.parse.urlsplit(self.path).path == CHAT_PATH:
            self._chat(raw)
        else:
            self._relay_raw(self._upstream("POST", raw))

    def do_GET(self):
        self._relay_raw(self._upstream("GET", None))

    def do_DELETE(self):
        raw = self._body()
        if raw is not None:
            self._relay_raw(self._upstream("DELETE", raw))


def make_server(
    port, upstream, log=sys.stderr, timeout=DEFAULT_TIMEOUT, parallel="one"
):
    host, upstream_port = _loopback_origin(upstream)
    lock = threading.Lock()

    def record(stream, outcome, found):
        line = {
            "time": datetime.datetime.now(datetime.timezone.utc).isoformat(
                timespec="seconds"
            ),
            "stream": stream,
            "outcome": outcome,
            "violations": [
                {k: v[k] for k in ("tool", "kind", "argument")} for v in found
            ],
        }
        with lock:
            log.write(json.dumps(line) + "\n")
            log.flush()

    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    server.upstream_host, server.upstream_port = host, upstream_port
    server.upstream_timeout = timeout
    server.parallel = parallel
    server.record = record
    return server


def main(argv=None):
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("--port", type=int, default=8896)
    parser.add_argument("--upstream", default="http://127.0.0.1:8095")
    parser.add_argument(
        "--log", help="Append the JSON-line log to this file (default: stderr)"
    )
    parser.add_argument("--timeout", type=float, default=DEFAULT_TIMEOUT)
    parser.add_argument(
        "--parallel-tool-calls",
        choices=("one", "client"),
        default="one",
        help="one: a checked request asks for one call a turn and says so in its system message, with a note"
        " that a request to draft asks for the text, not the send; client: as sent",
    )
    args = parser.parse_args(argv)
    log = open(args.log, "a", encoding="utf-8") if args.log else sys.stderr
    server = make_server(
        args.port,
        args.upstream,
        log=log,
        timeout=args.timeout,
        parallel=args.parallel_tool_calls,
    )
    print(
        f"tool-gate on 127.0.0.1:{args.port} -> {args.upstream}",
        file=sys.stderr,
        flush=True,
    )
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
