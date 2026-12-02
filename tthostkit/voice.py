"""Voice and sound alerts during a live: the computer says "Maya sent a Lion" so the host need not look.

Three parts:
  * plain rules (no Qt): which events are worth a line, the words of the line, names made safe to read
    aloud, and a short queue that drops the oldest line so a gift storm never talks for minutes;
  * `Speaker`: one voice for the whole app (QtTextToSpeech), which never talks over itself;
  * `play_sound`: a distinct short sound for each kind of event, for people who prefer sounds to speech.

Nothing here runs on the engine's threads: the co-pilot window hands events over on the screen's thread,
and the voice itself speaks in the background. Nobody on the list of people who are not stored is ever
named. The app only reads a live: nothing is ever said or sent to the live itself."""
from __future__ import annotations

import logging
import time
import unicodedata
from collections import deque
from typing import Any, Callable

from PySide6.QtCore import QObject, QTimer, Signal

from . import plat
from .i18n import tr, N_

log = logging.getLogger("tthostkit.voice")

CLASSES = ("gift", "supporter", "follower", "question")
MODES = ("off", "speak", "sound")
NAME_LIMIT = 24          # letters of a name that are read out
TEXT_LIMIT = 90          # letters of a question that are read out
NO_VOICE = N_("This computer has no voice installed, so alerts cannot be spoken. "
              "Choose sounds instead, or add a voice in your system's speech settings.")


# -- words --------------------------------------------------------------------------------------
def clean_spoken(text: Any, limit: int = NAME_LIMIT, fallback: str = "") -> str:
    """Text as it can be read aloud: letters, digits and marks as the viewer wrote them; emoji, symbols
    and control characters removed; runs of spaces closed up; cut to `limit` characters at a word where
    one is near. Returns `fallback` when nothing readable is left."""
    out = []
    for ch in str(text or ""):
        cat = unicodedata.category(ch)
        if cat[0] in "LN" or (cat in ("Mn", "Mc") and not 0xFE00 <= ord(ch) <= 0xFE0F):   # not the keycap's enclosing mark
            out.append(ch)
        elif cat == "Zs" or ch in "._-'’\t\n":
            out.append(" " if ch not in "'’" else "'")
    s = " ".join("".join(out).split()).strip("' ")
    if len(s) > limit:
        cut = s[:limit]
        sp = cut.rfind(" ")
        s = (cut[:sp] if sp >= limit * 0.6 else cut).rstrip()
    return s or fallback


def spoken_name(user: dict | None) -> str:
    """The name to say for a viewer: their nickname, else their username, else "Someone"."""
    u = user if isinstance(user, dict) else {}
    return clean_spoken(u.get("nickname")) or clean_spoken(u.get("handle")) or tr("Someone")  # i18n: spoken aloud, for a viewer with no readable name


def gift_line(user: dict | None, gift: Any, count: int = 1) -> str:
    name, what = spoken_name(user), clean_spoken(gift, 30, tr("gift"))
    # i18n: the lines below are spoken aloud during a live; {gift} is the gift's own name ("Lion", "Rose")
    if int(count or 1) > 1:
        return tr("{name} sent {count} {gift}", name=name, count=int(count), gift=what)
    if what[:1].lower() in "aeiou":
        return tr("{name} sent an {gift}", name=name, gift=what)  # i18n: English "an" before a vowel; the same as "sent a" elsewhere
    return tr("{name} sent a {gift}", name=name, gift=what)


def supporter_line(user: dict | None) -> str:
    return tr("{name} is here", name=spoken_name(user))  # i18n: spoken aloud when a top supporter joins


def follower_line(user: dict | None) -> str:
    return tr("{name} followed", name=spoken_name(user))  # i18n: spoken aloud


def question_line(user: dict | None, text: Any) -> str:
    q = clean_spoken(text, TEXT_LIMIT)
    return tr("{name} asks: {question}", name=spoken_name(user), question=q) if q else ""  # i18n: spoken aloud


# -- which events are worth a line ---------------------------------------------------------------
class Rules:
    """What to do with each kind of event: "off", "speak" or "sound"."""

    def __init__(self, gift: str = "speak", supporter: str = "speak", follower: str = "off", question: str = "off",
                 gift_min: int = 100):
        self.modes = {"gift": gift, "supporter": supporter, "follower": follower, "question": question}
        self.gift_min = max(0, int(gift_min or 0))

    @classmethod
    def from_settings(cls, settings) -> "Rules":
        return cls(*(str(settings.get(f"voice.{k}")) for k in CLASSES), gift_min=int(settings.get("voice.gift_min")))

    def mode(self, kind: str) -> str:
        m = self.modes.get(kind, "off")
        return m if m in MODES else "off"

    def any_on(self) -> bool:
        return any(self.mode(k) != "off" for k in CLASSES)

    def any_speech(self) -> bool:
        return any(self.mode(k) == "speak" for k in CLASSES)


def decide(rules: Rules, alert_type: str, payload: dict, kept_out: Callable[[Any, Any], bool] | None = None,
           host: str = "") -> tuple[str, str, str] | None:
    """What one event calls for: (class, mode, line to speak), or None for silence.

    alert_type is "gift", "vip_join" (a top supporter arrived), "follow" or "question"; payload carries
    "user" and, by type, "gift"/"count"/"diamonds" or "text". Nothing is returned for the host's own
    account or for a person on the list of people who are not stored (`kept_out(user id, handle)`)."""
    kind = {"gift": "gift", "vip_join": "supporter", "follow": "follower", "question": "question"}.get(alert_type)
    if kind is None:
        return None
    mode = rules.mode(kind)
    if mode == "off":
        return None
    u = payload.get("user") if isinstance(payload.get("user"), dict) else {}
    if host and str(u.get("handle") or "").lstrip("@").lower() == host.lstrip("@").lower():
        return None
    if kept_out is not None:
        try:
            if kept_out(u.get("id"), u.get("handle")):
                return None
        except Exception:  # noqa: BLE001 - when the check itself fails, say nothing rather than a name
            return None
    if kind == "gift":
        if int(payload.get("diamonds") or 0) < rules.gift_min:
            return None
        line = gift_line(u, payload.get("gift"), int(payload.get("count") or 1))
    elif kind == "supporter":
        line = supporter_line(u)
    elif kind == "follower":
        line = follower_line(u)
    else:
        line = question_line(u, payload.get("text"))
    return (kind, mode, line) if line else None


# -- the queue -------------------------------------------------------------------------------------
class SpeechQueue:
    """Lines waiting to be spoken. At most `cap` wait; a new line pushes out the oldest. A line that has
    waited longer than `max_wait` seconds is skipped (it is no longer news), and after each line ends
    there is a pause of `gap` seconds. One line at a time: `take` gives nothing while one is being said."""

    def __init__(self, cap: int = 5, gap: float = 1.5, max_wait: float = 20.0):
        self.cap, self.gap, self.max_wait = max(1, int(cap)), max(0.0, float(gap)), float(max_wait)
        self._q: deque = deque()
        self.speaking = False
        self._free_at = 0.0
        self.dropped = 0

    def __len__(self) -> int:
        return len(self._q)

    def push(self, text: str, now: float) -> None:
        text = " ".join(str(text or "").split())
        if not text:
            return
        if any(t == text for t, _ts in self._q):      # the same line is not said twice in a row of waiting lines
            return
        self._q.append((text, now))
        while len(self._q) > self.cap:
            self._q.popleft()
            self.dropped += 1

    def take(self, now: float) -> str | None:
        """The next line to say now, or None (busy, pausing, or nothing waiting). Marks the queue busy."""
        if self.speaking or now < self._free_at:
            return None
        while self._q:
            text, ts = self._q.popleft()
            if now - ts > self.max_wait:
                self.dropped += 1
                continue
            self.speaking = True
            return text
        return None

    def done(self, now: float) -> None:
        """The line being said has ended (or failed)."""
        self.speaking = False
        self._free_at = now + self.gap

    def wait(self, now: float) -> float:
        """Seconds until `take` could give a line; 0 when nothing is waiting or it could now."""
        return max(0.0, self._free_at - now) if self._q and not self.speaking else 0.0

    def clear(self) -> None:
        self._q.clear()


# -- sounds ----------------------------------------------------------------------------------------
# One short system sound per kind of event: Windows' own message sounds, and the Mac's own sound files.
_WIN_SOUND = {"gift": "MB_ICONASTERISK", "supporter": "MB_ICONEXCLAMATION", "follower": "MB_OK", "question": "MB_ICONQUESTION"}
_MAC_SOUND = {"gift": "Glass", "supporter": "Hero", "follower": "Pop", "question": "Ping"}


def play_sound(kind: str) -> bool:
    """Play the short sound of one kind of event, on this computer only, without waiting for it to end.
    Returns False when the system has no way to play it (the event is then simply silent)."""
    try:
        if plat.IS_WIN:
            import winsound
            winsound.MessageBeep(getattr(winsound, _WIN_SOUND.get(kind, "MB_OK")))
            return True
        if plat.IS_MAC:
            import subprocess
            subprocess.Popen(["afplay", f"/System/Library/Sounds/{_MAC_SOUND.get(kind, 'Tink')}.aiff"],
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return True
        from PySide6.QtWidgets import QApplication
        QApplication.beep()
        return True
    except Exception as e:  # noqa: BLE001 - a sound is never worth an error
        log.debug("sound %s not played: %s", kind, e)
        return False


# -- the voice -------------------------------------------------------------------------------------
class Speaker(QObject):
    """The app's one voice. `say` queues a line and returns at once; lines are spoken one after another,
    never over each other. Made on the screen's thread; the speech itself runs in the system's own
    speech service, so neither the screen nor the engine waits for it."""

    changed = Signal()   # the voice became ready, failed, or the queue moved

    def __init__(self, settings, parent=None):
        super().__init__(parent)
        self.settings = settings
        self.queue = SpeechQueue(int(settings.get("voice.queue")), float(settings.get("voice.gap")))
        self._tts = None
        self._tried = False
        self.error = ""
        self._timer = QTimer(self)
        self._timer.setSingleShot(True)
        self._timer.timeout.connect(self._pump)
        self._watch = QTimer(self)          # a line that never reports its end must not block the rest
        self._watch.setSingleShot(True)
        self._watch.timeout.connect(self._ended)

    # -- the engine --------------------------------------------------------------------------------
    def _engine(self):
        if self._tried:
            return self._tts
        self._tried = True
        try:
            from PySide6.QtTextToSpeech import QTextToSpeech
            real = [e for e in QTextToSpeech.availableEngines() if e != "mock"]
            if not real:
                self.error = tr(NO_VOICE)
                return None
            tts = QTextToSpeech(self)
            if tts.state() == QTextToSpeech.State.Error or not tts.availableVoices():
                # winrt needs Windows 10 or later; sapi is the older voice service on the same PC
                for name in real:
                    if name == tts.engine():
                        continue
                    tts.setEngine(name)
                    if tts.state() != QTextToSpeech.State.Error and tts.availableVoices():
                        break
            if tts.state() == QTextToSpeech.State.Error or not tts.availableVoices():
                self.error = tr(NO_VOICE)
                tts.deleteLater()
                return None
            tts.stateChanged.connect(self._state)
            self._tts = tts
            self._Q = QTextToSpeech
        except Exception as e:  # noqa: BLE001 - a PC without the speech parts still gets the sounds
            log.warning("no voice: %s", e)
            self.error = tr(NO_VOICE)
            self._tts = None
        return self._tts

    def available(self) -> tuple[bool, str]:
        """(whether lines can be spoken on this computer, what to tell the user when they cannot)."""
        return (self._engine() is not None, self.error)

    def voices(self) -> list[str]:
        """Names of the voices installed, for the chooser. Empty when there is none."""
        tts = self._engine()
        if tts is None:
            return []
        return sorted({v.name() for v in tts.availableVoices()})

    def _apply(self) -> None:
        tts = self._tts
        if tts is None:
            return
        s = self.settings
        tts.setVolume(max(0.0, min(1.0, int(s.get("voice.volume")) / 100.0)))
        tts.setRate(max(-1.0, min(1.0, int(s.get("voice.speed")) / 10.0)))
        want = str(s.get("voice.name") or "")
        if want and tts.voice().name() != want:
            for v in tts.availableVoices():
                if v.name() == want:
                    tts.setVoice(v)
                    break
        self.queue.cap = max(1, int(s.get("voice.queue")))
        self.queue.gap = max(0.0, float(s.get("voice.gap")))

    # -- speaking ----------------------------------------------------------------------------------
    def say(self, text: str, force: bool = False) -> bool:
        """Queue a line. Returns False when it will not be spoken: muted (unless `force`, for the Test
        button) or no voice on this computer."""
        if not force and self.settings.get("voice.muted"):
            return False
        if self._engine() is None:
            return False
        self.queue.push(text, time.monotonic())
        self._pump()
        return True

    def _pump(self) -> None:
        tts = self._tts
        if tts is None:
            return
        now = time.monotonic()
        line = self.queue.take(now)
        if line is None:
            w = self.queue.wait(now)
            if w > 0:
                self._timer.start(int(w * 1000) + 10)
            return
        try:
            self._apply()
            tts.say(line)
            self._watch.start(int(4000 + len(line) * 250))
        except Exception as e:  # noqa: BLE001
            log.warning("could not speak: %s", e)
            self._ended()
        self.changed.emit()

    def _state(self, st) -> None:
        if not self.queue.speaking:
            return
        if st in (self._Q.State.Ready, self._Q.State.Error):
            self._ended()

    def _ended(self) -> None:
        self._watch.stop()
        if not self.queue.speaking:
            return
        self.queue.done(time.monotonic())
        self.changed.emit()
        self._timer.start(int(self.queue.gap * 1000) + 10)

    def hush(self) -> None:
        """Stop talking now and forget what was waiting (the mute button)."""
        self.queue.clear()
        if self._tts is not None and self.queue.speaking:
            try:
                self._tts.stop()
            except Exception:  # noqa: BLE001
                pass
            self._ended()


_SPEAKER: list = [None]


def speaker(settings) -> Speaker:
    """The app's one Speaker (made on first use; call from the screen's thread)."""
    sp = _SPEAKER[0]
    if sp is None:
        from PySide6.QtCore import QCoreApplication
        sp = _SPEAKER[0] = Speaker(settings, QCoreApplication.instance())
    return sp


class Announcer:
    """Turns the events of one live into speech and sounds, by the user's settings. Used by the co-pilot."""

    def __init__(self, settings, kept_out: Callable[[Any, Any], bool] | None = None, host: str = "",
                 say: Callable[[str], Any] | None = None, sound: Callable[[str], Any] = play_sound):
        self.settings, self.kept_out, self.host = settings, kept_out, host
        self._say, self._sound = say, sound
        self._last_sound: dict[str, float] = {}

    def on(self) -> bool:
        return bool(self.settings.get("voice.enabled")) and not self.settings.get("voice.muted")

    def handle(self, alert_type: str, payload: dict, now: float | None = None) -> tuple[str, str, str] | None:
        """Speak or sound one event when the settings ask for it. Returns what was decided, or None."""
        if not self.on():
            return None
        got = decide(Rules.from_settings(self.settings), alert_type, payload, self.kept_out, self.host)
        if got is None:
            return None
        kind, mode, line = got
        if mode == "speak":
            say = self._say or speaker(self.settings).say
            if say(line) is False:      # no voice on this computer: the sound stands in for it
                mode = "sound"
        if mode == "sound":
            now = time.monotonic() if now is None else now
            gap = max(0.3, float(self.settings.get("voice.gap")))
            if now - self._last_sound.get(kind, -1e9) >= gap:     # a storm of gifts is one sound, not fifty
                self._last_sound[kind] = now
                self._sound(kind)
        return kind, mode, line
