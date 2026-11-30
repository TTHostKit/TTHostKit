"""Settings page, generated from settings_schema.SCHEMA. Changes save as you go."""
from __future__ import annotations

import io
from collections import OrderedDict

from PySide6.QtCore import QSize, Qt, QTime, QTimer
from PySide6.QtGui import QGuiApplication, QPixmap
from PySide6.QtWidgets import (QComboBox, QDoubleSpinBox, QFileDialog, QGridLayout, QHBoxLayout, QLabel, QLineEdit,
                               QListWidget, QListWidgetItem, QScrollArea, QSpinBox, QStackedWidget, QTimeEdit,
                               QVBoxLayout, QWidget)

from ...settings_schema import EVENT_KINDS, SCHEMA, Field
from .. import icons, theme
from ..widgets import Card, CardHeader, Pill, SearchBox, Toggle, button, hsep, label
from .base import Page


def make_editor(f: Field, value, on_change):
    """Return (widget, getter) for a schema field."""
    if f.type == "bool":
        w = Toggle(bool(value))
        w.toggled.connect(lambda _v: on_change())
        return w, w.isChecked
    if f.type == "int":
        w = QSpinBox()
        w.setRange(int(f.min if f.min is not None else -10 ** 9), int(f.max if f.max is not None else 10 ** 9))
        w.setSingleStep(int(f.step or 1))
        w.setSuffix(f.suffix)
        w.setValue(int(value))
        w.setFixedWidth(130)
        w.setAlignment(Qt.AlignRight)
        w.valueChanged.connect(lambda _v: on_change())
        return w, w.value
    if f.type == "float":
        w = QDoubleSpinBox()
        w.setRange(f.min if f.min is not None else -1e9, f.max if f.max is not None else 1e9)
        w.setSingleStep(f.step or 0.5)
        w.setDecimals(max(1, len(f"{f.step or 0.5:.6f}".rstrip("0").split(".")[1])))
        w.setSuffix(f.suffix)
        w.setValue(float(value))
        w.setFixedWidth(130)
        w.setAlignment(Qt.AlignRight)
        w.valueChanged.connect(lambda _v: on_change())
        return w, w.value
    if f.type == "choice":
        w = QComboBox()
        for k, t in f.choices:
            w.addItem(t, k)
        idx = [c[0] for c in f.choices].index(value) if value in [c[0] for c in f.choices] else 0
        w.setCurrentIndex(idx)
        w.setMinimumWidth(200)
        w.currentIndexChanged.connect(lambda _i: on_change())
        return w, w.currentData
    if f.type == "time":
        w = QTimeEdit()
        w.setDisplayFormat("HH:mm")
        h, m = str(value).split(":")
        w.setTime(QTime(int(h), int(m)))
        w.setFixedWidth(100)
        w.timeChanged.connect(lambda _t: on_change())
        return w, lambda: w.time().toString("HH:mm")
    # text-like
    box = QWidget()
    h = QHBoxLayout(box)
    h.setContentsMargins(0, 0, 0, 0)
    h.setSpacing(6)
    e = QLineEdit(str(value or ""))
    e.setMinimumWidth(320)
    if f.type == "secret":
        e.setEchoMode(QLineEdit.Password)
    if f.type == "list":
        e.setPlaceholderText("@handle, @another")
    e.editingFinished.connect(on_change)
    h.addWidget(e, 1)
    if f.type in ("path", "file"):
        b = button("", "folder-open", "", "Browse")

        def browse():
            if f.type == "path":
                p = QFileDialog.getExistingDirectory(box, f.label, e.text())
            else:
                p, _ = QFileDialog.getOpenFileName(box, f.label, e.text())
            if p:
                e.setText(p.replace("/", "\\"))
                on_change()
        b.clicked.connect(browse)
        h.addWidget(b)
    return box, lambda: e.text().strip()


class SettingsPage(Page):
    def __init__(self, win):
        self.search = SearchBox("Search settings")
        reset = button("Reset section", "rotate-ccw", "ghost")
        super().__init__(win, "Settings", "Changes save automatically", [self.search, reset], scroll=False)
        reset.clicked.connect(self._reset_section)
        self.getters: dict[str, callable] = {}
        self.rows: dict[str, QWidget] = {}
        self.section_of: dict[str, int] = {}
        self._pending = False
        self._save_timer = QTimer(self)
        self._save_timer.setSingleShot(True)
        self._save_timer.timeout.connect(self._save)

        h = QHBoxLayout()
        h.setSpacing(18)
        self.nav = QListWidget()
        self.nav.setFixedWidth(210)
        self.nav.setIconSize(QSize(18, 18))
        t = theme.current()
        for s in SCHEMA:
            it = QListWidgetItem(icons.icon(s.icon, t.text2, 18), "  " + s.title)
            it.setSizeHint(QSize(190, 40))
            self.nav.addItem(it)
        h.addWidget(self.nav)
        self.stack = QStackedWidget()
        for i, s in enumerate(SCHEMA):
            self.stack.addWidget(self._section(i, s))
        h.addWidget(self.stack, 1)
        self.nav.currentRowChanged.connect(self.stack.setCurrentIndex)
        self.nav.setCurrentRow(0)
        self.body.addLayout(h, 1)
        self.search.textChanged.connect(self._filter)

    # -- building --------------------------------------------------------------
    def _section(self, idx: int, s) -> QWidget:
        sa = QScrollArea()
        sa.setWidgetResizable(True)
        inner = QWidget()
        v = QVBoxLayout(inner)
        v.setContentsMargins(0, 0, 8, 0)
        v.setSpacing(16)
        if s.id == "notify":
            v.addWidget(self._ntfy_card())
        groups: "OrderedDict[str, list[Field]]" = OrderedDict()
        for f in s.fields:
            groups.setdefault(f.group or s.title, []).append(f)
        for gname, fields in groups.items():
            card = Card(pad=6, spacing=0)
            hdr = QWidget()
            hl = QHBoxLayout(hdr)
            hl.setContentsMargins(14, 12, 14, 6)
            hl.addWidget(label(gname, "h2"))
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
        h.setContentsMargins(14, 10, 14, 10)
        h.setSpacing(16)
        tv = QVBoxLayout()
        tv.setSpacing(2)
        tl = QHBoxLayout()
        tl.setSpacing(8)
        tl.addWidget(label(f.label, "h3"))
        if f.restart:
            tl.addWidget(Pill("restart", "warning"))
        if f.per_account:
            p = Pill("per-account", "accent")
            p.setToolTip("Can be overridden per account (Accounts → Overrides)")
            tl.addWidget(p)
        tl.addStretch(1)
        tv.addLayout(tl)
        if f.help:
            tv.addWidget(label(f.help, "small", wrap=True))
        h.addLayout(tv, 1)
        ed, getter = make_editor(f, self.settings.get(f.key), self._changed)
        h.addWidget(ed, 0, Qt.AlignRight | Qt.AlignVCenter)
        self.getters[f.key] = getter
        self.rows[f.key] = w
        self.section_of[f.key] = idx
        w.setProperty("search_text", f"{f.label} {f.help} {f.key}".lower())
        return w

    def _events_matrix(self, fields: list[Field], idx: int) -> QWidget:
        w = QWidget()
        g = QGridLayout(w)
        g.setContentsMargins(14, 4, 14, 12)
        g.setHorizontalSpacing(24)
        g.setVerticalSpacing(8)
        for c, t in enumerate(("Event", "Windows toast", "Phone (ntfy)", "ntfy priority")):
            g.addWidget(label(t, "small"), 0, c, Qt.AlignLeft if c == 0 else Qt.AlignCenter)
        by = {f.key: f for f in fields}
        for r, (kind, lab) in enumerate(EVENT_KINDS, start=1):
            g.addWidget(label(lab), r, 0)
            for c, suffix in enumerate(("toast", "ntfy", "priority"), start=1):
                f = by[f"notify.ev.{kind}.{suffix}"]
                ed, getter = make_editor(f, self.settings.get(f.key), self._changed)
                if suffix == "priority":
                    ed.setFixedWidth(70)
                g.addWidget(ed, r, c, Qt.AlignCenter)
                self.getters[f.key] = getter
                self.section_of[f.key] = idx
        g.setColumnStretch(0, 1)
        w.setProperty("search_text", " ".join(l for _k, l in EVENT_KINDS).lower() + " toast ntfy event")
        self.rows["__events__"] = w
        self.section_of["__events__"] = idx
        return w

    def _ntfy_card(self) -> QWidget:
        t = theme.current()
        c = Card(pad=20)
        c.add(CardHeader("Phone notifications", "smartphone",
                         "Free push via ntfy.sh - install the ntfy app, then scan this code."))
        h = QHBoxLayout()
        h.setSpacing(22)
        self.qr = QLabel()
        self.qr.setFixedSize(176, 176)
        self.qr.setStyleSheet("background: white; border-radius: 12px; padding: 8px;")
        h.addWidget(self.qr)
        v = QVBoxLayout()
        v.setSpacing(8)
        v.addWidget(label("1.  Install ntfy from the Play Store or App Store.", "", wrap=True))
        v.addWidget(label("2.  Scan the code (or open the link) and tap Subscribe.", "", wrap=True))
        v.addWidget(label("3.  Switch on “ntfy push to phone” below and send a test.", "", wrap=True))
        self.ntfy_link = label("", "mono", sel=True)
        v.addSpacing(4)
        v.addWidget(self.ntfy_link)
        v.addWidget(label("Anyone with this topic name can read your alerts. Regenerate it if it leaks.", "small", wrap=True))
        bh = QHBoxLayout()
        bh.setSpacing(8)
        test_n = button("Send test to phone", "send", "primary")
        test_t = button("Test Windows toast", "bell")
        copy = button("", "copy", "", "Copy link")
        regen = button("New topic", "refresh-cw", "ghost")
        test_n.clicked.connect(self._test_ntfy)
        test_t.clicked.connect(self._test_toast)
        copy.clicked.connect(lambda: (QGuiApplication.clipboard().setText(self.settings.ntfy_url()),
                                      self.win.toast("Link copied")))
        regen.clicked.connect(self._regen)
        for b in (test_n, test_t, copy, regen):
            bh.addWidget(b)
        bh.addStretch(1)
        v.addLayout(bh)
        v.addStretch(1)
        h.addLayout(v, 1)
        c.add(h)
        self._render_qr()
        return c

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
        self.settings.set("notify.ntfy_topic", "tiktokwatch-" + secrets.token_hex(8))
        self.win.apply_theme()  # rebuild pages so the field + QR refresh
        self.win.go("settings")
        self.win.toast("New ntfy topic - rescan the QR code on your phone")

    def _test_ntfy(self):
        import threading
        def go():
            try:
                self.engine.notifier.ntfy("TikTok Watch test", "Phone notifications are working.", "", 3, "", "new_post")
                msg, tone = "Test sent to ntfy", "success"
            except Exception as e:
                msg, tone = f"ntfy failed: {e}", "danger"
            QTimer.singleShot(0, self, lambda: self.win.toast(msg, tone))
        threading.Thread(target=go, daemon=True).start()

    def _test_toast(self):
        try:
            self.engine.notifier.toast("TikTok Watch", "Windows notifications are working.",
                                       buttons=[("Open app", "show"), ("Mute", "mute")])
            self.win.toast("Toast sent", "success")
        except Exception as e:
            self.win.toast(f"Toast failed: {e}", "danger")

    def _changed(self):
        self._save_timer.start(350)

    def _save(self):
        values = {k: g() for k, g in self.getters.items()}
        changed = self.settings.set_many(values)
        if changed:
            restart = [k for k in changed if k in ("network.proxy",) or k.startswith("storage.") and "keep" not in k]
            self.win.toast("Saved" + (" - restart to apply" if restart else ""), "success")
            if "notify.ntfy_topic" in changed or "notify.ntfy_server" in changed:
                self._render_qr()

    def _reset_section(self):
        s = SCHEMA[self.stack.currentIndex()]
        keys = [f.key for f in s.fields if f.key != "notify.ntfy_topic"]
        self.settings.reset(keys)
        cur = self.stack.currentIndex()
        self.win.apply_theme()
        self.win.go("settings")
        self.win.page("settings").nav.setCurrentRow(cur)
        self.win.toast(f"{s.title} reset to defaults")

    def _filter(self, text: str):
        q = text.strip().lower()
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
