"""An agent's tool loop, as docs/validation.md ("A tool loop") describes.

Run on rank 0 against the loopback API. Three requests of one conversation, not streamed, at temperature 0
and effort low, each offering one tool, `read_file`: the user asks for a file's first word (the reply must
call the tool), the tool's result goes back (the reply answers), and a next user message asks for its last
word. The system message carries numbered notes, so the conversation spans several of the engine's
2,048-row prompt chunks; each row's `cached` says how much of a request's prompt the prompt cache gave, as
the later requests resume the earlier ones' prompts. The engine keeps special tokens in a reply's text, and
the checkpoints' EOS ids end a reply at `<|user|>` and `<|observation|>` but not at `<|assistant|>`, so a
reply that writes it goes on; each row names the chat template's turn tokens its content or
reasoning carries. Exit 0 when the first reply calls read_file, no reply carries a turn token and none ends
for length; 1 otherwise. The cached tokens and whether the answers name the expected words are recorded,
not judged.

    python -m glm53_tf agent-turns --out ../records/<run>/agent.jsonl

Environment: BASE (default http://127.0.0.1:8095), MODEL (default glm-tf), TENSORFOLD_API_KEY (sent as
the bearer token when set).
"""

import argparse
import json
import os
import sys

from . import client

BASE = os.environ.get("BASE", "http://127.0.0.1:8095")
MODEL = os.environ.get("MODEL", "glm-tf")
# What tool-eval-bench's invocation in docs/validation.md gives a reply.
MAX_TOKENS = 4096
TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "read_file",
            "description": "Read a text file and return its contents.",
            "parameters": {
                "type": "object",
                "properties": {"path": {"type": "string"}},
                "required": ["path"],
            },
        },
    }
]
NOTES = "\n".join(
    f"Note {i}: shelf {i % 9} of the seed store holds jar {i}, labelled with its harvest week"
    " and kept below the north window."
    for i in range(300)
)
SYSTEM = (
    "You are a terse assistant with one tool, read_file. Notes you may ignore:\n"
    + NOTES
)
FILE = "Barley ripens late in the northern valley, and the granary fills by the first frost."
FIRST = (
    "Read the file field-notes.txt with read_file, then tell me its first word only."
)
NEXT = "And its last word? Reply with the word only."
EXPECTED = {2: "barley", 3: "frost"}
TURN_TOKENS = ("<|assistant|>", "<|user|>", "<|observation|>", "<|system|>")
KEPT = ("prefill_seconds", "time_to_first_token", "token_sha256")


def ask(messages):
    body = {
        "model": MODEL,
        "stream": False,
        "temperature": 0,
        "max_tokens": MAX_TOKENS,
        "reasoning_effort": "low",
        "messages": messages,
        "tools": TOOLS,
    }
    # long-input's /tokenize bound: a prompt of a few chunks answers in seconds
    with client.send(BASE + "/v1/chat/completions", body, 600) as r:
        return json.load(r)


def row(turn, reply):
    choice = reply["choices"][0]
    message = choice["message"]
    usage = reply.get("usage") or {}
    text = (message.get("content") or "") + (message.get("reasoning_content") or "")
    content = message.get("content")
    word = EXPECTED.get(turn)
    return {
        "turn": turn,
        "prompt_tokens": usage.get("prompt_tokens"),
        "cached": client.cached(usage),
        "completion_tokens": usage.get("completion_tokens"),
        "finish_reason": choice.get("finish_reason"),
        "tool_calls": [c["function"]["name"] for c in message.get("tool_calls") or []],
        "content": content,
        "found": None if word is None else word in (content or "").lower(),
        "turn_tokens": [t for t in TURN_TOKENS if t in text],
        "tensorfold": {
            k: v for k, v in (reply.get("tensorfold") or {}).items() if k in KEPT
        },
    }


def main(argv=None):
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("--out", help="a JSONL file that receives the rows")
    args = parser.parse_args(argv)
    messages = [
        {"role": "system", "content": SYSTEM},
        {"role": "user", "content": FIRST},
    ]
    rows = []
    reply = ask(messages)
    rows.append(row(1, reply))
    calls = reply["choices"][0]["message"].get("tool_calls") or []
    if "read_file" in rows[0]["tool_calls"]:
        call = calls[0]
        messages += [
            {"role": "assistant", "content": "", "tool_calls": calls},
            {"role": "tool", "tool_call_id": call["id"], "content": FILE},
        ]
        reply = ask(messages)
        rows.append(row(2, reply))
        messages += [
            {"role": "assistant", "content": rows[1]["content"] or ""},
            {"role": "user", "content": NEXT},
        ]
        rows.append(row(3, ask(messages)))
    for r in rows:
        line = json.dumps(r, ensure_ascii=False)
        if args.out:
            with open(args.out, "a", encoding="utf-8") as f:
                f.write(line + "\n")
        print(line, flush=True)
    good = (
        len(rows) == 3
        and not any(r["turn_tokens"] for r in rows)
        and all(r["finish_reason"] != "length" for r in rows)
    )
    return 0 if good else 1


if __name__ == "__main__":
    sys.exit(main())
