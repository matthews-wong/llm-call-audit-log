import hashlib
import time
import uuid
from pathlib import Path
from typing import Callable

from .chain import ChainedLog
from .provider import Provider, Request, Response

CHARS_PER_TOKEN = 4  # rough estimate; the log says "estimate" in the field name


def estimate_tokens(text: str) -> int:
    return max(1, len(text) // CHARS_PER_TOKEN) if text else 0


def prompt_digest(prompt: str) -> str:
    return hashlib.sha256(prompt.encode("utf-8")).hexdigest()


class AuditedGateway:
    """Forwards calls to a provider and appends one audit line per call, success or not."""

    def __init__(
        self,
        provider: Provider,
        log_path: Path,
        clock: Callable[[], float] = time.monotonic,
        new_id: Callable[[], str] = lambda: uuid.uuid4().hex,
    ) -> None:
        self._provider = provider
        self._log = ChainedLog(log_path)
        self._clock = clock
        self._new_id = new_id

    def complete(self, request: Request, correlation_id: str | None = None) -> Response:
        correlation_id = correlation_id or self._new_id()
        started = self._clock()
        body = {
            "correlation_id": correlation_id,
            "model": request.model,
            "prompt_sha256": prompt_digest(request.prompt),
            "prompt_tokens_estimate": estimate_tokens(request.prompt),
        }
        try:
            response = self._provider.complete(request)
        except Exception as error:
            body |= {"outcome": "error", "error_type": type(error).__name__}
            raise
        else:
            body |= {"outcome": "ok", "completion_tokens_estimate": estimate_tokens(response.text)}
            return response
        finally:
            body["latency_ms"] = round((self._clock() - started) * 1000)
            self._log.append(body)
