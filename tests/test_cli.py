import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from llmaudit.__main__ import main
from llmaudit.gateway import AuditedGateway
from llmaudit.provider import FakeProvider, Request


def run(*args):
    out = io.StringIO()
    with redirect_stdout(out):
        code = main(list(args))
    return code, out.getvalue()


class CliTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "audit.jsonl"
        gateway = AuditedGateway(FakeProvider(["a", "b", ValueError("bad")]), self.path)
        gateway.complete(Request("small", "p1"))
        gateway.complete(Request("small", "p2"))
        with self.assertRaises(ValueError):
            gateway.complete(Request("large", "p3"))

    def test_verify_passes_on_an_intact_log(self):
        code, out = run("verify", str(self.path))
        self.assertEqual(code, 0)
        self.assertIn("3 lines, chain intact", out)

    def test_verify_fails_and_names_the_line_after_an_edit(self):
        text = self.path.read_text().replace('"model": "small"', '"model": "other"', 1)
        self.path.write_text(text)
        code, out = run("verify", str(self.path))
        self.assertEqual(code, 1)
        self.assertIn("audit.jsonl: line 1: content does not match", out)

    def test_summary_counts_outcomes_and_models(self):
        code, out = run("summary", str(self.path))
        report = json.loads(out)
        self.assertEqual(report["calls"], 3)
        self.assertEqual(report["outcomes"], {"ok": 2, "error": 1})
        self.assertEqual(report["models"], {"small": 2, "large": 1})


if __name__ == "__main__":
    unittest.main()
