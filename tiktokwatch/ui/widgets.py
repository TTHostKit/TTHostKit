"""Shared UI components: cards, headers, avatars, pills, toggle, chart, empty states."""
from __future__ import annotations

import math
from functools import lru_cache
import time
from pathlib import Path

from PySide6.QtCore import (QEasingCurve, QPoint, QPointF, QPropertyAnimation, QRect, QRectF, QSize, Qt, QTimer,
                            Property, Signal)
from PySide6.QtGui import (QBrush, QColor, QFont, QFontMetrics, QLinearGradient, QPainter, QPainterPath, QPen,
                           QPixmap)
from PySide6.QtWidgets import (QAbstractButton, QCheckBox, QFrame, QGraphicsDropShadowEffect, QHBoxLayout, QLabel,
                               QLineEdit, QListWidget, QPushButton, QSizePolicy, QTableWidget, QVBoxLayout, QWidget, QButtonGroup)

from . import icons, theme
from ..logic import human_count


def T() -> theme.Theme:
    return theme.current()


def label(text: str = "", role: str = "", wrap: bool = False, sel: bool = False) -> QLabel:
    l = QLabel(text)
    if role:
        l.setProperty("role", role)
    l.setWordWrap(wrap)
    if sel:
        l.setTextInteractionFlags(Qt.TextSelectableByMouse)
    return l


def button(text: str = "", icon: str = "", kind: str = "", tip: str = "", checkable: bool = False,
           icon_color: str | None = None) -> QPushButton:
    b = QPushButton(text)
    if kind:
        b.setProperty("kind", kind)
    if icon:
        col = icon_color or (T().on_accent if kind in ("primary", "live") else T().text2)
        b.setIcon(icons.icon(icon, col, 16))
        b.setIconSize(QSize(16, 16))
        b._icon_name = icon  # type: ignore[attr-defined]
    if not text:
        b.setProperty("icononly", "true")
    if tip:
        b.setToolTip(tip)
    b.setCheckable(checkable)
    b.setCursor(Qt.PointingHandCursor)
    return b


def set_icon(b: QAbstractButton, name: str, color: str | None = None, size: int = 16) -> None:
    b.setIcon(icons.icon(name, color or T().text2, size))
    b.setIconSize(QSize(size, size))


def hsep() -> QFrame:
    f = QFrame()
    f.setProperty("sep", "true")
    return f


def repolish(w: QWidget) -> None:
    w.style().unpolish(w)
    w.style().polish(w)


class Card(QFrame):
    def __init__(self, parent=None, pad: int = 18, spacing: int = 12, flat: bool = False, shadow: bool = False):
        super().__init__(parent)
        self.setProperty("card", "flat" if flat else "true")
        self.lay = QVBoxLayout(self)
        self.lay.setContentsMargins(pad, pad, pad, pad)
        self.lay.setSpacing(spacing)
        if shadow:
            eff = QGraphicsDropShadowEffect(self)
            eff.setBlurRadius(28)
            eff.setOffset(0, 6)
            c = QColor(T().shadow)
            c.setAlpha(60 if T().dark else 22)
            eff.setColor(c)
            self.setGraphicsEffect(eff)

    def add(self, w, stretch: int = 0):
        if isinstance(w, QWidget):
            self.lay.addWidget(w, stretch)
        else:
            self.lay.addLayout(w, stretch)
        return w


class CardHeader(QWidget):
    def __init__(self, title: str, icon: str = "", subtitle: str = "", actions: list[QWidget] | None = None):
        super().__init__()
        h = QHBoxLayout(self)
        h.setContentsMargins(0, 0, 0, 0)
        h.setSpacing(10)
        if icon:
            ic = QLabel()
            ic.setPixmap(icons.pixmap(icon, T().accent, 18))
            h.addWidget(ic)
        v = QVBoxLayout()
        v.setSpacing(1)
        self.title = label(title, "h2")
        v.addWidget(self.title)
        if subtitle:
            self.sub = label(subtitle, "small")
            v.addWidget(self.sub)
        h.addLayout(v)
        h.addStretch(1)
        for a in actions or []:
            h.addWidget(a)


class PageHeader(QWidget):
    def __init__(self, title: str, subtitle: str = "", actions: list[QWidget] | None = None):
        super().__init__()
        h = QHBoxLayout(self)
        h.setContentsMargins(0, 0, 0, 6)
        h.setSpacing(8)
        v = QVBoxLayout()
        v.setSpacing(2)
        self.title = label(title, "title")
        self.subtitle = label(subtitle, "subtitle")
        v.addWidget(self.title)
        v.addWidget(self.subtitle)
        h.addLayout(v)
        h.addStretch(1)
        self.actions = QHBoxLayout()
        self.actions.setSpacing(8)
        for a in actions or []:
            self.actions.addWidget(a)
        h.addLayout(self.actions)


class Pill(QWidget):
    """Small rounded status label, painted directly.

    It never calls show() while it has no parent: on Windows a parentless widget that is
    shown becomes its own tiny window for a moment, which looked like flashes."""

    HEIGHT = 20

    def __init__(self, text: str = "", tone: str = "neutral", dot: bool = False):
        super().__init__()
        self.dot = dot
        self._text = ""
        self._fg = QColor("#888")
        self._bg = QColor("#333")
        self._font = QFont(self.font())
        self._font.setPixelSize(11)
        self._font.setWeight(QFont.DemiBold)
        self.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        self.set(text, tone)

    def text(self) -> str:
        return self._text

    def set(self, text: str, tone: str = "neutral") -> None:
        t = T()
        fg, bg = {
            "live": (t.live, t.live_soft), "success": (t.success, t.success_soft),
            "warning": (t.warning, t.warning_soft), "accent": (t.accent if not t.dark else "#B9B0FF", t.accent_soft),
            "neutral": (t.text2, t.hover), "danger": (t.danger, t.live_soft),
        }.get(tone, (t.text2, t.hover))
        self._text = ("● " if self.dot and text else "") + text
        self._fg, self._bg = QColor(fg), QColor(bg)
        w = QFontMetrics(self._font).horizontalAdvance(self._text) + 18 if text else 0
        self.setFixedSize(w, self.HEIGHT)
        self._apply_visibility()
        self.update()

    def _apply_visibility(self) -> None:
        want = bool(self._text)
        if self.parent() is None:
            if not want:
                self.hide()  # hiding is safe; showing a parentless widget is not
            return
        self.setVisible(want)

    def event(self, e):
        if e.type() == e.Type.ParentChange:
            self._apply_visibility()
        return super().event(e)

    def paintEvent(self, _e):
        if not self._text:
            return
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setPen(Qt.NoPen)
        p.setBrush(self._bg)
        r = QRectF(self.rect())
        p.drawRoundedRect(r, r.height() / 2, r.height() / 2)
        p.setPen(self._fg)
        p.setFont(self._font)
        p.drawText(self.rect(), Qt.AlignCenter, self._text)


def initials_color(seed: str) -> tuple[QColor, QColor]:
    palette = [("#7C6CFF", "#2DD4F0"), ("#FF6B8B", "#FFB36B"), ("#2BD48A", "#2DD4F0"), ("#F5B544", "#FF6B8B"),
               ("#5AA9FF", "#7C6CFF"), ("#C77DFF", "#FF6BD6")]
    a, b = palette[sum(map(ord, seed or "x")) % len(palette)]
    return QColor(a), QColor(b)


def round_pixmap(path: str | None, size: int, seed: str = "", text: str = "") -> QPixmap:
    """Circular avatar. Cached: lists rebuild often and re-scaling every picture each time is wasteful."""
    try:
        stamp = Path(path).stat().st_mtime_ns if path else 0
    except OSError:
        stamp = 0
    return _round_pixmap(path if stamp else None, size, seed, text, stamp, T().name)


@lru_cache(maxsize=600)
def _round_pixmap(path: str | None, size: int, seed: str, text: str, _stamp: int, _theme: str) -> QPixmap:
    dpr = 2
    pm = QPixmap(size * dpr, size * dpr)
    pm.fill(Qt.transparent)
    p = QPainter(pm)
    p.setRenderHint(QPainter.Antialiasing)
    p.setRenderHint(QPainter.SmoothPixmapTransform)
    clip = QPainterPath()
    clip.addEllipse(QRectF(0, 0, size * dpr, size * dpr))
    p.setClipPath(clip)
    src = QPixmap(path) if path and Path(path).exists() else QPixmap()
    if not src.isNull():
        s = src.scaled(size * dpr, size * dpr, Qt.KeepAspectRatioByExpanding, Qt.SmoothTransformation)
        p.drawPixmap((size * dpr - s.width()) // 2, (size * dpr - s.height()) // 2, s)
    else:
        a, b = initials_color(seed)
        g = QLinearGradient(0, 0, size * dpr, size * dpr)
        g.setColorAt(0, a)
        g.setColorAt(1, b)
        p.fillRect(QRect(0, 0, size * dpr, size * dpr), g)
        p.setPen(QColor("white"))
        f = QFont()
        f.setPixelSize(int(size * dpr * 0.42))
        f.setBold(True)
        p.setFont(f)
        txt = (text or seed or "?").lstrip("@")[:1].upper()
        p.drawText(QRect(0, 0, size * dpr, size * dpr), Qt.AlignCenter, txt)
    p.end()
    pm.setDevicePixelRatio(dpr)
    return pm


class Avatar(QWidget):
    def __init__(self, size: int = 40, parent=None):
        super().__init__(parent)
        self._size = size
        self._pm = QPixmap()
        self._live = False
        self._pulse = 0.0
        self._pad = max(7, round(size * 0.2))  # room for the ring, the pulse and the LIVE tag
        self.setFixedSize(size + 2 * self._pad, size + 2 * self._pad)
        self._anim = QTimer(self)
        self._anim.timeout.connect(self._tick)

    def set(self, path: str | None, seed: str = "", live: bool = False, text: str = "") -> None:
        self._pm = round_pixmap(path, self._size, seed, text)
        self._live = live
        if live and not self._anim.isActive() and self.isVisible():
            self._anim.start(50)
        elif not live:
            self._anim.stop()
        self.update()

    def showEvent(self, e):
        super().showEvent(e)
        if self._live and not self._anim.isActive():
            self._anim.start(50)

    def hideEvent(self, e):
        self._anim.stop()
        super().hideEvent(e)

    def _tick(self):
        if not self.isVisible() or not self.window().isVisible():
            self._anim.stop()
            return
        self._pulse = (self._pulse + 0.04) % 1.0
        self.update()

    def paintEvent(self, _e):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        o = self._pad
        s = self._size
        center = QPointF(o + s / 2, o + s / 2)
        if self._live:
            t = T()
            c = QColor(t.live)
            # expanding halo, fading out (drawn first, behind the photo)
            ease = 1 - (1 - self._pulse) ** 2
            halo = QColor(t.live)
            halo.setAlphaF(0.55 * (1 - self._pulse))
            p.setPen(QPen(halo, 2.4))
            p.setBrush(Qt.NoBrush)
            rad = s / 2 + 3 + 5.5 * ease
            p.drawEllipse(center, rad, rad)
        p.drawPixmap(o, o, self._pm)
        if self._live:
            # solid ring with a gap between it and the photo
            p.setPen(QPen(c, 2.4))
            p.setBrush(Qt.NoBrush)
            p.drawEllipse(center, s / 2 + 2.5, s / 2 + 2.5)
            # LIVE tag, fully inside the widget
            tw, th = max(28.0, s * 0.62), max(13.0, min(17.0, s * 0.27))
            r = QRectF(center.x() - tw / 2, o + s - th / 2 + 1, tw, th)
            p.setPen(QPen(QColor(T().surface), 1.6))
            p.setBrush(c)
            p.drawRoundedRect(r, th / 2.6, th / 2.6)
            p.setPen(QColor("white"))
            f = QFont()
            f.setPixelSize(int(th * 0.62))
            f.setBold(True)
            f.setLetterSpacing(QFont.AbsoluteSpacing, 0.6)
            p.setFont(f)
            p.drawText(r, Qt.AlignCenter, "LIVE")


class StatCard(Card):
    def __init__(self, icon: str, title: str, tone: str = "accent"):
        super().__init__(pad=16, spacing=6)
        t = T()
        col = {"accent": t.accent, "live": t.live, "success": t.success, "warning": t.warning, "info": t.info}[tone]
        top = QHBoxLayout()
        chip = QLabel()
        chip.setFixedSize(32, 32)
        chip.setAlignment(Qt.AlignCenter)
        soft = QColor(col)
        soft.setAlpha(40)
        chip.setStyleSheet(f"background: rgba({soft.red()},{soft.green()},{soft.blue()},{soft.alpha()}); border-radius: 9px;")
        chip.setPixmap(icons.pixmap(icon, col, 17))
        top.addWidget(chip)
        top.addStretch(1)
        self.trend = label("", "small")
        top.addWidget(self.trend)
        self.add(top)
        self.value = label("–", "stat")
        self.add(self.value)
        self.caption = label(title, "statlabel")
        self.add(self.caption)
        self.setMinimumHeight(118)

    def set(self, value, trend: str = "") -> None:
        self.value.setText(str(value))
        self.trend.setText(trend)


class EmptyState(QWidget):
    def __init__(self, icon: str, title: str, text: str = "", action: QPushButton | None = None, compact: bool = False):
        super().__init__()
        v = QVBoxLayout(self)
        v.setAlignment(Qt.AlignCenter)
        v.setSpacing(8)
        v.setContentsMargins(20, 18 if compact else 40, 20, 18 if compact else 40)
        t = T()
        ic = QLabel()
        sz = 40 if compact else 56
        ic.setFixedSize(sz, sz)
        ic.setAlignment(Qt.AlignCenter)
        ic.setStyleSheet(f"background: {t.accent_soft}; border-radius: {sz // 2}px;")
        ic.setPixmap(icons.pixmap(icon, t.accent if not t.dark else "#B9B0FF", 20 if compact else 26))
        v.addWidget(ic, 0, Qt.AlignHCenter)
        tl = label(title, "h3" if compact else "h2")
        tl.setAlignment(Qt.AlignCenter)
        v.addWidget(tl)
        if text:
            tx = label(text, "muted", wrap=True)
            tx.setAlignment(Qt.AlignCenter)
            tx.setMaximumWidth(380)
            v.addWidget(tx, 0, Qt.AlignHCenter)
        if action:
            v.addSpacing(6)
            v.addWidget(action, 0, Qt.AlignHCenter)


class Toggle(QCheckBox):
    """iOS/Fluent style switch."""

    def __init__(self, checked: bool = False, parent=None):
        super().__init__(parent)
        self.setChecked(checked)
        self.setCursor(Qt.PointingHandCursor)
        self._pos = 1.0 if checked else 0.0
        self._a = QPropertyAnimation(self, b"pos", self)
        self._a.setDuration(140)
        self._a.setEasingCurve(QEasingCurve.OutCubic)
        self.toggled.connect(self._animate)
        self.setFixedSize(40, 22)

    def _animate(self, on: bool):
        self._a.stop()
        self._a.setEndValue(1.0 if on else 0.0)
        self._a.start()

    def _get(self):
        return self._pos

    def _set(self, v):
        self._pos = v
        self.update()

    pos = Property(float, _get, _set)

    def setChecked(self, on: bool) -> None:  # keep the knob in sync when signals are blocked
        super().setChecked(on)
        if not hasattr(self, "_a"):
            return
        if self.signalsBlocked() or not self.isVisible():
            self._a.stop()
            self._pos = 1.0 if on else 0.0
            self.update()

    def hitButton(self, pos: QPoint) -> bool:
        return self.rect().contains(pos)

    def paintEvent(self, _e):
        t = T()
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        if self._a.state() != QPropertyAnimation.Running:
            self._pos = 1.0 if self.isChecked() else 0.0
        r = QRectF(0.5, 0.5, self.width() - 1, self.height() - 1)
        off = QColor(t.border_strong)
        on = QColor(t.accent)
        c = QColor(int(off.red() + (on.red() - off.red()) * self._pos), int(off.green() + (on.green() - off.green()) * self._pos),
                   int(off.blue() + (on.blue() - off.blue()) * self._pos))
        if not self.isEnabled():
            c.setAlpha(110)
        p.setPen(Qt.NoPen)
        p.setBrush(c)
        p.drawRoundedRect(r, r.height() / 2, r.height() / 2)
        d = r.height() - 6
        x = 3 + (r.width() - d - 6) * self._pos
        p.setBrush(QColor("white"))
        p.drawEllipse(QRectF(x + 0.5, 3.5, d, d))


class AutoList(QListWidget):
    """A list that is exactly as tall as its rows and only scrolls when space runs out,
    so cards never show an empty box below short lists."""

    def __init__(self, parent=None, max_height: int | None = None):
        super().__init__(parent)
        self._max_h = max_height
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Maximum)
        self.setVerticalScrollMode(QListWidget.ScrollPerPixel)
        m = self.model()
        for sig in (m.rowsInserted, m.rowsRemoved, m.modelReset, m.layoutChanged):
            sig.connect(self.updateGeometry)

    def content_height(self) -> int:
        n = self.count()
        if n == 0:
            return 0
        rows = sum(max(self.sizeHintForRow(i), self.item(i).sizeHint().height())
                   for i in range(n) if not self.item(i).isHidden())
        return rows + self.spacing() * 2 * n + 2 * self.frameWidth() + 2

    def sizeHint(self) -> QSize:
        h = self.content_height()
        if self._max_h:
            h = min(h, self._max_h)
        return QSize(super().sizeHint().width(), h)

    def minimumSizeHint(self) -> QSize:
        return QSize(0, min(self.content_height(), 120))


class AutoTable(QTableWidget):
    """A table as tall as its rows (plus header); scrolls only when space runs out."""

    def __init__(self, rows: int = 0, cols: int = 0, parent=None):
        super().__init__(rows, cols, parent)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Maximum)
        m = self.model()
        for sig in (m.rowsInserted, m.rowsRemoved, m.modelReset):
            sig.connect(self.updateGeometry)

    def sizeHint(self) -> QSize:
        n = self.rowCount()
        hdr = 0 if self.horizontalHeader().isHidden() else self.horizontalHeader().height()
        rows = sum(self.rowHeight(i) for i in range(n))
        return QSize(super().sizeHint().width(), hdr + rows + 2 * self.frameWidth() + 4)

    def minimumSizeHint(self) -> QSize:
        return QSize(0, min(self.sizeHint().height(), 160))


def fit_column(layout) -> None:
    """Push a column's cards to the top so they size to their content."""
    layout.addStretch(1)


SEG_ICONS = {  # segment key -> icon, so every tab bar carries icons
    "overview": "dashboard", "posts": "film", "recordings": "video", "chat": "message", "followers": "users",
    "following": "user-plus", "all": "list", "live": "radio", "profile": "user", "people": "users",
    "system": "settings", "broadcasts": "radio", "supporters": "heart", "times": "clock", "current": "check",
    "gone": "x", "DEBUG": "list", "INFO": "info", "WARNING": "alert", "ERROR": "x",
    "gifts": "gift", "guests": "user-plus",
}


class Segmented(QFrame):
    changed = Signal(str)

    def __init__(self, options: list[tuple[str, str]], current: str = ""):
        super().__init__()
        self.setObjectName("Segmented")
        h = QHBoxLayout(self)
        h.setContentsMargins(3, 3, 3, 3)
        h.setSpacing(2)
        self.group = QButtonGroup(self)
        self.group.setExclusive(True)
        self.buttons: dict[str, QPushButton] = {}
        for key, text in options:
            b = button(text.replace("&", "&&"), kind="seg", checkable=True)
            ic = SEG_ICONS.get(key)
            if ic:
                t = T()
                b.setIcon(icons.icon(ic, t.muted, 15, active_color=t.accent if not t.dark else "#B9B0FF"))
                b.setIconSize(QSize(15, 15))
                b.setText(" " + b.text())
            b.clicked.connect(lambda _=False, k=key: self.changed.emit(k))
            self.group.addButton(b)
            self.buttons[key] = b
            h.addWidget(b)
        self.set(current or options[0][0])

    def set(self, key: str) -> None:
        if key in self.buttons:
            self.buttons[key].setChecked(True)

    def value(self) -> str:
        for k, b in self.buttons.items():
            if b.isChecked():
                return k
        return ""


class SearchBox(QLineEdit):
    def __init__(self, placeholder: str = "Search"):
        super().__init__()
        self.setPlaceholderText(placeholder)
        self.setProperty("search", "true")
        self.setClearButtonEnabled(True)
        self.setMinimumWidth(220)

    def paintEvent(self, e):
        super().paintEvent(e)
        p = QPainter(self)
        pm = icons.pixmap("search", T().muted, 15)
        p.drawPixmap(10, (self.height() - 15) // 2, pm)


class AreaChart(QWidget):
    """Smooth area chart for follower history with hover readout."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.points: list[tuple[float, float]] = []
        self.setMouseTracking(True)
        self.setMinimumHeight(200)
        self.hover: int | None = None
        self.label = "Followers"
        self.empty_text = "History builds up as checks run"
        self.floor: float | None = None  # lowest value the axis may show (0 for counts)

    def set_points(self, pts: list[tuple[float, float]], label: str = "Followers") -> None:
        self.points = [(float(t), float(v)) for t, v in pts if v is not None]
        self.label = label
        self.hover = None
        self.update()

    def _geom(self):
        l, r, top, b = 54, 14, 14, 28
        return QRectF(l, top, max(10, self.width() - l - r), max(10, self.height() - top - b))

    def _map(self, area: QRectF, tmin, tmax, vmin, vmax, t, v) -> QPointF:
        x = area.left() + (0.5 if tmax == tmin else (t - tmin) / (tmax - tmin)) * area.width()
        y = area.bottom() - (0.5 if vmax == vmin else (v - vmin) / (vmax - vmin)) * area.height()
        return QPointF(x, y)

    def mouseMoveEvent(self, e):
        if not self.points:
            return
        area = self._geom()
        tmin, tmax = self.points[0][0], self.points[-1][0]
        x = e.position().x()
        best, bd = None, 1e9
        for i, (t, _v) in enumerate(self.points):
            px = area.left() + (0.5 if tmax == tmin else (t - tmin) / (tmax - tmin)) * area.width()
            if abs(px - x) < bd:
                best, bd = i, abs(px - x)
        if best != self.hover:
            self.hover = best
            self.update()

    def leaveEvent(self, _e):
        self.hover = None
        self.update()

    def paintEvent(self, _e):
        t = T()
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        area = self._geom()
        f = QFont(self.font())
        f.setPixelSize(11)
        p.setFont(f)
        if len(self.points) < 1:
            p.setPen(QColor(t.muted))
            p.drawText(self.rect(), Qt.AlignCenter, self.empty_text)
            return
        vals = [v for _, v in self.points]
        vmin, vmax = min(vals), max(vals)
        pad = max(2.0, (vmax - vmin) * 0.15)
        floor = 0.0 if vmin >= 0 else vmin - pad  # counts never go below zero
        vmin, vmax = max(floor, vmin - pad), vmax + pad
        if self.floor is not None:
            vmin = max(self.floor, vmin)
        tmin, tmax = self.points[0][0], self.points[-1][0]
        # grid + y labels
        grid = QColor(t.border)
        for i in range(5):
            y = area.top() + area.height() * i / 4
            p.setPen(QPen(grid, 1, Qt.DashLine if i not in (4,) else Qt.SolidLine))
            p.drawLine(QPointF(area.left(), y), QPointF(area.right(), y))
            val = vmax - (vmax - vmin) * i / 4
            p.setPen(QColor(t.muted))
            txt = f"{int(round(val)):,}" if (vmax - vmin) < 2000 else human_count(int(round(val)))
            p.drawText(QRectF(0, y - 8, area.left() - 8, 16), Qt.AlignRight | Qt.AlignVCenter, txt)
        # x labels
        n = 4 if tmax > tmin else 1
        for i in range(n + 1):
            tt = tmin + (tmax - tmin) * i / max(1, n)
            x = area.left() + area.width() * i / max(1, n)
            fmt = "%d %b" if tmax - tmin > 2 * 86400 else "%H:%M"
            s = time.strftime(fmt, time.localtime(tt))
            p.setPen(QColor(t.muted))
            p.drawText(QRectF(x - 40, area.bottom() + 6, 80, 16), Qt.AlignCenter, s)
        pts = [self._map(area, tmin, tmax, vmin, vmax, a, b) for a, b in self.points]
        if len(pts) == 1:  # one reading: draw it as a flat line across the range
            pts = [QPointF(area.left(), pts[0].y()), QPointF(area.right(), pts[0].y())]
            self.points = [self.points[0], self.points[0]]
        path = QPainterPath(pts[0])
        for i in range(1, len(pts)):
            a, b = pts[i - 1], pts[i]
            cx = (a.x() + b.x()) / 2
            path.cubicTo(QPointF(cx, a.y()), QPointF(cx, b.y()), b)
        fill = QPainterPath(path)
        fill.lineTo(QPointF(pts[-1].x(), area.bottom()))
        fill.lineTo(QPointF(pts[0].x(), area.bottom()))
        fill.closeSubpath()
        g = QLinearGradient(0, area.top(), 0, area.bottom())
        c1 = QColor(t.chart_fill)
        c1.setAlpha(90 if t.dark else 60)
        c2 = QColor(t.chart_fill)
        c2.setAlpha(0)
        g.setColorAt(0, c1)
        g.setColorAt(1, c2)
        p.fillPath(fill, g)
        lg = QLinearGradient(area.left(), 0, area.right(), 0)
        lg.setColorAt(0, QColor(t.accent))
        lg.setColorAt(1, QColor(t.accent2))
        p.setPen(QPen(QBrush(lg), 2.4, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
        p.drawPath(path)
        # last point
        last = pts[-1]
        p.setPen(QPen(QColor(t.surface), 2))
        p.setBrush(QColor(t.accent2))
        p.drawEllipse(last, 4.5, 4.5)
        if self.hover is not None:
            hp = pts[self.hover]
            ht, hv = self.points[self.hover]
            p.setPen(QPen(QColor(t.muted), 1, Qt.DashLine))
            p.drawLine(QPointF(hp.x(), area.top()), QPointF(hp.x(), area.bottom()))
            p.setPen(QPen(QColor(t.surface), 2))
            p.setBrush(QColor(t.accent))
            p.drawEllipse(hp, 5, 5)
            txt = f"{int(hv):,} {self.label.lower()}"
            sub = time.strftime("%d %b %Y, %H:%M", time.localtime(ht))
            fm = QFontMetrics(f)
            w = max(fm.horizontalAdvance(txt), fm.horizontalAdvance(sub)) + 20
            bx = min(max(area.left(), hp.x() - w / 2), area.right() - w)
            box = QRectF(bx, max(0, hp.y() - 54), w, 42)
            p.setPen(QPen(QColor(t.border_strong), 1))
            p.setBrush(QColor(t.surface2))
            p.drawRoundedRect(box, 8, 8)
            p.setPen(QColor(t.text))
            bf = QFont(f)
            bf.setBold(True)
            p.setFont(bf)
            p.drawText(box.adjusted(10, 5, -10, -20), Qt.AlignLeft | Qt.AlignVCenter, txt)
            p.setFont(f)
            p.setPen(QColor(t.muted))
            p.drawText(box.adjusted(10, 20, -10, -4), Qt.AlignLeft | Qt.AlignVCenter, sub)


class Sparkline(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.vals: list[float] = []
        self.setFixedSize(84, 26)

    def set(self, vals: list[float]):
        self.vals = [v for v in vals if v is not None][-40:]
        self.update()

    def paintEvent(self, _e):
        if len(self.vals) < 2:
            return
        t = T()
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        lo, hi = min(self.vals), max(self.vals)
        w, h = self.width() - 4, self.height() - 4
        pts = [QPointF(2 + w * i / (len(self.vals) - 1), 2 + h - (0.5 if hi == lo else (v - lo) / (hi - lo)) * h)
               for i, v in enumerate(self.vals)]
        path = QPainterPath(pts[0])
        for q in pts[1:]:
            path.lineTo(q)
        up = self.vals[-1] >= self.vals[0]
        p.setPen(QPen(QColor(t.success if up else t.danger), 1.6))
        p.drawPath(path)


class Toast(QLabel):
    """Small in-window confirmation that fades away."""

    def __init__(self, parent: QWidget):
        super().__init__(parent)
        self.hide()
        self.setAlignment(Qt.AlignCenter)
        self._t = QTimer(self)
        self._t.setSingleShot(True)
        self._t.timeout.connect(self.hide)

    def show_message(self, text: str, ms: int = 2600, tone: str = "neutral") -> None:
        t = T()
        border = {"success": t.success, "danger": t.danger, "live": t.live}.get(tone, t.border_strong)
        self.setStyleSheet(f"background: {t.surface2}; color: {t.text}; border: 1px solid {border}; "
                           f"border-radius: 10px; padding: 10px 16px; font-weight: 600;")
        self.setText(text)
        self.adjustSize()
        par = self.parentWidget()
        self.move((par.width() - self.width()) // 2, par.height() - self.height() - 28)
        self.raise_()
        self.show()
        self._t.start(ms)


def elide(text: str, width: int, font: QFont | None = None) -> str:
    fm = QFontMetrics(font or QFont())
    return fm.elidedText(text or "", Qt.ElideRight, width)


def flatten(text: str) -> str:
    return " ".join((text or "").split())


def top_aligned(w: QWidget) -> QWidget:
    """Wrap a card so it keeps its natural height and any spare space stays outside it."""
    box = QWidget()
    v = QVBoxLayout(box)
    v.setContentsMargins(0, 0, 0, 0)
    v.setSpacing(0)
    v.addWidget(w)
    v.addStretch(1)
    return box


class frozen:
    """Suspend painting while a widget is rebuilt, then repaint once - no flicker or flashes."""

    def __init__(self, w: QWidget):
        self.w = w
        self.was = True

    def __enter__(self):
        self.was = self.w.updatesEnabled()
        if self.was:
            self.w.setUpdatesEnabled(False)
        return self.w

    def __exit__(self, *exc):
        if self.was:
            self.w.setUpdatesEnabled(True)
            self.w.update()
        return False
