"""Where the window has been, so Back and Forward can take the user there again. No Qt here.

An entry is {"page": page key, "state": what that page needs to come back as it was (or None)}. The window
calls leave() with the screen it is leaving each time the user moves to another page; back() and forward()
swap the screen on show for the one they return. A new move after going back drops what was ahead, as in a
web browser. The same screen twice in a row is kept once, and the list keeps the newest `limit` steps."""
from __future__ import annotations

LIMIT = 50


class NavHistory:
    def __init__(self, limit: int = LIMIT):
        self.limit = max(1, int(limit))
        self._back: list[dict] = []
        self._ahead: list[dict] = []

    @staticmethod
    def entry(page: str, state=None) -> dict:
        return {"page": str(page), "state": state}

    def leave(self, current: dict | None) -> None:
        """The user moved on from `current` (an entry): it is where Back returns to, and nothing is ahead any more."""
        if not current or not current.get("page"):
            return
        if not self._back or self._back[-1] != current:
            self._back.append(dict(current))
            del self._back[:-self.limit]
        self._ahead.clear()

    def back(self, current: dict | None) -> dict | None:
        """The entry to show for Back, with `current` kept for Forward; None when there is nowhere to go back to."""
        if not self._back:
            return None
        if current and current.get("page"):
            self._ahead.append(dict(current))
            del self._ahead[:-self.limit]
        return self._back.pop()

    def forward(self, current: dict | None) -> dict | None:
        """The entry to show for Forward, with `current` kept for Back; None when nothing is ahead."""
        if not self._ahead:
            return None
        if current and current.get("page"):
            self._back.append(dict(current))
            del self._back[:-self.limit]
        return self._ahead.pop()

    def can_back(self) -> bool:
        return bool(self._back)

    def can_forward(self) -> bool:
        return bool(self._ahead)

    def peek_back(self) -> dict | None:
        return self._back[-1] if self._back else None

    def peek_forward(self) -> dict | None:
        return self._ahead[-1] if self._ahead else None

    def trail(self, n: int = 3) -> list[dict]:
        """The last `n` screens Back would pass through, oldest first."""
        return list(self._back[-n:]) if n > 0 else []

    def jump(self, steps: int, current: dict | None) -> dict | None:
        """Go back `steps` screens at once (a click on the trail): the screens passed are kept for Forward."""
        got = None
        for _ in range(max(0, int(steps))):
            if not self._back:
                break
            got = self.back(current)
            current = got
        return got

    def drop_page(self, page: str) -> None:
        """Forget a page that can no longer be shown (an area the user hid in Settings)."""
        self._back = [e for e in self._back if e.get("page") != page]
        self._ahead = [e for e in self._ahead if e.get("page") != page]
