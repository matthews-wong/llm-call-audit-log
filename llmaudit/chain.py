import hashlib
import json
from pathlib import Path
from typing import Any

GENESIS = "0" * 64


def entry_hash(prev: str, body: dict[str, Any]) -> str:
    # sort_keys + compact separators make the byte string independent of dict order.
    canonical = json.dumps(body, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    return hashlib.sha256(f"{prev}\n{canonical}".encode("ascii")).hexdigest()


class ChainedLog:
    """Append-only JSONL file where each line commits to the one before it."""

    def __init__(self, path: Path) -> None:
        self._path = path
        self._tail = self._read_tail()

    def _read_tail(self) -> str:
        if not self._path.exists():
            return GENESIS
        lines = self._path.read_text(encoding="utf-8").splitlines()
        if not lines:
            return GENESIS
        return json.loads(lines[-1])["hash"]

    def append(self, body: dict[str, Any]) -> dict[str, Any]:
        if "prev" in body or "hash" in body:
            raise ValueError(f"body must not set reserved keys prev/hash, got {sorted(body)}")
        digest = entry_hash(self._tail, body)
        line = {**body, "prev": self._tail, "hash": digest}
        with self._path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(line, sort_keys=True, ensure_ascii=True) + "\n")
        self._tail = digest
        return line
