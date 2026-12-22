import tempfile
import unittest
from pathlib import Path

from llmaudit.chain import ChainedLog
from llmaudit.verify import verify


class VerifyTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "audit.jsonl"
        log = ChainedLog(self.path)
        for n in range(3):
            log.append({"n": n})

    def lines(self):
        return self.path.read_text().splitlines()

    def write(self, lines):
        self.path.write_text("\n".join(lines) + "\n")

    def test_intact_log_passes(self):
        result = verify(self.path)
        self.assertEqual((result.lines, result.bad_line), (3, None))

    def test_edited_line_is_found(self):
        lines = self.lines()
        lines[1] = lines[1].replace('"n":1', '"n":9').replace('"n": 1', '"n": 9')
        self.write(lines)
        result = verify(self.path)
        self.assertEqual(result.bad_line, 2)
        self.assertIn("edited", result.reason)

    def test_removed_line_is_found_at_the_gap(self):
        lines = self.lines()
        self.write([lines[0], lines[2]])
        result = verify(self.path)
        self.assertEqual(result.bad_line, 2)
        self.assertIn("removed or reordered", result.reason)

    def test_garbage_line_is_reported(self):
        self.write(self.lines() + ["not json"])
        self.assertEqual(verify(self.path).bad_line, 4)

    def test_truncating_the_tail_is_not_detectable_from_the_file_alone(self):
        # Documented limit: a shorter valid prefix still verifies.
        self.write(self.lines()[:2])
        self.assertIsNone(verify(self.path).bad_line)


if __name__ == "__main__":
    unittest.main()
