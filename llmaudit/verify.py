import json
from dataclasses import dataclass
from pathlib import Path

from .chain import GENESIS, entry_hash


@dataclass(frozen=True)
class VerifyResult:
    lines: int
    bad_line: int | None  # 1-based number of the first line that fails, None when intact
    reason: str


def verify(path: Path) -> VerifyResult:
    """Check every line links to the previous hash and matches its own hash."""
    prev = GENESIS
    count = 0
    for number, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        count = number
        try:
            line = json.loads(raw)
            claimed_prev, claimed_hash = line.pop("prev"), line.pop("hash")
        except (json.JSONDecodeError, KeyError, AttributeError):
            return VerifyResult(count, number, "line is not a chained JSON object")
        if claimed_prev != prev:
            return VerifyResult(count, number, f"prev is {claimed_prev[:12]}, expected {prev[:12]} (line removed or reordered)")
        if entry_hash(prev, line) != claimed_hash:
            return VerifyResult(count, number, "content does not match its hash (line edited)")
        prev = claimed_hash
    return VerifyResult(count, None, "ok")
