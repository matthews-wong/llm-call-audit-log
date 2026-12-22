"""Write a log with the fake provider, verify it, tamper with it, verify again."""
import tempfile
from pathlib import Path

from llmaudit.__main__ import main
from llmaudit.gateway import AuditedGateway
from llmaudit.provider import FakeProvider, Request

SCRIPT = ["Paris.", "4", TimeoutError("upstream timed out"), "Tokyo."]
PROMPTS = ["Capital of France?", "2 + 2?", "Summarize this ticket", "Capital of Japan?"]


def main_demo() -> int:
    with tempfile.TemporaryDirectory() as tmp:
        log = Path(tmp) / "audit.jsonl"
        gateway = AuditedGateway(FakeProvider(SCRIPT), log)
        for prompt in PROMPTS:
            try:
                gateway.complete(Request("fake-small", prompt))
            except TimeoutError:
                pass
        print("-- intact log")
        intact = main(["verify", str(log)])
        main(["summary", str(log)])

        lines = log.read_text().splitlines()
        log.write_text("\n".join(lines[:1] + lines[2:]) + "\n")
        print("-- after deleting line 2")
        tampered = main(["verify", str(log)])
    return 0 if intact == 0 and tampered == 1 else 1


if __name__ == "__main__":
    raise SystemExit(main_demo())
