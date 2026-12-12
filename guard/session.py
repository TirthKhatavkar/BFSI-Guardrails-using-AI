from guard.detectors import detect
from guard.models import Finding


class SessionBuffer:
    """In-memory bounded session buffer; TTL/join logic is a Week-2 deliverable."""

    def __init__(self, max_fragments: int = 5, ttl_seconds: int = 120) -> None:
        self.max_fragments = max_fragments
        self.ttl_seconds = ttl_seconds
        self._sessions: dict[str, list[str]] = {}

    def add(self, session_id: str, text: str) -> list[Finding]:
        fragments = self._sessions.setdefault(session_id, [])
        fragments.append(text)
        del fragments[:-self.max_fragments]
        return detect("\n".join(fragments))

    def clear(self, session_id: str) -> None:
        self._sessions.pop(session_id, None)
