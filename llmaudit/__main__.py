import argparse
import json
import sys
from pathlib import Path

from .summary import summarize
from .verify import verify

EXIT_TAMPERED = 1


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="llmaudit", description="Inspect an LLM call audit log.")
    sub = parser.add_subparsers(dest="command", required=True)
    for name, help_text in (("verify", "check the hash chain"), ("summary", "print call statistics as JSON")):
        sub.add_parser(name, help=help_text).add_argument("log", type=Path)
    args = parser.parse_args(argv)

    if args.command == "summary":
        print(json.dumps(summarize(args.log), indent=2, sort_keys=True))
        return 0
    result = verify(args.log)
    if result.bad_line is None:
        print(f"{args.log}: {result.lines} lines, chain intact")
        return 0
    print(f"{args.log}: line {result.bad_line}: {result.reason}")
    return EXIT_TAMPERED


if __name__ == "__main__":
    sys.exit(main())
