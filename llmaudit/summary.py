import json
from collections import Counter
from pathlib import Path


def summarize(path: Path) -> dict[str, object]:
    """Counts per outcome and model, plus latency percentiles, from an audit log."""
    entries = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
    latencies = sorted(entry["latency_ms"] for entry in entries)
    return {
        "calls": len(entries),
        "outcomes": dict(Counter(entry["outcome"] for entry in entries)),
        "models": dict(Counter(entry["model"] for entry in entries)),
        "latency_ms_p50": _percentile(latencies, 50),
        "latency_ms_max": latencies[-1] if latencies else None,
    }


def _percentile(sorted_values: list[int], pct: int) -> int | None:
    if not sorted_values:
        return None
    # Nearest-rank: no interpolation, so the value is one that was observed.
    rank = max(1, -(-pct * len(sorted_values) // 100))
    return sorted_values[rank - 1]
