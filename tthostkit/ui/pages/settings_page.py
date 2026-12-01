"""Settings page, generated from settings_schema.SCHEMA. Changes save as you go."""
from __future__ import annotations

import io
from collections import OrderedDict

from PySide6.QtCore import QDir, QSize, Qt, QTime, QTimer, Signal
from PySide6.QtGui import QFont, QFontMetrics, QGuiApplication, QPixmap
from PySide6.QtWidgets import (QComboBox, QDoubleSpinBox, QFileDialog, QGridLayout, QHBoxLayout, QLabel, QLineEdit,
                               QListWidget, QListWidgetItem, QScrollArea, QSpinBox, QStackedWidget, QTimeEdit,
                               QVBoxLayout, QWidget)

from ...settings_schema import EVENT_KINDS, SCHEMA, Field
from .. import icons, theme
from ..widgets import Split, ElideLabel, FlowLayout, frozen, Card, CardHeader, Pill, SearchBox, Toggle, button, hsep, label
from .base import Page


DURATION_UNITS = [("sec", 1), ("min", 60), ("hours", 3600), ("days", 86400)]


def make_duration(f: Field, value, on_change):
    """Seconds shown in the most readable unit (e.g. 900 s -> 15 min), editable in any unit."""
    box = QWidget()
    h = QHBoxLayout(box)
    h.setContentsMargins(0, 0, 0, 0)
    h.setSpacing(6)
    num = QSpinBox()
    num.setAlignment(Qt.AlignRight)
    num.setFixedWidth(78)
    unit = QComboBox()
    unit.setFixedWidth(86)
    units = [(n, m) for n, m in DURATION_UNITS if m <= (f.max or 86400)]
    for n, m in units:
        unit.addItem(n, m)
    v = int(value)
    best = max((m for _n, m in units if v >= m and v % m == 0), default=1)
    unit.setCurrentIndex([m for _n, m in units].index(best))
    lo, hi = int(f.min or 0), int(f.max or 10 ** 9)

    def set_range():
        m = unit.currentData()
        num.blockSignals(True)
        num.setRange(max(0, -(-lo // m)), max(1, hi // m))
        num.blockSignals(False)
    set_range()
    num.setValue(v // best)

    def unit_changed(_i):
        secs = num.value() * getattr(unit, "_last", best)
        set_range()
        num.setValue(max(num.minimum(), min(num.maximum(), round(secs / unit.currentData()))))
        unit._last = unit.currentData()
        on_change()
    unit._last = best
    unit.currentIndexChanged.connect(unit_changed)
    num.valueChanged.connect(lambda _v: on_change())
    h.addWidget(num)
    h.addWidget(unit)

    def put(val):
        v = int(val)
        m = max((m for _n, m in units if v >= m and v % m == 0), default=1)
        with _quiet(num, unit):
            unit.setCurrentIndex([m_ for _n, m_ in units].index(m))
            unit._last = m
            set_range()
            num.setValue(v // m)
    box.put_value = put
    return box, lambda: num.value() * unit.currentData()


class _quiet:
    """Change editors without them reporting an edit."""

    def __init__(self, *widgets):
        self.widgets = widgets

    def __enter__(self):
        self.was = [w.blockSignals(True) for w in self.widgets]

    def __exit__(self, *_exc):
        for w, b in zip(self.widgets, self.was):
            w.blockSignals(b)


def _put(w, fn):
    """A way to show a new value in an editor that is already on screen, without it counting as an edit."""
    def put(val):
        with _quiet(w):
            fn(val)
    return put


class _WideEdit(QLineEdit):
    """A text box that is 300 wide when there is room and gives way down to 150 when there is not."""

    def sizeHint(self) -> QSize:
        return QSize(300, super().sizeHint().height())

    def minimumSizeHint(self) -> QSize:
        return QSize(150, super().minimumSizeHint().height())


class _RowName(QLabel):
    """A setting's name: asks for the width of its text on one line, and only wraps below that."""

    def __init__(self, text: str):
        super().__init__(text)
        self.setWordWrap(True)
        self.setMinimumWidth(120)

    def sizeHint(self) -> QSize:
        f = self.font()
        f.setWeight(QFont.DemiBold)
        w = QFontMetrics(f).horizontalAdvance(self.text()) + 8
        return QSize(w, max(super().heightForWidth(w), self.fontMetrics().lineSpacing()))


def make_editor(f: Field, value, on_change):
    """Return (widget, getter) for a schema field."""
    if f.type == "bool":
        w = Toggle(bool(value))
        w.toggled.connect(lambda _v: on_change())
        w.put_value = _put(w, lambda v: w.setChecked(bool(v)))
        return w, w.isChecked
    if f.type == "int" and f.suffix.strip() == "s" and (f.max or 0) >= 600:
        return make_duration(f, value, on_change)
    if f.type == "int":
        w = QSpinBox()
        w.setRange(int(f.min if f.min is not None else -10 ** 9), int(f.max if f.max is not None else 10 ** 9))
        w.setSingleStep(int(f.step or 1))
        w.setSuffix(f.suffix)
        w.setValue(int(value))
        w.setFixedWidth(120)
        w.setAlignment(Qt.AlignRight)
        w.valueChanged.connect(lambda _v: on_change())
        w.put_value = _put(w, lambda v: w.setValue(int(v)))
        return w, w.value
    if f.type == "float":
        w = QDoubleSpinBox()
        w.setRange(f.min if f.min is not None else -1e9, f.max if f.max is not None else 1e9)
        w.setSingleStep(f.step or 0.5)
        w.setDecimals(max(1, len(f"{f.step or 0.5:.6f}".rstrip("0").split(".")[1])))
        w.setSuffix(f.suffix)
        w.setValue(float(value))
        w.setFixedWidth(120)
        w.setAlignment(Qt.AlignRight)
        w.valueChanged.connect(lambda _v: on_change())
        w.put_value = _put(w, lambda v: w.setValue(float(v)))
        return w, w.value
    if f.type == "choice":
        w = QComboBox()
        for k, t in f.choices:
            w.addItem(t, k)
        idx = [c[0] for c in f.choices].index(value) if value in [c[0] for c in f.choices] else 0
        w.setCurrentIndex(idx)
        w.setFixedWidth(180)
        w.currentIndexChanged.connect(lambda _i: on_change())
        w.put_value = _put(w, lambda v: w.setCurrentIndex(max(0, w.findData(v))))
        return w, w.currentData
    if f.type == "time":
        w = QTimeEdit()
        w.setDisplayFormat("HH:mm")
        h, m = str(value).split(":")
        w.setTime(QTime(int(h), int(m)))
        w.setFixedWidth(100)
        w.timeChanged.connect(lambda _t: on_change())
        w.put_value = _put(w, lambda v: w.setTime(QTime(*[int(x) for x in str(v).split(":")[:2]])))
        return w, lambda: w.time().toString("HH:mm")
    # text-like
    box = QWidget()
    h = QHBoxLayout(box)
    h.setContentsMargins(0, 0, 0, 0)
    h.setSpacing(6)
    e = _WideEdit(str(value or ""))
    if f.type == "secret":
        e.setEchoMode(QLineEdit.Password)
    if f.type == "list":
        e.setPlaceholderText("@handle, @another")
    if f.type == "path":  # an empty folder setting means "the usual place": say where that is
        where = in_use(f.key)
        if where:
            # a long path keeps both ends, which are the parts that tell folders apart
            e.setPlaceholderText(where if len(where) <= 44 else where[:14] + "…" + where[-28:])
            e.setToolTip(f"In use now: {where}" + ("" if str(value or "").strip() else "  (the default; type or browse to change it)"))
    e.editingFinished.connect(on_change)
    h.addWidget(e, 1)
    if f.type in ("path", "file"):
        b = button("", "folder-open", "", "Browse")

        def browse():
            if f.type == "path":
                p = QFileDialog.getExistingDirectory(box, f.label, e.text() or in_use(f.key))
            else:
                p, _ = QFileDialog.getOpenFileName(box, f.label, e.text())
            if p:
                e.setText(QDir.toNativeSeparators(p))
                on_change()
        b.clicked.connect(browse)
        h.addWidget(b)
    box.put_value = _put(e, lambda v: e.setText(str(v or "")))
    return box, lambda: e.text().strip()


def edited_values(getters: dict, baseline: dict) -> dict:
    """The settings whose editor no longer shows what it showed when it was filled: the only ones to save.
    An editor nobody touched is left out, so it can never undo a change made somewhere else."""
    out = {}
    for k, g in getters.items():
        v = g()
        if k not in baseline or v != baseline[k]:
            out[k] = v
    return out


RESET_KEEPS = ("notify.ntfy_topic", "notify.ntfy_token", "companion.token")


def reset_keys(section) -> list[str]:
    """What "Reset section" puts back. Keys that pair a phone and the folders the data lives in stay as they are."""
    return [f.key for f in section.fields
            if f.key not in RESET_KEEPS and not (f.key.startswith("storage.") and f.type == "path")]


def in_use(key: str) -> str:
    """The folder a path setting really points at right now, whether it was typed in or left empty."""
    try:
        from ...settings import Settings
        s = Settings()
        dp = s.data_paths()
        typed = str(s.get(key) or "").strip()
        usual = {"storage.data_root": dp.root, "storage.downloads": dp.downloads, "storage.recordings": dp.recordings,
                 "storage.chatlogs": dp.chatlogs, "capture.folder": dp.screenshots}.get(key)
        return typed or (str(usual) if usual else "")
    except Exception:  # noqa: BLE001 - a hint only
        return ""


class SettingsPage(Page):
    _settings_moved = Signal(object)   # a setting changed somewhere; may be sent from another thread
    _toast_tested = Signal(str, str)

    def __init__(self, win):
        self.search = SearchBox("Search settings")
        reset = button("Reset section", "rotate-ccw", "ghost", "Put every setting on this page back to its default")
        super().__init__(win, "Settings", "Changes save automatically", [self.search, reset], scroll=False)
        reset.clicked.connect(self._reset_section)
        self.getters: dict[str, callable] = {}
        self._baseline: dict[str, object] = {}  # what each editor showed when it was last filled or saved
        self._putters: dict[str, callable] = {}
        self._settings_moved.connect(self._follow_settings)
        self._toast_tested.connect(self._toast_result)
        self.settings.on_change(self._on_settings)
        self.rows: dict[str, QWidget] = {}
        self.section_of: dict[str, int] = {}
        self._pending = False
        self._save_timer = QTimer(self)
        self._save_timer.setSingleShot(True)
        self._save_timer.timeout.connect(self._save)

        h = Split("settings", need=640, stacked_first=180)
        self.nav = QListWidget()
        self.nav.setProperty("noExport", True)
        self.nav.setMinimumWidth(150)
        self.nav.setMaximumWidth(380)
        self.nav.setIconSize(QSize(18, 18))
        t = theme.current()
        for s in SCHEMA:
            it = QListWidgetItem(icons.icon(s.icon, t.text2, 18), "  " + s.title)
            it.setSizeHint(QSize(190, 30))
            self.nav.addItem(it)
        h.addWidget(self.nav)
        self.stack = QStackedWidget()
        for i, s in enumerate(SCHEMA):
            self.stack.addWidget(QWidget())  # built the first time it is opened
        self._built: set[int] = set()
        h.addWidget(self.stack)
        h.setStretchFactor(1, 1)
        h.setSizes([200, 1000])
        self.nav.currentRowChanged.connect(self._show_section)
        self.nav.setCurrentRow(0)
        self.body.addWidget(h, 1)
        self.search.textChanged.connect(self._filter)

    # -- building --------------------------------------------------------------
    def _ensure_section(self, idx: int) -> None:
        """Sections are built on first use: opening Settings is instant, not ~1 s."""
        if idx < 0 or idx in self._built:
            return
        self._built.add(idx)
        old = self.stack.widget(idx)
        self.stack.insertWidget(idx, self._section(idx, SCHEMA[idx]))
        self.stack.removeWidget(old)
        old.deleteLater()

    def _show_section(self, idx: int) -> None:
        with frozen(self.stack):
            self._ensure_section(idx)
            self.stack.setCurrentIndex(idx)

    def _section(self, idx: int, s) -> QWidget:
        sa = QScrollArea()
        sa.setWidgetResizable(True)
        inner = QWidget()
        v = QVBoxLayout(inner)
        v.setContentsMargins(0, 0, 8, 0)
        v.setSpacing(12)
        if s.id == "notify":
            v.addWidget(self._ntfy_card())
        if s.id == "account":
            v.addWidget(self._account_card())
        if s.id == "phone":
            v.addWidget(self._phone_card())
        groups: "OrderedDict[str, list[Field]]" = OrderedDict()
        for f in s.fields:
            groups.setdefault(f.group or s.title, []).append(f)
        for gname, fields in groups.items():
            card = Card(pad=4, spacing=0)
            hdr = QWidget()
            hl = QHBoxLayout(hdr)
            hl.setContentsMargins(14, 10, 14, 2)
            hl.addWidget(label(gname, "h3"))
            card.add(hdr)
            if gname == "Events":
                card.add(self._events_matrix(fields, idx))
            else:
                for i, f in enumerate(fields):
                    if i:
                        card.add(hsep())
                    card.add(self._row(f, idx))
            v.addWidget(card)
        v.addStretch(1)
        sa.setWidget(inner)
        return sa

    def _row(self, f: Field, idx: int) -> QWidget:
        w = QWidget()
        h = QHBoxLayout(w)
        h.setContentsMargins(12, 4, 12, 4)
        h.setSpacing(10)
        tv = QVBoxLayout()
        tv.setSpacing(1)
        tl = QHBoxLayout()
        tl.setSpacing(8)
        name = _RowName(f.label)  # one line when there is room, wraps only when the card is narrow
        name.setStyleSheet("font-weight: 600;")
        tl.addWidget(name, 0, Qt.AlignVCenter)
        if f.restart:
            p = Pill("restart", "warning")
            p.setToolTip("Takes effect the next time TT HostKit starts")
            tl.addWidget(p, 0, Qt.AlignVCenter)
        if f.per_account:
            p = Pill("per account", "accent")
            p.setToolTip("You can give individual accounts their own value under Accounts → Overrides")
            tl.addWidget(p, 0, Qt.AlignVCenter)
        tl.addStretch(1)
        tv.addLayout(tl)
        if f.help:
            tv.addWidget(label(f.help, "small", wrap=True))
        h.addLayout(tv, 1)
        ed, getter = make_editor(f, self.settings.get(f.key), self._changed)
        from .accounts import _fmt_value
        default = _fmt_value(f, f.default) if f.default not in ("", None) else "automatic"
        tip = f"<b>{f.label}</b><br>{f.help}<br><br>Default: {default}"
        ed.setToolTip(tip)
        for child in ed.findChildren(QWidget):
            child.setToolTip(tip)
        w.setToolTip(tip)
        h.addWidget(ed, 0, Qt.AlignRight | Qt.AlignVCenter)
        self._track(f.key, ed, getter)
        self.rows[f.key] = w
        self.section_of[f.key] = idx
        w.setProperty("search_text", f"{f.label} {f.help} {f.key}".lower())
        return w

    def _track(self, key: str, ed: QWidget, getter) -> None:
        self.getters[key] = getter
        self._baseline[key] = getter()
        put = getattr(ed, "put_value", None)
        if put is not None:
            self._putters[key] = put

    def _on_settings(self, keys) -> None:
        """Called by the settings store on whichever thread made the change; the work is done on the UI thread."""
        try:
            self._settings_moved.emit(set(keys))
        except RuntimeError:
            pass  # the page was rebuilt

    def _follow_settings(self, keys) -> None:
        """A setting changed outside this page (the sidebar, the data manager, the phone, the engine): show the
        new value. An editor the person has just changed here is left alone, and their edit is what gets saved."""
        try:
            for k in keys:
                g = self.getters.get(k)
                if g is None or g() != self._baseline.get(k):
                    continue
                put = self._putters.get(k)
                if put is not None:
                    put(self.settings.get(k))
                self._baseline[k] = g()
            if hasattr(self, "phone_qr") and any(k.startswith("companion.") for k in keys):
                QTimer.singleShot(300, self, self._render_phone)
        except RuntimeError:
            pass  # the page was rebuilt

    def shutdown(self) -> None:
        """Before the page goes (quit, restart, a rebuild): save what was just typed and stop listening."""
        try:
            if self._save_timer.isActive():
                self._save_timer.stop()
                self._save()
        except RuntimeError:
            pass
        self.settings.off_change(self._on_settings)

    def _events_matrix(self, fields: list[Field], idx: int) -> QWidget:
        w = QWidget()
        g = QGridLayout(w)
        g.setContentsMargins(14, 4, 14, 10)
        g.setHorizontalSpacing(24)
        g.setVerticalSpacing(4)
        for c, t in enumerate(("Event", "Windows toast", "Phone (ntfy)", "ntfy priority")):
            g.addWidget(label(t, "small"), 0, c, Qt.AlignLeft if c == 0 else Qt.AlignCenter)
        by = {f.key: f for f in fields}
        from ...settings_schema import EVENT_HELP
        from ..rows import EVENT_STYLE, IconChip
        for r, (kind, lab) in enumerate(EVENT_KINDS, start=1):
            cell = QWidget()
            ch = QHBoxLayout(cell)
            ch.setContentsMargins(0, 2, 0, 2)
            ch.setSpacing(10)
            ic, tone, _c = EVENT_STYLE.get(kind, ("bell", "neutral", ""))
            ch.addWidget(IconChip(ic, tone, 28))
            cv = QVBoxLayout()
            cv.setSpacing(0)
            nm = label(lab, wrap=True)
            nm.setMinimumWidth(130)
            nm.setStyleSheet("font-weight: 600;")
            cv.addWidget(nm)
            eh = label(EVENT_HELP.get(kind, ""), "small", wrap=True)
            eh.setMinimumWidth(150)
            cv.addWidget(eh)
            ch.addLayout(cv, 1)
            g.addWidget(cell, r, 0)
            for c, suffix in enumerate(("toast", "ntfy", "priority"), start=1):
                f = by[f"notify.ev.{kind}.{suffix}"]
                ed, getter = make_editor(f, self.settings.get(f.key), self._changed)
                if suffix == "priority":
                    ed.setFixedWidth(62)
                g.addWidget(ed, r, c, Qt.AlignCenter)
                self._track(f.key, ed, getter)
                self.section_of[f.key] = idx
        g.setColumnStretch(0, 1)
        w.setProperty("search_text", " ".join(l for _k, l in EVENT_KINDS).lower() + " toast ntfy event")
        self.rows["__events__"] = w
        self.section_of["__events__"] = idx
        return w

    def _account_card(self) -> QWidget:
        """Optional TikTok sign-in. The password is typed on TikTok's own page, never into this app."""
        from ..tiktok_session import get_session
        self.session = get_session(self.settings, self.engine.dp)
        c = Card(pad=18, spacing=10)
        top = QHBoxLayout()
        top.setSpacing(10)
        top.addWidget(label("Sign in to TikTok", "h2"))
        self.acc_pill = Pill("", "neutral", dot=True)
        top.addWidget(self.acc_pill, 0, Qt.AlignVCenter)
        top.addStretch(1)
        c.add(top)
        c.add(label("Optional. Everything works without signing in. Signing in lets the Browse tab show what your "
                    "account can see, such as friends-only posts and your For You page.", "", wrap=True))
        c.add(label("You sign in on TikTok's own page inside Browse. TT HostKit never sees or stores your password; "
                    "only TikTok's sign-in cookie is kept, in the browser data on this PC.", "small", wrap=True))
        row = QHBoxLayout()
        row.setSpacing(8)
        self.acc_in = button("Sign in to TikTok", "user", "primary", "Open TikTok's sign-in page in the Browse tab")
        self.acc_in.clicked.connect(self.win.sign_in)
        self.acc_out = button("Sign out", "x", "", "Forget the sign-in on this PC. Nothing changes on TikTok's side.")
        self.acc_out.clicked.connect(self._sign_out)
        row.addWidget(self.acc_in)
        row.addWidget(self.acc_out)
        row.addStretch(1)
        c.add(row)
        self.session.changed.connect(self._account_state)
        self._account_state(self.session.signed_in)
        return c

    def _account_state(self, signed: bool):
        try:
            self.acc_pill.set("Signed in" if signed else "Not signed in", "success" if signed else "neutral")
            self.acc_in.setVisible(not signed)
            self.acc_out.setVisible(signed)
        except RuntimeError:
            pass  # page was rebuilt

    def _sign_out(self):
        from PySide6.QtWidgets import QMessageBox
        if QMessageBox.question(self, "Sign out of TikTok",
                                "Forget your TikTok sign-in on this PC? You can sign in again at any time.")                 == QMessageBox.Yes:
            self.session.sign_out()
            self.win.toast("Signed out of TikTok")

    def _ntfy_card(self) -> QWidget:
        t = theme.current()
        c = Card(pad=20)
        c.add(CardHeader("Phone notifications", "smartphone",
                         "Free push via ntfy.sh - install the ntfy app, then scan this code."))
        h = QHBoxLayout()
        h.setSpacing(10)
        self.qr = QLabel()
        self.qr.setFixedSize(176, 176)
        self.qr.setStyleSheet("background: white; border-radius: 12px; padding: 8px;")
        h.addWidget(self.qr)
        v = QVBoxLayout()
        v.setSpacing(8)
        v.addWidget(label("1.  Install ntfy from the Play Store or App Store.", "", wrap=True))
        v.addWidget(label("2.  Scan the code (or open the link) and tap Subscribe.", "", wrap=True))
        v.addWidget(label("3.  Switch on “ntfy push to phone” below and send a test.", "", wrap=True))
        self.ntfy_link = ElideLabel("", "mono")
        v.addSpacing(4)
        v.addWidget(self.ntfy_link)
        v.addWidget(label("Anyone with this topic name can read your alerts. Regenerate it if it leaks.", "small", wrap=True))
        bh = FlowLayout(spacing=8)
        test_n = button("Send test to phone", "send", "primary", "Send a test alert to your phone to check the ntfy app is set up")
        test_t = button("Test Windows toast", "bell", "", "Show a test pop-up on this PC")
        copy = button("", "copy", "", "Copy link")
        regen = button("New topic", "refresh-cw", "ghost", "Make a new private channel name - use it if someone else may know the old one")
        test_n.clicked.connect(self._test_ntfy)
        test_t.clicked.connect(self._test_toast)
        copy.clicked.connect(lambda: (QGuiApplication.clipboard().setText(self.settings.ntfy_url()),
                                      self.win.toast("Link copied")))
        regen.clicked.connect(self._regen)
        look = button("See it on a phone", "smartphone", "", "Show how alerts look on a phone's lock screen. No phone needed")
        look.clicked.connect(self._alert_preview)
        for b in (test_n, look, test_t, copy, regen):
            bh.addWidget(b)
        v.addLayout(bh)
        v.addStretch(1)
        h.addLayout(v, 1)
        c.add(h)
        self._render_qr()
        return c

    def _phone_card(self) -> QWidget:
        """Pairing a phone with the companion app: the code to scan, the address, and what to do if it does not open."""
        c = Card(pad=20)
        c.add(CardHeader("TT HostKit on your phone", "smartphone",
                         "Who is live, replays with chat, gifters and analytics, in your phone's browser. Your own network only."))
        h = QHBoxLayout()
        h.setSpacing(10)
        self.phone_qr = QLabel()
        self.phone_qr.setFixedSize(176, 176)
        self.phone_qr.setAlignment(Qt.AlignCenter)
        self.phone_qr.setStyleSheet("background: white; color: #555; border-radius: 12px; padding: 8px;")
        h.addWidget(self.phone_qr)
        v = QVBoxLayout()
        v.setSpacing(8)
        v.addWidget(label("1.  Switch on “Phone app” below.", "", wrap=True))
        v.addWidget(label("2.  Put the phone on the same Wi-Fi as this PC.", "", wrap=True))
        v.addWidget(label("3.  Point the phone's camera at the code and open the link.", "", wrap=True))
        v.addWidget(label("4.  In the phone's browser menu choose “Add to Home screen”.", "", wrap=True))
        self.phone_link = ElideLabel("", "mono")
        v.addSpacing(4)
        v.addWidget(self.phone_link)
        self.phone_state = label("", "small", wrap=True)
        v.addWidget(self.phone_state)
        bh = FlowLayout(spacing=8)
        copy = button("Copy link", "copy", "", "Copy the pairing link, to send to your own phone")
        regen = button("New key", "refresh-cw", "ghost", "Make a new pairing key. Every phone has to scan the new code again")
        copy.clicked.connect(self._phone_copy)
        regen.clicked.connect(self._phone_regen)
        tryit = button("Try it on this PC", "smartphone", "primary", "Open the phone app in a phone-sized window on this computer. No phone needed")
        tryit.clicked.connect(self._phone_try)
        for b in (tryit, copy, regen):
            bh.addWidget(b)
        v.addLayout(bh)
        v.addStretch(1)
        h.addLayout(v, 1)
        c.add(h)
        self._render_phone()
        return c

    def _phone_url(self) -> str:
        from ... import companion
        return companion.pair_url(int(self.settings.get("companion.port")), str(self.settings.get("companion.token") or ""))

    def _render_phone(self):
        try:
            self._render_phone_now()
        except RuntimeError:
            pass  # the page was rebuilt

    def _render_phone_now(self):
        on = bool(self.settings.get("companion.enabled"))
        srv = getattr(self.engine, "companion", None)
        if not on:
            self.phone_qr.setPixmap(QPixmap())
            self.phone_qr.setText("Switch on\n“Phone app”\nbelow")
            self.phone_link.setText("")
            self.phone_state.setText("Off. Nothing is served until you switch it on.")
            return
        if srv is None:
            self.phone_qr.setPixmap(QPixmap())
            self.phone_qr.setText("Not running")
            self.phone_link.setText("")
            self.phone_state.setText("The phone app could not start on this port: " + (getattr(self.engine, "companion_error", "") or "it starts when checking starts")
                                     + ". Try another port below.")
            return
        import qrcode
        url = self._phone_url()
        buf = io.BytesIO()
        qrcode.make(url, box_size=8, border=1).save(buf, "PNG")
        pm = QPixmap()
        pm.loadFromData(buf.getvalue())
        self.phone_qr.setText("")
        self.phone_qr.setPixmap(pm.scaled(160, 160, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        self.phone_link.setText(url.split("?")[0] + "?k=…")
        self.phone_state.setText("Running. If the phone cannot open it: check both are on the same Wi-Fi, and allow TT HostKit (Python) on "
                                 "private networks if Windows Firewall asks. The code is a key: do not share a picture of it.")

    def _phone_copy(self):
        if not self.settings.get("companion.enabled"):
            self.win.toast("Switch on “Phone app” first")
            return
        QGuiApplication.clipboard().setText(self._phone_url())
        self.win.toast("Pairing link copied. Send it only to your own phone")

    def _phone_try(self):
        """The phone app in a phone-sized window on this computer, for trying it without a phone."""
        if not self.settings.get("companion.enabled"):
            self.win.toast("Switch on “Phone app” first")
            return
        if getattr(self.engine, "companion", None) is None:
            self.win.toast("The phone app is not running. Try another port below", "danger")
            return
        from ... import companion
        from .. import phone_preview
        url = companion.pair_url(int(self.settings.get("companion.port")), str(self.settings.get("companion.token") or ""), "127.0.0.1")
        how = phone_preview.open_phone_app(url, self.engine.dp.cache / "PhonePreview")
        self.win.toast("Opened in a phone-sized window" if how == "window" else "Opened in your usual browser, which keeps the address and its key in its history. Make the window narrow to see it as a phone does")

    def _alert_preview(self):
        from ... import paths
        from .. import phone_preview
        phone_preview.AlertPreview(self.settings, paths.ASSETS_DIR / "app_512.png", self).exec()

    def _phone_regen(self):
        from ... import companion
        self.settings.set("companion.token", companion.new_token())
        self.win.toast("New key made. Scan the new code on each phone")

    def _render_qr(self):
        import qrcode
        url = self.settings.ntfy_url()
        img = qrcode.make(url, box_size=8, border=1)
        buf = io.BytesIO()
        img.save(buf, "PNG")
        pm = QPixmap()
        pm.loadFromData(buf.getvalue())
        self.qr.setPixmap(pm.scaled(160, 160, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        self.ntfy_link.setText(url)

    # -- actions ---------------------------------------------------------------------
    def _regen(self):
        import secrets
        self.settings.set("notify.ntfy_topic", "tthostkit-" + secrets.token_hex(8))
        self.win.apply_theme()  # rebuild pages so the field + QR refresh
        self.win.go("settings")
        self.win.toast("New ntfy topic - rescan the QR code on your phone")

    def _test_ntfy(self):
        import threading
        def go():
            try:
                self.engine.notifier.ntfy("TT HostKit test", "Phone notifications are working.", "", 3, "", "new_post")
                msg, tone = "Test sent to ntfy", "success"
            except Exception as e:
                msg, tone = f"ntfy failed: {e}", "danger"
            QTimer.singleShot(0, self, lambda: self.win.toast(msg, tone))
        threading.Thread(target=go, daemon=True).start()

    def _test_toast(self):
        import threading
        notifier = self.engine.notifier
        silent = not self.settings.get("notify.toast_sound")
        sound, sound_file = str(self.settings.get("notify.sound")), str(self.settings.get("notify.sound_file"))

        def go():  # waits up to 8 s for Windows, so not on the UI thread
            try:
                notifier.toast("TT HostKit", "Windows notifications are working.",
                               buttons=[("Open app", "show"), ("Mute", "mute")],
                               silent=silent, sound=sound, sound_file=sound_file, wait=8)
                msg, tone = "Toast sent", "success"
            except Exception as e:  # noqa: BLE001 - shown to the person
                msg, tone = f"Toast failed: {e}", "danger"
            try:
                self._toast_tested.emit(msg, tone)
            except RuntimeError:
                pass  # the page was rebuilt
        threading.Thread(target=go, daemon=True).start()

    def _toast_result(self, msg: str, tone: str):
        self.win.toast(msg, tone)

    def _changed(self):
        self._save_timer.start(350)

    def _save(self):
        values = edited_values(self.getters, self._baseline)
        changed = self.settings.set_many(values)
        self._baseline.update(values)
        if changed:
            restart = [k for k in changed if k in ("network.proxy",) or k.startswith("storage.") and "keep" not in k]
            self.win.toast("Saved" + (" - restart to apply" if restart else ""), "success")
            if "notify.ntfy_topic" in changed or "notify.ntfy_server" in changed:
                self._render_qr()

    def _reset_section(self):
        s = SCHEMA[self.stack.currentIndex()]
        keys = reset_keys(s)
        from PySide6.QtWidgets import QMessageBox
        if QMessageBox.question(self, "Reset section",
                                f"Put every setting in “{s.title}” back to its default? Folders and keys are kept.") != QMessageBox.Yes:
            return
        self._save_timer.stop()  # an edit still waiting to be saved must not undo the reset
        if keys:
            self.settings.reset(keys)
        cur = self.stack.currentIndex()
        self.win.apply_theme()
        self.win.go("settings")
        self.win.page("settings").nav.setCurrentRow(cur)
        self.win.toast(f"{s.title} reset to defaults")

    def _filter(self, text: str):
        q = text.strip().lower()
        if q:  # searching looks in every section, so build the rest now
            for i in range(len(SCHEMA)):
                self._ensure_section(i)
        hits = set()
        for key, w in self.rows.items():
            ok = not q or q in (w.property("search_text") or "")
            w.setVisible(ok)
            if ok and q and key in self.section_of:
                hits.add(self.section_of[key])
        for i in range(self.nav.count()):
            self.nav.item(i).setHidden(bool(q) and i not in hits)
        if q and hits and self.stack.currentIndex() not in hits:
            self.nav.setCurrentRow(min(hits))

    def refresh(self):
        pass
