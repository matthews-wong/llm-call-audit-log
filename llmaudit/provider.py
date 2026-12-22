from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class Request:
    model: str
    prompt: str


@dataclass(frozen=True)
class Response:
    text: str


class Provider(Protocol):
    def complete(self, request: Request) -> Response: ...


class FakeProvider:
    """Deterministic provider: replies are scripted, an Exception in the script is raised."""

    def __init__(self, script: list[str | Exception]) -> None:
        self._script = list(script)
        self.calls = 0

    def complete(self, request: Request) -> Response:
        if self.calls >= len(self._script):
            raise IndexError(f"fake provider script has {len(self._script)} entries, call {self.calls + 1} has none")
        item = self._script[self.calls]
        self.calls += 1
        if isinstance(item, Exception):
            raise item
        return Response(text=item)
