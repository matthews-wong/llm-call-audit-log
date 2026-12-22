# llm-call-audit-log

An audit trail for calls that go through an LLM gateway. Each call becomes one
JSON line with a correlation id, a hash of the prompt (never the text), token
estimates, latency and outcome. Lines are chained by hash, so editing or
removing an old line is detectable.

Stdlib Python, offline, no model calls.

## Usage

```python
from pathlib import Path
from llmaudit.gateway import AuditedGateway
from llmaudit.provider import FakeProvider, Request

gateway = AuditedGateway(FakeProvider(["Paris."]), Path("audit.jsonl"))
gateway.complete(Request("fake-small", "Capital of France?"), correlation_id="req-42")
```

```
python3 -m llmaudit verify audit.jsonl    # exit 1 and the first bad line if tampered
python3 -m llmaudit summary audit.jsonl   # calls, outcomes, models, p50 and max latency
make validate                             # unit tests + tamper demo
```

Swap `FakeProvider` for any object with `complete(request) -> Response`.

## Log line

```json
{"completion_tokens_estimate": 2, "correlation_id": "req-42", "hash": "...",
 "latency_ms": 0, "model": "fake-small", "outcome": "ok", "prev": "000...0",
 "prompt_sha256": "...", "prompt_tokens_estimate": 4}
```

Failed calls are logged too, with `outcome: "error"` and the exception type,
and the exception is re-raised unchanged.

## Design notes

- **No prompt or reply text is stored.** A SHA-256 of the prompt lets you match
  a call to a known input without keeping user data in the log. Short prompts
  can be guessed and hashed, so treat the digest as pseudonymous, not anonymous.
- **Chain:** `hash = sha256(prev + "\n" + canonical_json(body))`. Editing a line
  breaks its own hash; removing or reordering one breaks the next `prev`.
- **Limit:** the file alone cannot show that trailing lines were cut off, since
  a shorter prefix is still a valid chain. Keep the latest hash somewhere
  separate (for example in your metrics system) to catch that.
- **Not a lock:** the log is single-writer. Two processes appending to one file
  can fork the chain.
- Token counts are estimates (4 characters per token), named as such in the log.
