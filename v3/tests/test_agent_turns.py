import contextlib
import io
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from glm53_tf import agent_turns, client
from tests.fakes import SHA, Reply

BLOCK = {"prefill_seconds": 2.5, "time_to_first_token": 2.6, "token_sha256": SHA}
CALL = {
    "id": "call_1",
    "type": "function",
    "function": {"name": "read_file", "arguments": '{"path": "field-notes.txt"}'},
}


def reply(content, tool_calls=None, finish="stop", cached=0, prompt=9000):
    message = {"role": "assistant", "content": content, "reasoning_content": "look"}
    if tool_calls:
        message["tool_calls"] = tool_calls
    return {
        "choices": [{"message": message, "finish_reason": finish}],
        "usage": {
            "prompt_tokens": prompt,
            "completion_tokens": 12,
            "prompt_tokens_details": {"cached_tokens": cached},
        },
        "tensorfold": BLOCK,
    }


GOOD = [
    reply(None, [CALL], "tool_calls", 0, 9000),
    reply("Barley", None, "stop", 8192, 9100),
    reply("frost", None, "stop", 8192, 9120),
]


def run(replies, argv=(), sent=None, auth=None):
    """Run main() against canned replies, one per request; return (exit status, printed rows)."""
    sent = [] if sent is None else sent
    auth = [] if auth is None else auth
    queue = list(replies)

    def urlopen(req, timeout=None):
        sent.append((req.full_url, json.loads(req.data)))
        auth.append(req.get_header("Authorization"))
        return Reply([json.dumps(queue.pop(0)).encode()])

    out = io.StringIO()
    with (
        patch.object(client.urllib.request, "urlopen", urlopen),
        contextlib.redirect_stdout(out),
    ):
        status = agent_turns.main(list(argv))
    return status, [json.loads(line) for line in out.getvalue().splitlines()]


class ConversationTests(unittest.TestCase):
    def test_three_requests_of_one_conversation(self):
        sent = []
        status, rows = run(GOOD, sent=sent)
        self.assertEqual(status, 0)
        self.assertEqual(len(sent), 3)
        for url, body in sent:
            self.assertTrue(url.endswith("/v1/chat/completions"))
            self.assertEqual(
                {k: body[k] for k in ("stream", "temperature", "reasoning_effort")},
                {"stream": False, "temperature": 0, "reasoning_effort": "low"},
            )
            # tool-eval-bench's reply cap in docs/validation.md
            self.assertEqual(body["max_tokens"], 4096)
            self.assertEqual(body["tools"], agent_turns.TOOLS)
        first, second, third = (body["messages"] for _, body in sent)
        self.assertEqual([m["role"] for m in first], ["system", "user"])
        # the tool's result answers the call by its id, after the call itself
        self.assertEqual(second[:2], first)
        self.assertEqual(second[2]["tool_calls"], [CALL])
        self.assertEqual(
            second[3],
            {"role": "tool", "tool_call_id": "call_1", "content": agent_turns.FILE},
        )
        # the next user message follows the answer: the earlier turns are its prefix
        self.assertEqual(third[:4], second)
        self.assertEqual(third[4], {"role": "assistant", "content": "Barley"})
        self.assertEqual(third[5]["role"], "user")

    def test_each_row_carries_its_turns_tokens_and_cache(self):
        _, rows = run(GOOD)
        self.assertEqual([r["turn"] for r in rows], [1, 2, 3])
        self.assertEqual([r["cached"] for r in rows], [0, 8192, 8192])
        self.assertEqual([r["prompt_tokens"] for r in rows], [9000, 9100, 9120])
        self.assertEqual(rows[0]["tool_calls"], ["read_file"])
        self.assertEqual([r["found"] for r in rows], [None, True, True])
        self.assertEqual([r["turn_tokens"] for r in rows], [[], [], []])
        self.assertEqual(rows[1]["tensorfold"], BLOCK)

    def test_a_row_keeps_the_blocks_timings_and_token_hash_alone(self):
        wide = reply("Barley", None, "stop", 8192, 9100)
        wide["tensorfold"] = {**BLOCK, "engine": "tensorfold-native", "drafts": 3}
        _, rows = run([GOOD[0], wide, GOOD[2]])
        self.assertEqual(rows[1]["tensorfold"], BLOCK)


class VerdictTests(unittest.TestCase):
    def test_a_turn_token_as_text_exits_1_and_is_named(self):
        for token in ("<|assistant|>", "<|user|>", "<|observation|>", "<|system|>"):
            for field in ("content", "reasoning_content"):
                with self.subTest(token=token, field=field):
                    bad = reply("Barley", None, "stop", 8192, 9100)
                    bad["choices"][0]["message"][field] = f"Barley{token}Barley"
                    status, rows = run([GOOD[0], bad, GOOD[2]])
                    self.assertEqual(status, 1)
                    self.assertEqual(rows[1]["turn_tokens"], [token])

    def test_the_answers_words_and_the_cache_are_recorded_not_judged(self):
        status, rows = run(
            [
                GOOD[0],
                reply("Oats", None, "stop", 0, 9100),
                reply("spring", None, "stop", 0, 9120),
            ]
        )
        self.assertEqual(status, 0)
        self.assertEqual([r["found"] for r in rows], [None, False, False])
        self.assertEqual([r["cached"] for r in rows], [0, 0, 0])

    def test_no_tool_call_first_ends_the_run_with_1(self):
        sent = []
        status, rows = run([reply("I cannot read files.")], sent=sent)
        self.assertEqual((status, len(sent), len(rows)), (1, 1, 1))
        self.assertEqual(rows[0]["tool_calls"], [])

    def test_a_reply_cut_for_length_exits_1(self):
        status, _ = run([GOOD[0], GOOD[1], reply("fro", None, "length", 8192, 9120)])
        self.assertEqual(status, 1)

    def test_out_appends_every_row(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d, "agent.jsonl")
            path.write_text('{"earlier": 1}\n', encoding="utf-8")
            _, rows = run(GOOD, ["--out", str(path)])
            kept = [
                json.loads(x) for x in path.read_text(encoding="utf-8").splitlines()
            ]
        self.assertEqual(kept, [{"earlier": 1}, *rows])


class ApiKeyTests(unittest.TestCase):
    def test_with_a_key_every_request_carries_it(self):
        auth = []
        with patch.dict(os.environ, {"TENSORFOLD_API_KEY": "k1"}):
            run(GOOD, auth=auth)
        self.assertEqual(auth, ["Bearer k1"] * 3)

    def test_without_a_key_no_request_carries_one(self):
        auth = []
        with patch.dict(os.environ):
            os.environ.pop("TENSORFOLD_API_KEY", None)
            run(GOOD, auth=auth)
        self.assertEqual(auth, [None] * 3)


if __name__ == "__main__":
    unittest.main()
