"""Settings page, generated from settings_schema.SCHEMA. Changes save as you go."""
from __future__ import annotations

import io
import logging
from collections import OrderedDict

from PySide6.QtCore import QDir, QEvent, QSize, Qt, QTime, QTimer, Signal
from PySide6.QtGui import QFont, QFontMetrics, QGuiApplication, QPixmap
from PySide6.QtWidgets import (QComboBox, QDoubleSpinBox, QFileDialog, QGridLayout, QHBoxLayout, QLabel, QLineEdit,
                               QListWidget, QListWidgetItem, QScrollArea, QSpinBox, QStackedWidget, QTimeEdit,
                               QVBoxLayout, QWidget)

from ...settings_schema import (AREA_KEYS, ESSENTIAL, EVENT_KINDS, FIELDS, PINNED_FIRST, SCHEMA, SECTION_SUMMARY, Field,
                                always_shown)
from .. import icons, rtl, theme
from ..widgets import (Card, CardHeader, ElideLabel, EmptyState, FlowLayout, Pill, SearchBox, Split, Toggle, button, frozen,
                       hsep, label, save_ui_state, set_icon, ui_state)
from .base import Page
from ... import i18n
from ...i18n import N_, ntr, tr
from ...settings_schema import shown_label


DURATION_UNITS = [(N_("sec"), 1), (N_("min"), 60), (N_("hours"), 3600), (N_("days"), 86400)]   # i18n: units of time in a drop-down beside a number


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
    units = [(n, m) for n, m in DURATION_UNITS if m <= (f.max or 86400)]
    for n, m in units:
        unit.addItem(tr(n), m)
    unit.setFixedWidth(max(86, unit.sizeHint().width()))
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
        w.setSuffix(tr(f.suffix))
        w.setValue(int(value))
        w.setFixedWidth(max(120, w.sizeHint().width()))
        w.setAlignment(Qt.AlignRight)
        w.valueChanged.connect(lambda _v: on_change())
        w.put_value = _put(w, lambda v: w.setValue(int(v)))
        return w, w.value
    if f.type == "float":
        w = QDoubleSpinBox()
        w.setRange(f.min if f.min is not None else -1e9, f.max if f.max is not None else 1e9)
        w.setSingleStep(f.step or 0.5)
        w.setDecimals(max(1, len(f"{f.step or 0.5:.6f}".rstrip("0").split(".")[1])))
        w.setSuffix(tr(f.suffix))
        w.setValue(float(value))
        w.setFixedWidth(max(120, w.sizeHint().width()))
        w.setAlignment(Qt.AlignRight)
        w.valueChanged.connect(lambda _v: on_change())
        w.put_value = _put(w, lambda v: w.setValue(float(v)))
        return w, w.value
    if f.type == "choice":
        w = QComboBox()
        for k, t in f.choices:
            w.addItem(tr(t), k)
        idx = [c[0] for c in f.choices].index(value) if value in [c[0] for c in f.choices] else 0
        w.setCurrentIndex(idx)
        w.setFixedWidth(max(180, w.sizeHint().width()))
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
        e.setPlaceholderText(tr("@handle, @another"))
    if f.type == "path":  # an empty folder setting means "the usual place": say where that is
        where = in_use(f.key)
        if where:
            # a long path keeps both ends, which are the parts that tell folders apart
            e.setPlaceholderText(where if len(where) <= 44 else where[:14] + "…" + where[-28:])
            e.setToolTip(tr("In use now: {where}", where=where) if str(value or "").strip()
                         else tr("In use now: {where}  (the default; type or browse to change it)", where=where))
    e.editingFinished.connect(on_change)
    h.addWidget(e, 1)
    if f.type in ("path", "file"):
        b = button("", "folder-open", "", tr("Browse"))

        def browse():
            if f.type == "path":
                p = QFileDialog.getExistingDirectory(box, shown_label(f), e.text() or in_use(f.key))
            else:
                p, _ = QFileDialog.getOpenFileName(box, shown_label(f), e.text())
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


RESET_KEEPS = ("notify.ntfy_topic", "notify.ntfy_token", "companion.token", "notify.discord_webhook", "notify.telegram_token", "notify.telegram_chat")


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


class PhonePairing(QWidget):
    """Pairing a phone with the companion app: the code to scan, the address, and what to do if it does not
    open. Used on the Settings page and in the first-run setup. It follows the phone settings by itself."""
    _moved = Signal()   # a phone setting changed; may be sent from another thread

    def __init__(self, settings, engine, toast, steps: bool = True, switch_above: bool = False, parent=None):
        super().__init__(parent)
        self.settings, self.engine, self._toast = settings, engine, toast
        self._above = switch_above
        h = QHBoxLayout(self)
        h.setContentsMargins(0, 0, 0, 0)
        h.setSpacing(12)
        self.qr = QLabel()
        self.qr.setFixedSize(176, 176)
        self.qr.setAlignment(Qt.AlignCenter)
        self.qr.setAccessibleName(tr("Pairing code for the phone app"))
        self.qr.setStyleSheet("background: white; color: #555; border-radius: 12px; padding: 8px;")
        h.addWidget(self.qr, 0, Qt.AlignTop)
        v = QVBoxLayout()
        v.setSpacing(8)
        if steps:
            v.addWidget(label(tr("1.  Switch on “Phone app” below."), "", wrap=True))
        for line in (tr("Put the phone on the same Wi-Fi as this PC.") if not steps else tr("2.  Put the phone on the same Wi-Fi as this PC."),
                     tr("Point the phone's camera at the code and open the link.") if not steps else tr("3.  Point the phone's camera at the code and open the link."),
                     tr("In the phone's browser menu choose “Add to Home screen”.") if not steps else tr("4.  In the phone's browser menu choose “Add to Home screen”.")):
            v.addWidget(label(line, "", wrap=True))
        self.link = ElideLabel("", "mono")
        v.addSpacing(4)
        v.addWidget(self.link)
        self.state = label("", "small", wrap=True)
        v.addWidget(self.state)
        bh = FlowLayout(spacing=8)
        tryit = button(tr("Try it on this PC"), "smartphone", "primary" if steps else "",
                       tr("Open the phone app in a phone-sized window on this computer. No phone needed"))
        copy = button(tr("Copy link"), "copy", "", tr("Copy the pairing link, to send to your own phone"))
        regen = button(tr("New key"), "refresh-cw", "ghost", tr("Make a new pairing key for your own code. Phones paired with your code scan the new one; people you added keep their own links"))
        tryit.clicked.connect(self.try_it)
        copy.clicked.connect(self.copy_link)
        regen.clicked.connect(self.new_key)
        for b in (tryit, copy, regen):
            b.setAccessibleName(b.text())
            b.setAutoDefault(False)
            bh.addWidget(b)
        v.addLayout(bh)
        v.addStretch(1)
        h.addLayout(v, 1)
        self._moved.connect(self._later)
        self.settings.on_change(self._on_settings)
        self.render()

    def _on_settings(self, keys) -> None:
        if any(k.startswith("companion.") for k in keys):
            try:
                self._moved.emit()
            except RuntimeError:
                pass  # the widget is gone

    def _later(self) -> None:
        QTimer.singleShot(300, self, self.render)  # the window starts or stops the phone app first

    def shutdown(self) -> None:
        self.settings.off_change(self._on_settings)

    def url(self) -> str:
        from ... import companion
        return companion.pair_url(int(self.settings.get("companion.port")), str(self.settings.get("companion.token") or ""))

    def render(self) -> None:
        try:
            self._render()
        except RuntimeError:
            pass  # the page was rebuilt

    def _qr_look(self, code: bool) -> None:
        """A code is read on white, in either theme (with a thin line round it, so it has an edge on a light
        card). While there is no code, the square is a quiet placeholder in the theme's own colours, not a
        bright white block on the dark theme."""
        t = theme.current()
        self.qr.setStyleSheet(f"background: white; color: #555; border: 1px solid {t.border}; border-radius: 12px; padding: 8px;" if code else
                              f"background: {t.surface2}; color: {t.text2}; border: 1px dashed {t.border_strong}; border-radius: 12px; padding: 8px;")

    def _render(self) -> None:
        self._qr_look(False)
        on = bool(self.settings.get("companion.enabled"))
        srv = getattr(self.engine, "companion", None)
        if not on:
            self.qr.setPixmap(QPixmap())
            self.qr.setText(tr("Switch on\n“Phone app”\nabove") if self._above else tr("Switch on\n“Phone app”\nbelow"))
            self.link.setText("")
            self.state.setText(tr("Off. Nothing is served until you switch it on."))
            return
        if srv is None:
            self.qr.setPixmap(QPixmap())
            self.qr.setText(tr("Not running"))
            self.link.setText("")
            why = getattr(self.engine, "companion_error", "") or tr("it starts when checking starts")
            self.state.setText(tr("The phone app could not start on this port: {why}. Try another port in Settings → Phone app.", why=why)
                               if self._above else tr("The phone app could not start on this port: {why}. Try another port below.", why=why))
            return
        import qrcode
        url = self.url()
        buf = io.BytesIO()
        qrcode.make(url, box_size=8, border=1).save(buf, "PNG")
        pm = QPixmap()
        pm.loadFromData(buf.getvalue())
        self._qr_look(True)
        self.qr.setText("")
        self.qr.setPixmap(pm.scaled(160, 160, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        self.link.setText(url.split("?")[0] + "?k=…")
        self.state.setText(tr("Running. If the phone cannot open it: check both are on the same Wi-Fi, and allow TT HostKit (Python) on "
                           "private networks if Windows Firewall asks. The code is a key: do not share a picture of it."))

    def copy_link(self) -> None:
        if not self.settings.get("companion.enabled"):
            self._toast(tr("Switch on “Phone app” first"))
            return
        QGuiApplication.clipboard().setText(self.url())
        self._toast(tr("Pairing link copied. Send it only to your own phone"))

    def try_it(self) -> None:
        """The phone app in a phone-sized window on this computer, for trying it without a phone."""
        if not self.settings.get("companion.enabled"):
            self._toast(tr("Switch on “Phone app” first"))
            return
        if getattr(self.engine, "companion", None) is None:
            self._toast(tr("The phone app is not running. Try another port in Settings → Phone app"), "danger")
            return
        from ... import companion
        from .. import phone_preview
        url = companion.pair_url(int(self.settings.get("companion.port")), str(self.settings.get("companion.token") or ""), "127.0.0.1")
        how = phone_preview.open_phone_app(url, self.engine.dp.cache / "PhonePreview")
        self._toast(tr("Opened in a phone-sized window") if how == "window" else tr("Opened in your usual browser, which keeps the address and its key in its history. Make the window narrow to see it as a phone does"))

    def new_key(self) -> None:
        from ... import companion
        self.settings.set("companion.token", companion.new_token())
        self._toast(tr("New key made for your own code. Phones paired with it scan the new code; people you added keep their links"))


class _Twin:
    """A second editor for a setting that already has one on the page: Essentials shows a setting that its own
    section shows too. Each keeps its own "what I showed last", so an edit in one is saved and then shown in the other."""
    __slots__ = ("key", "getter", "put", "base")

    def __init__(self, key: str, getter, put, base):
        self.key, self.getter, self.put, self.base = key, getter, put, base


class _Advanced:
    """The "Advanced" part of one section: the button that opens it and the box of cards it opens."""
    __slots__ = ("sid", "btn", "box", "cards")

    def __init__(self, sid: str, btn, box, cards):
        self.sid, self.btn, self.box, self.cards = sid, btn, box, cards


AREAS_GROUP = "Show these areas"     # a group name of the schema: collected with it, translated where drawn
AREAS_NOTE = N_("Hide the parts of the menu you do not use. Nothing is deleted, and Settings and About are always shown.")
ESSENTIALS_ROW = 0     # the row of "Essentials" in the section list; SCHEMA[i] is at row i + 1
NAV_TIP = Qt.UserRole + 7   # on a row of the section list: what the section is for, shown as its tooltip
_last_row = ESSENTIALS_ROW   # where the person was, so a rebuild of the pages (a theme change) comes back to it


def ordered(fields) -> list:
    """A section's settings in schema order, with the few pinned ones (Language, when it exists) first."""
    return sorted(fields, key=lambda f: 0 if f.key in PINNED_FIRST else 1)


def search_text(section, f: Field) -> str:
    """Everything a search looks at for one setting: its name, its help, its key, its group and its section."""
    english = f"{f.label} {f.help} {f.key} {f.group} {section.title}"
    if i18n.language() == i18n.SOURCE:
        return english.lower()
    return f"{english} {shown_label(f)} {tr(f.help)} {tr(f.group)} {tr(section.title)}".lower()   # found in either language


def matching_keys(query: str) -> set[str]:
    """The settings a search finds. Empty for an empty search."""
    q = query.strip().lower()
    if not q:
        return set()
    return {f.key for s in SCHEMA for f in s.fields if q in search_text(s, f)}


def advanced_text(n: int) -> str:
    return ntr("Advanced: {n} more setting", "Advanced: {n} more settings", n)


def match_text(n: int) -> str:
    if n == 0:
        return tr("No settings match")
    return ntr("{n} setting matches", "{n} settings match", n)


class SettingsPage(Page):
    _settings_moved = Signal(object)   # a setting changed somewhere; may be sent from another thread
    _toast_tested = Signal(str, str)

    def __init__(self, win):
        self.search = SearchBox(tr("Search settings"))
        self.search.setAccessibleName(tr("Search settings"))
        self.search.setToolTip(tr("Looks in every section, including the advanced settings"))
        self.count = label("", "small")
        self.count.setAccessibleName(tr("Number of settings the search found"))
        self.count.hide()
        st = ui_state()
        self._adv_open: dict = st.setdefault("settings_advanced", {}) if isinstance(st.get("settings_advanced", {}), dict) else {}
        self._all_adv = bool(st.get("settings_all_advanced", False))
        self.all_toggle = Toggle(self._all_adv)
        self.all_toggle.setAccessibleName(tr("Show all advanced settings"))
        all_box = QWidget()
        ab = QHBoxLayout(all_box)
        ab.setContentsMargins(0, 0, 0, 0)
        ab.setSpacing(6)
        ab.addWidget(self.all_toggle)
        ab.addWidget(label(tr("Show all advanced")))
        for w in (all_box, self.all_toggle):
            w.setToolTip(tr("Open the advanced settings of every section. Off: each section remembers whether you opened its own"))
        self.reset_btn = button(tr("Reset section"), "rotate-ccw", "ghost", tr("Put every setting on this page back to its default"))
        self.reset_btn.setAccessibleName(tr("Reset section"))
        super().__init__(win, tr("Settings"), tr("Changes save automatically"), [self.count, self.search, all_box, self.reset_btn], scroll=False)
        self.reset_btn.clicked.connect(self._reset_section)
        self.all_toggle.toggled.connect(self._set_all_advanced)
        self.getters: dict[str, callable] = {}
        self._baseline: dict[str, object] = {}  # what each editor showed when it was last filled or saved
        self._putters: dict[str, callable] = {}
        self._twins: list[_Twin] = []
        self._settings_moved.connect(self._follow_settings)
        self._toast_tested.connect(self._toast_result)
        self.settings.on_change(self._on_settings)
        self.rows: dict[str, QWidget] = {}          # the first row built for each setting
        self.section_of: dict[str, int] = {}        # the row in the section list of each setting's own section
        self._refs: list[tuple[str, QWidget, int]] = []   # every row on the page: (setting, row, section-list row)
        self._cards: list[tuple[QWidget, list[QWidget]]] = []
        self._specials: list[tuple[QWidget, str, int]] = []   # cards that are not settings: (card, words, row)
        self._summaries: list[QWidget] = []
        self._advanced: dict[int, _Advanced] = {}
        self._event_rows: list[tuple[list[str], list[QWidget]]] = []
        self._events_box: QWidget | None = None
        self._searching = False
        self._own: dict[str, list[str]] = {}        # setting -> the accounts that use their own value for it
        try:
            for a in self.db.accounts():
                for k in (a.get("overrides") or {}):
                    self._own.setdefault(k, []).append("@" + str(a.get("handle") or ""))
        except Exception:  # noqa: BLE001 - only a marker on the row
            self._own = {}
        self._pending = False
        self._save_timer = QTimer(self)
        self._save_timer.setSingleShot(True)
        self._save_timer.timeout.connect(self._save)

        h = Split("settings", need=640, stacked_first=180)
        self.nav = QListWidget()
        self.nav.setProperty("noExport", True)
        self.nav.setAccessibleName(tr("Settings sections"))
        self.nav.setMinimumWidth(150)
        self.nav.setMaximumWidth(380)
        self.nav.setIconSize(QSize(18, 18))
        t = theme.current()
        first = QListWidgetItem(icons.icon("star", t.text2, 18), "  " + tr("Essentials"))
        row_h = max(30, self.nav.fontMetrics().height() + 12)    # taller scripts (Gujarati, Devanagari, Thai) are not clipped
        # A row asks for no width of its own, so it is as wide as the list and no wider. (It asked for 190,
        # and the list may be as narrow as 150: that difference was the stray scrollbar under the list.)
        first.setSizeHint(QSize(0, row_h))
        first.setData(NAV_TIP, tr("The settings most people need, from every section, on one page"))
        self.nav.addItem(first)
        for s in SCHEMA:
            it = QListWidgetItem(icons.icon(s.icon, t.text2, 18), "  " + tr(s.title))
            it.setSizeHint(QSize(0, row_h))
            it.setData(NAV_TIP, tr(SECTION_SUMMARY.get(s.id, "")))
            self.nav.addItem(it)
        self.nav.setTextElideMode(Qt.ElideRight)
        self.nav.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.nav.viewport().installEventFilter(self)
        self._nav_tips()
        h.addWidget(self.nav)
        self.stack = QStackedWidget()
        for _i in range(len(SCHEMA) + 1):
            self.stack.addWidget(QWidget())  # built the first time it is opened
        self._nomatch = QWidget()
        self._nomatch_lay = QVBoxLayout(self._nomatch)
        self._nomatch_lay.setContentsMargins(0, 0, 0, 0)
        self.stack.addWidget(self._nomatch)
        self._built: set[int] = set()
        h.addWidget(self.stack)
        h.setStretchFactor(1, 1)
        h.setSizes([200, 1000])
        self.nav.currentRowChanged.connect(self._show_section)
        self.nav.setCurrentRow(_last_row if 0 <= _last_row <= len(SCHEMA) else ESSENTIALS_ROW)
        self.body.addWidget(h, 1)
        self.search.textChanged.connect(self._filter)

    # -- finding a section -----------------------------------------------------
    def row_of(self, section_id: str) -> int:
        """The row in the section list of a section ("notify", "storage", …); "essentials" is the first."""
        if section_id == "essentials":
            return ESSENTIALS_ROW
        return [s.id for s in SCHEMA].index(section_id) + 1

    def open_section(self, section_id: str) -> None:
        self.nav.setCurrentRow(self.row_of(section_id))

    def _section_at(self, row: int):
        return SCHEMA[row - 1] if 1 <= row <= len(SCHEMA) else None

    # -- building --------------------------------------------------------------
    def _ensure_section(self, idx: int) -> None:
        """Sections are built on first use: opening Settings is instant, not ~1 s."""
        if idx < 0 or idx > len(SCHEMA) or idx in self._built:
            return
        self._built.add(idx)
        old = self.stack.widget(idx)
        self.stack.insertWidget(idx, self._essentials(idx) if idx == ESSENTIALS_ROW else self._section(idx, SCHEMA[idx - 1]))
        self.stack.removeWidget(old)
        old.deleteLater()
        self._apply_advanced(idx)

    def eventFilter(self, obj, e) -> bool:
        if e.type() == QEvent.Resize and obj is self.nav.viewport():
            self._nav_tips()
        return super().eventFilter(obj, e)

    def _nav_tips(self) -> None:
        """A section name too long for the list ends in "…": then its tooltip starts with the whole name."""
        fm = self.nav.fontMetrics()
        room = self.nav.viewport().width() - self.nav.iconSize().width() - 22   # the icon, its gap and the row's padding
        for i in range(self.nav.count()):
            it = self.nav.item(i)
            what = it.data(NAV_TIP) or ""
            cut = fm.horizontalAdvance(it.text()) > room
            it.setToolTip((it.text().strip() + "\n" + what).strip() if cut else what)

    def _show_section(self, idx: int) -> None:
        global _last_row
        if idx < 0:
            return
        with frozen(self.stack):
            self._ensure_section(idx)
            self.stack.setCurrentIndex(idx)
        _last_row = idx
        self.reset_btn.setEnabled(idx != ESSENTIALS_ROW)
        self.reset_btn.setToolTip(tr("Put every setting on this page back to its default") if idx != ESSENTIALS_ROW
                                  else tr("Open a section on the left to put its settings back to their defaults"))

    def _scroller(self) -> tuple[QScrollArea, QVBoxLayout]:
        sa = QScrollArea()
        sa.setWidgetResizable(True)
        sa.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)   # last resort: nothing is ever out of reach
        inner = QWidget()
        # at most 960 px wide: on a wide window a switch otherwise sat far across the page from its label
        inner.setMaximumWidth(960)
        v = QVBoxLayout(inner)
        v.setContentsMargins(0, 0, 8, 0)
        v.setSpacing(12)
        sa.setWidget(inner)
        return sa, v

    def _essentials(self, idx: int) -> QWidget:
        """Every essential setting on one page, a card per section, then the areas and the first-run setup."""
        sa, v = self._scroller()
        v.addWidget(label(tr("The settings most people need. Everything else is in its own section on the left, under “Advanced”."),
                          "small", wrap=True))
        for n, s in enumerate(SCHEMA, start=1):
            fields = [f for f in ordered(s.fields) if f.key in ESSENTIAL]
            if not fields:
                continue
            more = button(tr("More"), rtl.icon_name("chevron-right"), "ghost", tr("Open every setting in “{title}”", title=tr(s.title)))
            more.setAccessibleName(tr("Open the {title} section", title=tr(s.title)))
            more.clicked.connect(lambda _c=False, n=n: self.nav.setCurrentRow(n))
            v.addWidget(self._group_card(s.title, fields, idx, action=more, icon=s.icon))
        areas = [FIELDS[k] for k in AREA_KEYS if k in FIELDS]
        if areas:
            v.addWidget(self._group_card(AREAS_GROUP, areas, idx, note=AREAS_NOTE, icon="eye"))
        v.addWidget(self._setup_card())
        v.addStretch(1)
        return sa

    def _setup_card(self) -> QWidget:
        c = Card(pad=4, spacing=0)
        w = QWidget()
        h = QHBoxLayout(w)
        h.setContentsMargins(14, 10, 12, 10)
        h.setSpacing(10)
        tv = QVBoxLayout()
        tv.setSpacing(1)
        tv.addWidget(label(tr("First-run setup"), "h3"))
        tv.addWidget(label(tr("Four short steps: add an account, what to record, alerts, and the phone app. "
                           "It changes the same settings as this page."), "small", wrap=True))
        h.addLayout(tv, 1)
        again = button(tr("Run setup again"), "play", "", tr("Open the four-step setup that was shown the first time TT HostKit started"))
        again.setAccessibleName(tr("Run setup again"))
        again.clicked.connect(self._run_setup)
        h.addWidget(again, 0, Qt.AlignRight | Qt.AlignVCenter)
        c.add(w)
        return c

    def _run_setup(self) -> None:
        from .. import firstrun
        if self._save_timer.isActive():   # what was just typed here is saved before the setup shows it
            self._save_timer.stop()
            self._save()
        firstrun.open(self.win)

    def _section(self, idx: int, s) -> QWidget:
        sa, v = self._scroller()
        summary = label(tr(SECTION_SUMMARY.get(s.id, "")), "small", wrap=True)
        if summary.text():
            v.addWidget(summary)
            self._summaries.append(summary)
        if s.id == "notify":
            self._special(v, self._ntfy_card(), "phone notifications ntfy push qr code scan subscribe test toast topic", idx)
        # Cards other parts of the app put on a section. One that cannot be built is left out (and logged):
        # it must never take the section's settings with it.
        if s.id == "notify":   # a team's Discord channel or Telegram chat: the two switches, the keys and the test buttons
            try:
                from ..share import team_alerts_card
                self._special(v, team_alerts_card(self.win), "discord telegram team alerts webhook bot token chat id send a test message", idx)
            except Exception:  # noqa: BLE001
                logging.getLogger("tthostkit").exception("settings: the team alerts card could not be built")
        if s.id == "storage":  # one file with everything, to carry to another PC
            try:
                from ..transfer import move_card
                self._special(v, move_card(self.win), "move data to another pc computer export import bundle copy transfer backup", idx)
            except Exception:  # noqa: BLE001
                logging.getLogger("tthostkit").exception("settings: the move-to-another-PC card could not be built")
        if s.id == "account":
            self._special(v, self._account_card(), "sign in to tiktok account login password cookie sign out", idx)
        if s.id == "phone":
            self._special(v, self._phone_card(), "phone app pair pairing qr code scan wi-fi home screen key link", idx)
        if s.id == "phone":    # the people who can connect besides the owner, each with a link of their own and an access level
            try:
                from ..team import TeamPanel
                self._special(v, TeamPanel(self.win), "people team person helper view only full access pairing link add remove new link", idx)
            except Exception:  # noqa: BLE001
                logging.getLogger("tthostkit").exception("settings: the people-who-can-connect card could not be built")
        fields = ordered(s.fields)
        for f in fields:
            self.section_of[f.key] = idx
        shown = [f for f in fields if always_shown(f.key)]
        rest = [f for f in fields if not always_shown(f.key)]
        for gname, group in self._groups(s, shown).items():
            v.addWidget(self._group_card(gname, group, idx, note=AREAS_NOTE if gname == AREAS_GROUP else ""))
        if rest:
            btn = button(advanced_text(len(rest)), rtl.icon_name("chevron-right"), "ghost",
                         tr("Show or hide the settings most people never need to change"))
            btn.setCheckable(True)
            btn.setAccessibleName(tr("Advanced settings of {title}", title=tr(s.title)))
            btn.setStyleSheet(f"text-align: {theme.text_align_start()}; font-weight: 600; padding: 6px 10px;")
            btn.clicked.connect(lambda on, sid=s.id, idx=idx: self._toggle_advanced(sid, idx, on))
            v.addWidget(btn)
            box = QWidget()
            bl = QVBoxLayout(box)
            bl.setContentsMargins(0, 0, 0, 0)
            bl.setSpacing(12)
            cards = []
            for gname, group in self._groups(s, rest).items():
                if gname == "Events":   # the whole table, with the two essential ones in it too
                    card = self._events_card([f for f in fields if f.group == "Events"], idx)
                else:
                    card = self._group_card(gname, group, idx)
                cards.append(card)
                bl.addWidget(card)
            v.addWidget(box)
            self._advanced[idx] = _Advanced(s.id, btn, box, cards)
        v.addStretch(1)
        return sa

    @staticmethod
    def _groups(s, fields) -> "OrderedDict[str, list[Field]]":
        groups: "OrderedDict[str, list[Field]]" = OrderedDict()
        for f in fields:
            groups.setdefault(f.group or s.title, []).append(f)
        return groups

    def _special(self, v: QVBoxLayout, card: QWidget, words: str, idx: int) -> None:
        v.addWidget(card)
        self._specials.append((card, words, idx))

    def _card_head(self, title: str, action: QWidget | None = None, icon: str = "", note: str = "") -> QWidget:
        hdr = QWidget()
        hv = QVBoxLayout(hdr)
        hv.setContentsMargins(14, 8 if action else 10, 10 if action else 14, 2)
        hv.setSpacing(2)
        hl = QHBoxLayout()
        hl.setSpacing(7)
        if icon:
            ic = QLabel()
            ic.setPixmap(icons.pixmap(icon, theme.current().accent, 15))
            hl.addWidget(ic)
        hl.addWidget(label(tr(title), "h3"))   # a section title or group name of the schema (English data), or a text marked N_()
        hl.addStretch(1)
        if action is not None:
            hl.addWidget(action)
        hv.addLayout(hl)
        if note:
            hv.addWidget(label(tr(note), "small", wrap=True))
        return hdr

    def _group_card(self, title: str, fields: list[Field], idx: int, action: QWidget | None = None,
                    icon: str = "", note: str = "") -> QWidget:
        card = Card(pad=4, spacing=0)
        card.add(self._card_head(title, action, icon, note))
        rows = []
        for i, f in enumerate(fields):
            sep = hsep() if i else None
            if sep is not None:
                card.add(sep)
            w = self._row(f, idx)
            w._sep = sep
            card.add(w)
            rows.append(w)
        self._cards.append((card, rows))
        return card

    def _events_card(self, fields: list[Field], idx: int) -> QWidget:
        card = Card(pad=4, spacing=0)
        card.add(self._card_head(N_("Events")))
        m = self._events_matrix(fields, idx)
        m._sep = None
        card.add(m)
        self._cards.append((card, [m]))
        return card

    def _language_row(self, f: Field, idx: int) -> QWidget:
        """Language: the drop-down and, beside it, the button that always reads "English". It is not one of the
        page's saved editors: a choice is saved and applied the moment it is made."""
        from ..langpick import LanguagePicker
        w = QWidget()
        h = QHBoxLayout(w)
        h.setContentsMargins(12, 5, 12, 5)
        h.setSpacing(14)
        tv = QVBoxLayout()
        tv.setSpacing(1)
        shown = shown_label(f)
        name = _RowName(shown if shown == "Language" else f"{shown} · Language")   # findable by someone who cannot read the screen
        name.setStyleSheet("font-weight: 600;")
        tv.addWidget(name)
        hl = label(tr(f.help), "small", wrap=True)
        hl.setMinimumWidth(120)
        tv.addWidget(hl)
        h.addLayout(tv, 1)
        picker = LanguagePicker(self.settings)
        h.addWidget(picker, 0, Qt.AlignRight | Qt.AlignVCenter)
        w.setToolTip(tr(f.help))
        self.language_picker = picker
        if f.key not in self.getters:        # its "editor" reads the setting itself: the picker saves a choice at once
            self.getters[f.key] = lambda: self.settings.get("general.language")
            self._baseline[f.key] = self.settings.get("general.language")
        self.rows.setdefault(f.key, w)
        self._refs.append((f.key, w, idx))
        return w

    def _row(self, f: Field, idx: int) -> QWidget:
        if f.key == "general.language":
            return self._language_row(f, idx)
        w = QWidget()
        h = QHBoxLayout(w)
        h.setContentsMargins(12, 5, 12, 5)
        h.setSpacing(14)
        tv = QVBoxLayout()
        tv.setSpacing(1)
        tl = QHBoxLayout()
        tl.setSpacing(8)
        name = _RowName(shown_label(f))  # one line when there is room, wraps only when the card is narrow
        name.setStyleSheet("font-weight: 600;")
        tl.addWidget(name, 0, Qt.AlignVCenter)
        if f.restart:
            p = Pill(tr("restart"), "warning")  # i18n: a small badge on a setting that needs the app to be started again
            p.setToolTip(tr("Takes effect the next time TT HostKit starts"))
            tl.addWidget(p, 0, Qt.AlignVCenter)
        if f.per_account:
            p = Pill(tr("per account"), "accent")  # i18n: a small badge on a setting that each account can have its own value for
            p.setToolTip(tr("This is the value for every account. You can give individual accounts their own under Accounts → Overrides"))
            tl.addWidget(p, 0, Qt.AlignVCenter)
            own = self._own.get(f.key) or []
            if own:
                p2 = Pill(ntr("{n} account has its own", "{n} accounts have their own", len(own)), "warning")
                shown = ", ".join(own[:8])
                p2.setToolTip(tr("Not changed by this row: {shown}. Change theirs under Accounts → Overrides", shown=shown) if len(own) <= 8
                              else tr("Not changed by this row: {shown} and {n} more. Change theirs under Accounts → Overrides", shown=shown, n=len(own) - 8))
                tl.addWidget(p2, 0, Qt.AlignVCenter)
        tl.addStretch(1)
        tv.addLayout(tl)
        if f.help:
            hl = label(tr(f.help), "small", wrap=True)
            hl.setMinimumWidth(120)
            tv.addWidget(hl)
        h.addLayout(tv, 1)
        ed, getter = make_editor(f, self.settings.get(f.key), self._changed)
        from .accounts import _fmt_value
        default = _fmt_value(f, f.default) if f.default not in ("", None) else tr("automatic")
        tip = tr("<b>{label}</b><br>{help}<br><br>Default: {default}", label=shown_label(f), help=tr(f.help), default=default)
        ed.setToolTip(tip)
        ed.setAccessibleName(shown_label(f))
        for child in ed.findChildren(QWidget):
            child.setToolTip(tip)
            if not child.accessibleName():
                child.setAccessibleName(shown_label(f))
        w.setToolTip(tip)
        h.addWidget(ed, 0, Qt.AlignRight | Qt.AlignVCenter)
        if self._track(f.key, ed, getter):
            self.rows[f.key] = w
        self._refs.append((f.key, w, idx))
        return w

    def _track(self, key: str, ed: QWidget, getter) -> bool:
        """Remember an editor. True when it is the first one for its setting, False for a second one."""
        put = getattr(ed, "put_value", None)
        if key in self.getters:
            self._twins.append(_Twin(key, getter, put, getter()))
            return False
        self.getters[key] = getter
        self._baseline[key] = getter()
        if put is not None:
            self._putters[key] = put
        return True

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
            for t in self._twins:
                if t.key in keys and t.getter() == t.base:
                    if t.put is not None:
                        t.put(self.settings.get(t.key))
                    t.base = t.getter()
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
        pairing = getattr(self, "pairing", None)
        if pairing is not None:
            pairing.shutdown()

    def _events_matrix(self, fields: list[Field], idx: int) -> QWidget:
        w = QWidget()
        g = QGridLayout(w)
        g.setContentsMargins(14, 4, 14, 10)
        g.setHorizontalSpacing(10)   # five narrow columns have to fit beside the event at the smallest window
        g.setVerticalSpacing(4)
        # i18n: column headings of the alerts table; keep each short, a line break is allowed
        for c, t in enumerate((tr("Event"), tr("Windows\ntoast"), tr("Phone\n(ntfy)"), tr("ntfy\npriority"), "Discord", "Telegram")):
            head = label(t, "small")
            head.setAlignment(Qt.AlignLeft | Qt.AlignBottom if c == 0 else Qt.AlignHCenter | Qt.AlignBottom)
            g.addWidget(head, 0, c, Qt.AlignLeft | Qt.AlignBottom if c == 0 else Qt.AlignHCenter | Qt.AlignBottom)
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
            nm = label(tr(lab), wrap=True)
            nm.setMinimumWidth(110)
            nm.setStyleSheet("font-weight: 600;")
            cv.addWidget(nm)
            eh = label(tr(EVENT_HELP.get(kind, "")), "small", wrap=True)
            eh.setMinimumWidth(110)
            cv.addWidget(eh)
            ch.addLayout(cv, 1)
            g.addWidget(cell, r, 0)
            line, keys = [cell], []
            for c, suffix in enumerate(("toast", "ntfy", "priority", "discord", "telegram"), start=1):
                f = by[f"notify.ev.{kind}.{suffix}"]
                ed, getter = make_editor(f, self.settings.get(f.key), self._changed)
                ed.setAccessibleName(shown_label(f))
                ed.setToolTip(tr("<b>{label}</b><br>{help}", label=shown_label(f), help=tr(f.help)))
                if suffix == "priority":
                    ed.setFixedWidth(62)
                g.addWidget(ed, r, c, Qt.AlignCenter)
                self._track(f.key, ed, getter)
                line.append(ed)
                keys.append(f.key)
            self._event_rows.append((keys, line))
        g.setColumnStretch(0, 1)
        self._events_box = w
        return w

    def _account_card(self) -> QWidget:
        """Optional TikTok sign-in. The password is typed on TikTok's own page, never into this app."""
        from ..tiktok_session import get_session
        self.session = get_session(self.settings, self.engine.dp)
        c = Card(pad=18, spacing=10)
        top = QHBoxLayout()
        top.setSpacing(10)
        top.addWidget(label(tr("Sign in to TikTok"), "h2"))
        self.acc_pill = Pill("", "neutral", dot=True)
        top.addWidget(self.acc_pill, 0, Qt.AlignVCenter)
        top.addStretch(1)
        c.add(top)
        c.add(label(tr("Optional. Everything works without signing in. Signing in lets the Browse tab show what your "
                    "account can see, such as friends-only posts and your For You page."), "", wrap=True))
        c.add(label(tr("You sign in on TikTok's own page inside Browse. TT HostKit never sees or stores your password; "
                    "only TikTok's sign-in cookie is kept, in the browser data on this PC."), "small", wrap=True))
        row = QHBoxLayout()
        row.setSpacing(8)
        self.acc_in = button(tr("Sign in to TikTok"), "user", "primary", tr("Open TikTok's sign-in page in the Browse tab"))
        self.acc_in.clicked.connect(self.win.sign_in)
        self.acc_out = button(tr("Sign out"), "x", "", tr("Forget the sign-in on this PC. Nothing changes on TikTok's side."))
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
            self.acc_pill.set(tr("Signed in") if signed else tr("Not signed in"), "success" if signed else "neutral")
            self.acc_in.setVisible(not signed)
            self.acc_out.setVisible(signed)
        except RuntimeError:
            pass  # page was rebuilt

    def _sign_out(self):
        from PySide6.QtWidgets import QMessageBox
        if QMessageBox.question(self, tr("Sign out of TikTok"),
                                tr("Forget your TikTok sign-in on this PC? You can sign in again at any time.")) == QMessageBox.Yes:
            self.session.sign_out()
            self.win.toast(tr("Signed out of TikTok"))

    def _ntfy_card(self) -> QWidget:
        c = Card(pad=20)
        c.add(CardHeader(tr("Phone notifications"), "smartphone",
                         tr("Free push via ntfy.sh - install the ntfy app, then scan this code.")))
        h = QHBoxLayout()
        h.setSpacing(10)
        self.qr = QLabel()
        self.qr.setFixedSize(176, 176)
        self.qr.setAccessibleName(tr("Code to subscribe to phone notifications"))
        self.qr.setStyleSheet("background: white; border-radius: 12px; padding: 8px;")
        h.addWidget(self.qr, 0, Qt.AlignTop)
        v = QVBoxLayout()
        v.setSpacing(8)
        v.addWidget(label(tr("1.  Install ntfy from the Play Store or App Store."), "", wrap=True))
        v.addWidget(label(tr("2.  Scan the code (or open the link) and tap Subscribe."), "", wrap=True))
        v.addWidget(label(tr("3.  Switch on “ntfy push to phone” below and send a test."), "", wrap=True))
        self.ntfy_link = ElideLabel("", "mono")
        v.addSpacing(4)
        v.addWidget(self.ntfy_link)
        v.addWidget(label(tr("Anyone with this topic name can read your alerts. Regenerate it if it leaks."), "small", wrap=True))
        bh = FlowLayout(spacing=8)
        test_n = button(tr("Send test to phone"), "send", "primary", tr("Send a test alert to your phone to check the ntfy app is set up"))
        test_t = button(tr("Test Windows toast"), "bell", "", tr("Show a test pop-up on this PC"))
        copy = button("", "copy", "", tr("Copy link"))
        copy.setAccessibleName(tr("Copy link"))
        regen = button(tr("New topic"), "refresh-cw", "ghost", tr("Make a new private channel name - use it if someone else may know the old one"))
        test_n.clicked.connect(self._test_ntfy)
        test_t.clicked.connect(self._test_toast)
        copy.clicked.connect(lambda: (QGuiApplication.clipboard().setText(self.settings.ntfy_url()),
                                      self.win.toast(tr("Link copied"))))
        regen.clicked.connect(self._regen)
        look = button(tr("See it on a phone"), "smartphone", "", tr("Show how alerts look on a phone's lock screen. No phone needed"))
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
        c.add(CardHeader(tr("TT HostKit on your phone"), "smartphone",
                         tr("Who is live, replays with chat, gifters and analytics, in your phone's browser. Your own network only.")))
        self.pairing = PhonePairing(self.settings, self.engine, self.win.toast)
        c.add(self.pairing)
        return c

    def _alert_preview(self):
        from ... import paths
        from .. import phone_preview
        phone_preview.AlertPreview(self.settings, paths.ASSETS_DIR / "app_512.png", self).exec()

    def _phone_regen(self):
        from ... import companion
        self.settings.set("companion.token", companion.new_token())
        self.win.toast(tr("New key made for your own code. Phones paired with it scan the new code; people you added keep their links"))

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
        self.win.toast(tr("New ntfy topic - rescan the QR code on your phone"))

    def _test_ntfy(self):
        import threading
        def go():
            try:
                self.engine.notifier.ntfy(tr("TT HostKit test"), tr("Phone notifications are working."), "", 3, "", "new_post")
                msg, tone = tr("Test sent to ntfy"), "success"
            except Exception as e:
                msg, tone = tr("ntfy failed: {e}", e=e), "danger"
            QTimer.singleShot(0, self, lambda: self.win.toast(msg, tone))
        threading.Thread(target=go, daemon=True).start()

    def _test_toast(self):
        import threading
        notifier = self.engine.notifier
        silent = not self.settings.get("notify.toast_sound")
        sound, sound_file = str(self.settings.get("notify.sound")), str(self.settings.get("notify.sound_file"))

        def go():  # waits up to 8 s for Windows, so not on the UI thread
            try:
                notifier.toast("TT HostKit", tr("Windows notifications are working."),
                               buttons=[(tr("Open app"), "show"), ("Mute", "mute")],
                               silent=silent, sound=sound, sound_file=sound_file, wait=8)
                msg, tone = tr("Toast sent"), "success"
            except Exception as e:  # noqa: BLE001 - shown to the person
                msg, tone = tr("Toast failed: {e}", e=e), "danger"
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
        first = dict(values)                       # edited in a setting's first editor
        second = [t for t in self._twins if t.getter() != t.base]
        for t in second:
            values[t.key] = t.getter()
        changed = self.settings.set_many(values)   # the editors nobody touched are shown the new values during this call
        self._baseline.update(first)
        for t in second:
            t.base = t.getter()
        if changed:
            restart = [k for k in changed if k in ("network.proxy",) or k.startswith("storage.") and "keep" not in k]
            self.win.toast(tr("Saved - restart to apply") if restart else tr("Saved"), "success")
            if "notify.ntfy_topic" in changed or "notify.ntfy_server" in changed:
                self._render_qr()

    def _reset_section(self):
        s = self._section_at(self.stack.currentIndex())
        if s is None:
            return
        keys = reset_keys(s)
        from PySide6.QtWidgets import QMessageBox
        if QMessageBox.question(self, tr("Reset section"),
                                tr("Put every setting in “{title}” back to its default? Folders and keys are kept.", title=tr(s.title))) != QMessageBox.Yes:
            return
        self._save_timer.stop()  # an edit still waiting to be saved must not undo the reset
        if keys:
            self.settings.reset(keys)
        cur = self.stack.currentIndex()
        self.win.apply_theme()
        self.win.go("settings")
        self.win.page("settings").nav.setCurrentRow(cur)
        self.win.toast(tr("{title} reset to defaults", title=tr(s.title)))

    # -- advanced ----------------------------------------------------------------------
    def _toggle_advanced(self, sid: str, idx: int, on: bool) -> None:
        self._adv_open[sid] = bool(on)
        ui_state()["settings_advanced"] = self._adv_open
        save_ui_state()
        self._apply_advanced(idx)

    def _set_all_advanced(self, on: bool) -> None:
        self._all_adv = bool(on)
        ui_state()["settings_all_advanced"] = self._all_adv
        save_ui_state()
        with frozen(self.stack):
            for idx in list(self._advanced):
                self._apply_advanced(idx)

    def advanced_open(self, section_id: str) -> bool:
        """Whether a section's advanced settings are open when nothing is being searched for."""
        return self._all_adv or bool(self._adv_open.get(section_id, False))

    def _apply_advanced(self, idx: int) -> None:
        a = self._advanced.get(idx)
        if a is None:
            return
        if self._searching:   # a search opens what it finds and nothing else
            a.btn.setVisible(False)
            a.box.setVisible(any(not c.isHidden() for c in a.cards))
            return
        open_ = self.advanced_open(a.sid)
        a.btn.setVisible(True)
        a.btn.setChecked(open_)
        a.btn.setEnabled(not self._all_adv)
        a.btn.setToolTip(tr("“Show all advanced” is on, so these stay open") if self._all_adv
                         else tr("Show or hide the settings most people never need to change"))
        set_icon(a.btn, "chevron-down" if open_ else rtl.icon_name("chevron-right"))
        a.box.setVisible(open_)

    # -- search ------------------------------------------------------------------------
    def _filter(self, text: str):
        q = text.strip().lower()
        self._searching = bool(q)
        with frozen(self.stack):
            if q:  # searching looks in every section, so build the rest now
                for i in range(1, len(SCHEMA) + 1):
                    self._ensure_section(i)
            found = matching_keys(q)
            hits: set[int] = set()
            for key, w, idx in self._refs:
                ok = not q or (key in found and not key.startswith("notify.ev."))   # an event is found in the table
                w.setVisible(ok)
                if ok and q and idx != ESSENTIALS_ROW:
                    hits.add(idx)
            any_event = False
            for keys, line in self._event_rows:
                ok = not q or any(k in found for k in keys)
                any_event = any_event or ok
                for w in line:
                    w.setVisible(ok)
            if self._events_box is not None:
                self._events_box.setVisible(any_event)
                if any_event and q:
                    hits.add(self.row_of("notify"))
            for card, words, idx in self._specials:
                ok = not q or q in words or q in getattr(card, "_shown_words", "")
                card.setVisible(ok)
                if ok and q:
                    hits.add(idx)
            for card, rows in self._cards:
                first = True
                for w in rows:
                    vis = not w.isHidden()
                    sep = getattr(w, "_sep", None)
                    if sep is not None:
                        sep.setVisible(vis and not first)
                    first = first and not vis
                card.setVisible(any(not w.isHidden() for w in rows))
            for lab in self._summaries:
                lab.setVisible(not q)
            for idx in list(self._advanced):
                self._apply_advanced(idx)
            self.nav.blockSignals(True)
            for i in range(self.nav.count()):
                self.nav.item(i).setHidden(bool(q) and i not in hits)
            self.nav.blockSignals(False)
            self.count.setText(match_text(len(found)) if q and (found or not hits) else "")
            self.count.setVisible(bool(self.count.text()))
            if q and not hits:
                self._show_nomatch(text.strip())
                return
            row = self.nav.currentRow()
            if row < 0 or (q and row not in hits):
                row = min(hits) if q else ESSENTIALS_ROW
            self.nav.blockSignals(True)
            self.nav.setCurrentRow(row)
            self.nav.blockSignals(False)
            self._show_section(row)

    def _show_nomatch(self, typed: str) -> None:
        while self._nomatch_lay.count():
            it = self._nomatch_lay.takeAt(0)
            if it.widget() is not None:
                it.widget().deleteLater()
        clear = button(tr("Clear the search"), "x", "", tr("Show every section again"))
        clear.setAccessibleName(tr("Clear the search"))
        clear.clicked.connect(self.search.clear)
        shown = typed if len(typed) <= 40 else typed[:39] + "…"
        self._nomatch_lay.addWidget(EmptyState(
            "search", tr("No settings match “{shown}”", shown=shown),
            tr("The search looks at every setting's name, its explanation and its section. Try one plain word, "
            "such as “folder”, “quiet” or “record”."), clear))
        self.stack.setCurrentWidget(self._nomatch)
        self.reset_btn.setEnabled(False)

    def refresh(self):
        pass
