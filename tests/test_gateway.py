import json
import tempfile
import unittest
from pathlib import Path

from llmaudit.gateway import AuditedGateway, prompt_digest
from llmaudit.provider import FakeProvider, Request
from llmaudit.verify import verify

SECRET_PROMPT = "my card is 4111 1111 1111 1111"


class GatewayTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "audit.jsonl"
        self.ticks = iter([0.0, 0.25, 1.0, 1.5])

    def gateway(self, script):
        return AuditedGateway(FakeProvider(script), self.path, clock=lambda: next(self.ticks), new_id=lambda: "gen-1")

    def entries(self):
        return [json.loads(line) for line in self.path.read_text().splitlines()]

    def test_success_is_logged_with_latency_and_digest(self):
        self.gateway(["hello there"]).complete(Request("m", SECRET_PROMPT), correlation_id="req-7")
        (entry,) = self.entries()
        self.assertEqual(entry["correlation_id"], "req-7")
        self.assertEqual(entry["outcome"], "ok")
        self.assertEqual(entry["latency_ms"], 250)
        self.assertEqual(entry["prompt_sha256"], prompt_digest(SECRET_PROMPT))

    def test_prompt_and_reply_text_are_never_written(self):
        self.gateway(["hello there"]).complete(Request("m", SECRET_PROMPT))
        raw = self.path.read_text()
        self.assertNotIn("4111", raw)
        self.assertNotIn("hello there", raw)

    def test_failure_is_logged_and_still_raised(self):
        gateway = self.gateway([TimeoutError("slow")])
        with self.assertRaises(TimeoutError):
            gateway.complete(Request("m", "p"))
        (entry,) = self.entries()
        self.assertEqual((entry["outcome"], entry["error_type"]), ("error", "TimeoutError"))
        self.assertEqual(entry["correlation_id"], "gen-1")

    def test_log_from_several_calls_verifies(self):
        gateway = self.gateway(["a", RuntimeError("boom")])
        gateway.complete(Request("m", "p1"))
        with self.assertRaises(RuntimeError):
            gateway.complete(Request("m", "p2"))
        self.assertIsNone(verify(self.path).bad_line)
        self.assertEqual(len(self.entries()), 2)


if __name__ == "__main__":
    unittest.main()
