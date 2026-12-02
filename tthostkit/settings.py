"""Settings store: flat dotted keys in %APPDATA%/TTHostKit/settings.json,
validated against the schema. Per-account overrides live in the database
(accounts.overrides) and are resolved by `get(key, overrides)`."""
from __future__ import annotations

import json
import os
import secrets
import threading
from pathlib import Path
from typing import Any, Callable

from . import paths
from .settings_schema import FIELDS, PER_ACCOUNT_KEYS, coerce, defaults

SETUP_DONE_KEY = "setup.done"  # kept in the settings file beside the settings; not in the schema
DEFAULTS_KEY = "defaults.rev"  # which of the changes below this file has had; kept beside the settings, not in the schema
# A default that a later version changed. The settings file holds every value, also the ones nobody chose, so a
# new default would never reach a PC that has a file. Each change is made once: a value that is still the old
# default becomes the new one; a value the person set to something else is left alone.
DEFAULT_CHANGES: list[dict[str, tuple[Any, Any]]] = [
    {  # 2.2.1: lives are noticed sooner
        "monitor.live_interval": (120, 60),
        "monitor.backoff_max": (3600, 600),
        "network.offline_retry": (60, 20),
    },
]


class Settings:
    def __init__(self, file: Path | None = None):
        self.file = Path(file) if file else paths.settings_file()
        self._lock = threading.RLock()
        self._values: dict[str, Any] = defaults()
        self._listeners: list[Callable[[set[str]], None]] = []
        self.load()

    # -- persistence -------------------------------------------------------
    def load(self) -> None:
        with self._lock:
            data: dict[str, Any] = {}
            if self.file.exists():
                try:
                    data = json.loads(self.file.read_text(encoding="utf-8"))
                except (OSError, ValueError):
                    bak = self.file.with_suffix(".corrupt.json")
                    try:
                        self.file.replace(bak)
                    except OSError:
                        pass
                    data = {}
            for k, v in data.items():
                self._values[k] = coerce(k, v)
            changed = False
            try:
                had = int(data.get(DEFAULTS_KEY, 0)) if data else len(DEFAULT_CHANGES)   # a new file starts with today's defaults
            except (TypeError, ValueError):
                had = 0
            for step in DEFAULT_CHANGES[max(0, had):]:
                for k, (old, new) in step.items():
                    if k in data and self._values.get(k) == old:
                        self._values[k] = new
            if had != len(DEFAULT_CHANGES) or DEFAULTS_KEY not in data:
                self._values[DEFAULTS_KEY] = len(DEFAULT_CHANGES)
                changed = True
            if not self._values.get("notify.ntfy_topic"):
                self._values["notify.ntfy_topic"] = "tthostkit-" + secrets.token_hex(8)
                changed = True
            if changed or not self.file.exists():
                self.save()

    def save(self) -> None:
        with self._lock:
            self.file.parent.mkdir(parents=True, exist_ok=True)
            tmp = self.file.with_suffix(".tmp")
            tmp.write_text(json.dumps(self._values, indent=2, ensure_ascii=False, sort_keys=True), encoding="utf-8")
            os.replace(tmp, self.file)

    # -- access --------------------------------------------------------------
    def get(self, key: str, overrides: dict | None = None) -> Any:
        if overrides and key in overrides and key in PER_ACCOUNT_KEYS:
            return coerce(key, overrides[key])
        with self._lock:
            if key in self._values:
                return self._values[key]
        f = FIELDS.get(key)
        return f.default if f else None

    def __getitem__(self, key: str) -> Any:
        return self.get(key)

    def set_many(self, values: dict[str, Any]) -> set[str]:
        changed: set[str] = set()
        with self._lock:
            for k, v in values.items():
                v = coerce(k, v)
                if self._values.get(k) != v:
                    self._values[k] = v
                    changed.add(k)
            if changed:
                self.save()
        if changed:
            for cb in list(self._listeners):
                try:
                    cb(changed)
                except Exception:  # listener errors must not break saving
                    pass
        return changed

    def set(self, key: str, value: Any) -> bool:
        return bool(self.set_many({key: value}))

    def reset(self, keys: list[str] | None = None) -> set[str]:
        d = defaults()
        keys = keys or [k for k in d if k != "notify.ntfy_topic"]
        return self.set_many({k: d[k] for k in keys})

    def on_change(self, cb: Callable[[set[str]], None]) -> None:
        self._listeners.append(cb)

    def off_change(self, cb: Callable[[set[str]], None]) -> None:
        """Stop telling `cb` about changes. Safe to call for one that was never added."""
        try:
            self._listeners.remove(cb)
        except ValueError:
            pass

    # -- first-run setup --------------------------------------------------------
    def setup_done(self) -> bool:
        """Whether the first-run setup has been shown (finished, skipped or closed) on this PC."""
        with self._lock:
            return bool(self._values.get(SETUP_DONE_KEY))

    def mark_setup_done(self, done: bool = True) -> None:
        """Remember that the first-run setup was shown. Not a setting: it has no row on the Settings page,
        and "Reset" never clears it."""
        with self._lock:
            if bool(self._values.get(SETUP_DONE_KEY)) == bool(done):
                return
            self._values[SETUP_DONE_KEY] = bool(done)
            self.save()

    def as_dict(self) -> dict[str, Any]:
        with self._lock:
            return dict(self._values)

    def data_paths(self) -> paths.DataPaths:
        return paths.DataPaths(self.get("storage.data_root"), self.get("storage.downloads"),
                               self.get("storage.recordings"), self.get("storage.chatlogs"))

    def ntfy_url(self) -> str:
        return self.get("notify.ntfy_server").rstrip("/") + "/" + self.get("notify.ntfy_topic")


def clean_overrides(ov: dict | None) -> dict:
    """Keep only per-account keys, coerced."""
    return {k: coerce(k, v) for k, v in (ov or {}).items() if k in PER_ACCOUNT_KEYS}
