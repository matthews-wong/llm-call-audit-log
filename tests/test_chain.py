import json
import tempfile
import unittest
from pathlib import Path

from llmaudit.chain import GENESIS, ChainedLog, entry_hash


class ChainedLogTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "audit.jsonl"

    def test_first_entry_points_at_genesis(self):
        line = ChainedLog(self.path).append({"n": 1})
        self.assertEqual(line["prev"], GENESIS)
        self.assertEqual(line["hash"], entry_hash(GENESIS, {"n": 1}))

    def test_entries_chain_to_each_other(self):
        log = ChainedLog(self.path)
        first = log.append({"n": 1})
        second = log.append({"n": 2})
        self.assertEqual(second["prev"], first["hash"])

    def test_reopening_continues_the_chain(self):
        first = ChainedLog(self.path).append({"n": 1})
        second = ChainedLog(self.path).append({"n": 2})
        self.assertEqual(second["prev"], first["hash"])
        self.assertEqual(len(self.path.read_text().splitlines()), 2)

    def test_hash_ignores_key_order(self):
        self.assertEqual(entry_hash(GENESIS, {"a": 1, "b": 2}), entry_hash(GENESIS, {"b": 2, "a": 1}))

    def test_reserved_keys_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "reserved keys"):
            ChainedLog(self.path).append({"hash": "x"})

    def test_lines_are_json(self):
        ChainedLog(self.path).append({"n": 1})
        self.assertEqual(json.loads(self.path.read_text())["n"], 1)


if __name__ == "__main__":
    unittest.main()
