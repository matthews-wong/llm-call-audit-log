# llm-call-audit-log

An audit trail for calls that go through an LLM gateway. Each call becomes one
JSON line with a correlation id, a hash of the prompt (never the text), token
estimates, latency and outcome. Lines are chained by hash, so editing or
deleting an old line is detectable.

Stdlib Python, offline, no model calls.
