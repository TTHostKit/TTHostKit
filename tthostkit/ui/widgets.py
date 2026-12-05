"""Shared UI components: cards, headers, avatars, pills, toggle, chart, empty states."""
from __future__ import annotations

import math
from functools import lru_cache
import time
from pathlib import Path

from PySide6.QtCore import (QEasingCurve, QEvent, QObject, QPoint, QPointF, QPropertyAnimation, QRect, QRectF, QSize, Qt, QTimer,
                            Property, Signal)
from PySide6.QtGui import (QBrush, QColor, QFont, QFontMetrics, QIcon, QLinearGradient, QPainter, QPainterPath, QPen,
                           QPixmap)
from PySide6.QtWidgets import (QAbstractButton, QAbstractScrollArea, QAbstractSlider, QAbstractSpinBox, QApplication,
                               QBoxLayout, QComboBox, QCheckBox, QFrame, QGraphicsDropShadowEffect, QHBoxLayout, QLabel,
                               QLayout, QLineEdit, QListWidget, QListWidgetItem, QProgressBar, QPushButton, QSizePolicy, QSplitter, QStackedWidget, QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget, QButtonGroup)

from . import icons, rtl, theme
from ..logic import human_count
from .. import i18n
from ..i18n import tr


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
    # focus from Tab (with the ring the theme draws), not from a click: Qt has no "focus-visible", and a ring left
    # on every clicked button would be noise
    b.setFocusPolicy(Qt.TabFocus)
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
        # compact density: every card in the app is tighter by the same proportion
        pad = max(7, round(pad * 0.55))
        spacing = max(4, round(spacing * 0.6))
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
    """Card title with its controls on the right; the controls drop under the title when the
    card is too narrow to hold both on one line."""

    def __init__(self, title: str, icon: str = "", subtitle: str = "", actions: list[QWidget] | None = None):
        super().__init__()
        h = QBoxLayout(QBoxLayout.LeftToRight, self)
        h.setContentsMargins(0, 0, 0, 0)
        h.setSpacing(8)
        head = QHBoxLayout()
        head.setSpacing(7)
        if icon:
            ic = QLabel()
            ic.setPixmap(icons.pixmap(icon, T().accent, 15))
            head.addWidget(ic)
        v = QVBoxLayout()
        v.setSpacing(1)
        self.title = label(title, "h2")
        v.addWidget(self.title)
        if subtitle:
            self.sub = label(subtitle, "small", wrap=True)
            self.sub.setMinimumWidth(120)
            v.addWidget(self.sub)
        head.addLayout(v, 1)
        h.addLayout(head, 1)
        self._lay = h
        self._flow = FlowLayout(spacing=10, right=True)
        for a in actions or []:
            self._flow.addWidget(a)
        h.addLayout(self._flow)
        self._acts = list(actions or [])

    def resizeEvent(self, e) -> None:
        super().resizeEvent(e)
        if not self._acts:
            return
        widest = max(a.sizeHint().width() for a in self._acts)
        need = self.title.sizeHint().width() + 40 + widest
        want = QBoxLayout.LeftToRight if self.width() >= need else QBoxLayout.TopToBottom
        if self._lay.direction() != want:
            self._lay.setDirection(want)
            self._flow._right = want == QBoxLayout.LeftToRight
            self._flow.invalidate()


class PageHeader(QWidget):
    def __init__(self, title: str, subtitle: str = "", actions: list[QWidget] | None = None):
        super().__init__()
        h = QBoxLayout(QBoxLayout.LeftToRight, self)
        h.setContentsMargins(0, 0, 0, 6)
        h.setSpacing(8)
        v = QVBoxLayout()
        v.setSpacing(2)
        self.title = label(title, "title")
        self.subtitle = ElideLabel(subtitle, "subtitle", Qt.ElideRight)  # shortens rather than pushing buttons away
        v.addWidget(self.title)
        v.addWidget(self.subtitle)
        h.addLayout(v, 1)
        self.actions = FlowLayout(spacing=8, right=True)  # wraps onto more lines when the window is narrow
        self._acts = list(actions or [])
        for a in self._acts:
            self.actions.addWidget(a)
        h.addLayout(self.actions)
        self._lay = h

    def resizeEvent(self, e) -> None:
        """The buttons sit beside the title when there is room and under it when there is not."""
        super().resizeEvent(e)
        if not self._acts:
            return
        need = self.title.sizeHint().width() + 24 + sum(a.sizeHint().width() + 8 for a in self._acts if not a.isHidden())
        want = QBoxLayout.LeftToRight if self.width() >= need else QBoxLayout.TopToBottom
        if self._lay.direction() != want:
            self._lay.setDirection(want)
            self.actions._right = want == QBoxLayout.LeftToRight
            self.actions.invalidate()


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
        fm = QFontMetrics(self._font)
        w = fm.horizontalAdvance(self._text) + 18 if text else 0
        # 20 high for Latin text; taller scripts (Gujarati, Devanagari, Bengali, Thai) get the room they need.
        # The dot is the first letter of the text, so it sits at the start: at the right in a right-to-left language.
        self.setFixedSize(w, max(self.HEIGHT, fm.boundingRect(self._text).height() + 4) if text else self.HEIGHT)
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


_PICTURES = None   # the data folders, so any list can find a person's saved picture


def set_people_pictures(dp) -> None:
    """Tell the picture helpers where viewers' pictures are kept (called once, by the main window)."""
    global _PICTURES
    _PICTURES = dp


def person_pixmap(user: dict | None, size: int = 36) -> QPixmap:
    """A person's round picture: the one saved for them if there is one, else their initial on a
    colour of their own. Every list of people uses this, so a person looks the same everywhere."""
    u = user or {}
    path = u.get("avatar_path") or ""
    if not path and _PICTURES is not None and u.get("id"):
        try:
            cand = _PICTURES.viewer_pic(str(u["id"]))
            path = str(cand) if cand.exists() else ""
        except (OSError, AttributeError):
            path = ""
    seed = str(u.get("handle") or u.get("nickname") or u.get("id") or "?")
    return round_pixmap(path or None, size, seed, str(u.get("nickname") or u.get("handle") or "?"))


def person_icon(user: dict | None, size: int = 36) -> QIcon:
    return QIcon(person_pixmap(user, size))


def add_account(combo, acc, text: str | None = None) -> None:
    """Add an account to a drop-down with its picture. acc=None adds the 'All accounts' entry."""
    if combo.iconSize().width() != 20:
        combo.setIconSize(QSize(20, 20))
    if acc is None:
        combo.addItem(icons.icon("users", T().text2, 18), text or tr("All accounts"), None)
        return
    a = dict(acc)
    pm = round_pixmap(a.get("avatar_path"), 40, a.get("handle") or "", a.get("nickname") or a.get("handle") or "")
    combo.addItem(QIcon(pm), text if text is not None else f"@{a['handle']}", a["id"])


class Avatar(QWidget):
    def __init__(self, size: int = 40, parent=None, dense: bool = False):
        super().__init__(parent)
        self._size = size
        self._pm = QPixmap()
        self._live = False
        self._pulse = 0.0
        self._dense = dense  # in a list row: a red ring says live, with no tag and little room around it
        self._pad = 4 if dense else max(7, round(size * 0.2))  # room for the ring, the pulse and the LIVE tag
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
            rad = s / 2 + (2 + 2 * ease if self._dense else 3 + 5.5 * ease)
            p.drawEllipse(center, rad, rad)
        p.drawPixmap(o, o, self._pm)
        if self._live:
            # solid ring with a gap between it and the photo
            p.setPen(QPen(c, 2.4))
            p.setBrush(Qt.NoBrush)
            p.drawEllipse(center, s / 2 + (1.5 if self._dense else 2.5), s / 2 + (1.5 if self._dense else 2.5))
            if self._dense:
                return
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
    def __init__(self, icon: str, title: str, tone: str = "accent", inline: bool = False):
        """inline=True puts the number on the same line as its caption: half the height, for a
        row of plain counts."""
        super().__init__(pad=14, spacing=4)
        self._inline = inline
        t = T()
        col = {"accent": t.accent, "live": t.live, "success": t.success, "warning": t.warning, "info": t.info}[tone]
        # dense: icon and caption on one line, the number and its note on the next
        top = QHBoxLayout()
        top.setSpacing(6)
        chip = QLabel()
        chip.setFixedSize(20, 20)
        chip.setAlignment(Qt.AlignCenter)
        soft = QColor(col)
        soft.setAlpha(40)
        chip.setStyleSheet(f"background: rgba({soft.red()},{soft.green()},{soft.blue()},{soft.alpha()}); border-radius: 6px;")
        chip.setPixmap(icons.pixmap(icon, col, 13))
        top.addWidget(chip)
        self.caption = label(title, "statlabel")
        top.addWidget(self.caption, 1)
        self.add(top)
        if inline:
            self.trend = ElideLabel("", "small", Qt.ElideRight)
            self.trend.whole_or_none = True   # a short note beside a count: whole, or only in the tooltip
            self.trend.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
            top.addWidget(self.trend, 1)
            self.value = label("–", "stat")
            top.addWidget(self.value)
            self.setMinimumHeight(34)
            return
        row = QHBoxLayout()
        row.setSpacing(8)
        self.value = label("–", "stat")
        row.addWidget(self.value)
        self.trend = ElideLabel("", "small", Qt.ElideRight)
        self.trend.setAlignment(Qt.AlignRight | Qt.AlignBottom)
        row.addWidget(self.trend, 1)
        self.add(row)
        self.setMinimumHeight(52)

    def set(self, value, trend: str = "") -> None:
        self.value.setText(str(value))
        self.trend.setText(trend)

    STATUS = ("success", "warning", "danger", "live", "info", "accent")

    def set_status(self, status: str | None) -> None:
        """How the number stands, shown as a coloured bar along the card's starting edge and the number in that
        colour: success (good), warning, danger (bad), live, info. None or "" shows no judgement. The words on
        the card always say the same thing, so nothing rests on the colour alone."""
        status = status if status in self.STATUS else ""
        if status == getattr(self, "_status", ""):
            return
        self._status = status
        self.setProperty("status", status)
        self.value.setStyleSheet(f"color: {status_color(status)};" if status else "")
        self.update()

    def paintEvent(self, e) -> None:
        super().paintEvent(e)
        status = getattr(self, "_status", "")
        if not status:
            return
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(status_color(status)))
        w, inset = 3.0, 8.0
        x = self.width() - 1.5 - w if rtl.is_rtl(self) else 1.5
        p.drawRoundedRect(QRectF(x, inset, w, max(4.0, self.height() - 2 * inset)), w / 2, w / 2)
        p.end()


def status_color(status: str) -> str:
    """The colour of a status (a tone) in the current theme."""
    t = T()
    return {"success": t.success, "warning": t.warning, "danger": t.danger, "live": t.live, "info": t.info,
            "accent": t.accent}.get(status, t.text2)


class WrapLabel(QLabel):
    """Wrapped text that always has the height its words need at the width it was given, however narrow
    its place and whatever it sits in (a stack, a splitter and an aligned layout do not ask a label how
    tall it is at the width they give it, which is how wrapped text came to be cut off)."""

    def __init__(self, text: str = "", role: str = "", sel: bool = False):
        super().__init__(text)
        if role:
            self.setProperty("role", role)
        self.setWordWrap(True)
        self.setMinimumWidth(60)
        if sel:
            self.setTextInteractionFlags(Qt.TextSelectableByMouse)

    def _fit(self) -> None:
        h = self.heightForWidth(max(self.width(), self.minimumWidth()))
        if h > 0 and h != self.minimumHeight():
            self.setMinimumHeight(h)

    def setText(self, text: str) -> None:
        super().setText(text)
        self._fit()

    def resizeEvent(self, e) -> None:
        super().resizeEvent(e)
        self._fit()

    def event(self, e):
        if e.type() in (e.Type.FontChange, e.Type.StyleChange, e.Type.Polish):
            self._fit()
        return super().event(e)


class EmptyState(QWidget):
    def __init__(self, icon: str, title: str, text: str = "", action: QPushButton | None = None, compact: bool = False):
        super().__init__()
        v = QVBoxLayout(self)
        v.setSpacing(8)
        v.setContentsMargins(20, 18 if compact else 40, 20, 18 if compact else 40)
        t = T()
        ic = QLabel()
        sz = 40 if compact else 56
        ic.setFixedSize(sz, sz)
        ic.setAlignment(Qt.AlignCenter)
        ic.setStyleSheet(f"background: {t.accent_soft}; border-radius: {sz // 2}px;")
        ic.setPixmap(icons.pixmap(icon, t.accent if not t.dark else "#B9B0FF", 20 if compact else 26))
        # The content is kept in the middle by the two stretches, not by aligning the layout or the text: an
        # aligned item is given the height of its text on ONE line, so in a narrow place the wrapped text was cut.
        v.addStretch(1)
        v.addWidget(ic, 0, Qt.AlignHCenter)
        tl = WrapLabel(title, "h3" if compact else "h2")
        tl.setAlignment(Qt.AlignCenter)
        v.addWidget(tl)
        if text:
            tx = WrapLabel(text, "muted")
            tx.setAlignment(Qt.AlignHCenter | Qt.AlignTop)
            tx.setMaximumWidth(380)   # a comfortable line; in a wider place it sits in the middle
            row = QHBoxLayout()
            row.setContentsMargins(0, 0, 0, 0)
            row.setSpacing(0)
            row.addStretch(1)
            row.addWidget(tx, 1000)
            row.addStretch(1)
            v.addLayout(row)
        if action:
            v.addSpacing(6)
            v.addWidget(action, 0, Qt.AlignHCenter)
        v.addStretch(1)


class Toggle(QCheckBox):
    """iOS/Fluent style switch."""

    def __init__(self, checked: bool = False, parent=None):
        super().__init__(parent)
        self.setChecked(checked)
        self.setCursor(Qt.PointingHandCursor)
        self._pos = 1.0 if checked else 0.0
        # The animated property must NOT be called "pos": that is QWidget's own position, and
        # animating it slid the whole switch to the left edge of its row when it was turned on.
        self._a = QPropertyAnimation(self, b"knob", self)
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

    knob = Property(float, _get, _set)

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
        travel = r.width() - d - 6
        x = 3 + travel * (1.0 - self._pos if rtl.is_rtl(self) else self._pos)   # on = at the end: the left in Arabic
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


ROW_SIG = Qt.UserRole + 77   # what a list row shows, as sync_rows last drew it


def sync_rows(lst, rows: list) -> bool:
    """Bring a list of row widgets up to date without throwing it away. `rows` is what the list should hold,
    in order: (user_role, sig, make, setup) each, where user_role is what the row is (an account id, or a
    heading's key), sig everything the row shows (so equal sigs look the same), make() builds the row's
    widget (None for a plain text item) and setup(item) sets the item up (text, flags, size).

    Same rows in the same order: only the rows whose sig changed get a new widget, so a follower count that
    moved redraws one row, and a list where nothing changed is not touched at all. A row added, gone or moved:
    the list is built again, keeping where it was scrolled. Either way the selection is the caller's to set.
    True when the list was built again. (A list rebuilt on every background refresh blinked, and the person
    looking at it lost their place: seen on Accounts and Live, 5 December 2026.)"""
    have = [lst.item(i).data(Qt.UserRole) for i in range(lst.count())]
    want = [r[0] for r in rows]
    if have == want:
        for i, (_k, sig, make, setup) in enumerate(rows):
            it = lst.item(i)
            if it.data(ROW_SIG) == sig:
                continue
            it.setData(ROW_SIG, sig)
            if setup is not None:
                setup(it)
            if make is not None:
                old = lst.itemWidget(it)
                w = make()
                lst.setItemWidget(it, w)
                it.setSizeHint(QSize(100, w.sizeHint().height()))
                if old is not None:
                    old.hide()
                    old.deleteLater()
        return False
    bar = lst.verticalScrollBar().value()
    lst.clear()
    for key, sig, make, setup in rows:
        it = QListWidgetItem()
        it.setData(Qt.UserRole, key)
        it.setData(ROW_SIG, sig)
        if setup is not None:
            setup(it)
        lst.addItem(it)
        if make is not None:
            w = make()
            it.setSizeHint(QSize(100, w.sizeHint().height()))
            lst.setItemWidget(it, w)
    lst.verticalScrollBar().setValue(bar)
    return True


class SortItem(QTableWidgetItem):
    """A table cell that sorts the way a person reads it: by `key` when one is given (bytes, a time), else by
    its text read as the app's lists read it (numbers as numbers, empty last; insights.sort_key)."""

    def __init__(self, *args, key=None):
        super().__init__(*args)
        self.key = key

    def __lt__(self, other) -> bool:
        a, b = getattr(self, "key", None), getattr(other, "key", None)
        if a is not None and b is not None:
            return a < b
        from .pages.insights import sort_key
        return sort_key(self.text()) < sort_key(other.text())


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
    "replay": "play", "stats": "trending-up", "watch": "radio", "past": "clock", "chat": "message",
    "scorecard": "trending-up", "gifters": "crown",
    "host": "radio", "gifterlens": "crown", "audience": "users", "reports": "download", "goals": "star", "repeat": "rotate-ccw",
    "length": "clock", "battles": "sparkles", "topics": "message", "timing": "clock", "lifecycle": "trending-up", "winback": "heart",
    "funnel": "filter", "cohorts": "users", "followers_back": "user-plus", "shared": "eye", "hosts": "users",
    "grid": "grid", "list": "list", "forecast": "trending-up", "postlive": "film", "rival": "users",
    "postlens": "film", "postscore": "list", "postgrowth": "trending-up", "posttimes": "clock",
    "giving": "chart", "thanks": "send", "studio": "smartphone", "income": "chart", "explore": "sliders",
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
        self._full: dict[str, str] = {}
        self._tips: dict[str, str] = {}
        self._compact = False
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
            self._full[key] = b.text()
            self._tips[key] = text
            h.addWidget(b)
        self.group.buttonToggled.connect(lambda *_: self._relabel())
        self.set(current or options[0][0])

    # When there is not room for every label, the tabs that are not selected shrink to their icon
    # (the name moves to the tooltip), so a tab bar never runs off the edge of the window.
    def _can_compact(self) -> bool:
        return all(not b.icon().isNull() for b in self.buttons.values())

    def _width_for(self, compact: bool) -> int:
        m = self.layout().contentsMargins()
        total = m.left() + m.right() + self.layout().spacing() * max(0, len(self.buttons) - 1)
        for k, b in self.buttons.items():
            fm = b.fontMetrics()
            text = self._full[k] if (not compact or b.isChecked()) else ""
            # what the button itself asks for: its words, 8 px of padding each side, a 1 px border each side, and
            # the 15 px icon with its 4 px gap. (This used to add some 15 px a button too many, so a row of tabs
            # shrank to icons while its words still fitted.)
            icon = 0 if b.icon().isNull() else 19
            total += (fm.horizontalAdvance(text) + 18 + icon) if text else 34
        return total

    def sizeHint(self) -> QSize:
        return QSize(max(super().sizeHint().width(), self._width_for(False)), super().sizeHint().height())

    def minimumSizeHint(self) -> QSize:
        if not self._can_compact():
            return super().minimumSizeHint()
        return QSize(self._width_for(True), super().minimumSizeHint().height())

    def _relabel(self) -> None:
        compact = self._compact
        for k, b in self.buttons.items():
            short = compact and not b.isChecked()
            want = "" if short else self._full[k]
            if b.text() != want:
                b.setText(want)
            b.setToolTip(self._tips[k] if short else "")
            if short:
                b.setFixedWidth(34)
            else:
                b.setMinimumWidth(0)
                b.setMaximumWidth(16777215)

    def resizeEvent(self, e) -> None:
        super().resizeEvent(e)
        compact = self._can_compact() and self.width() < self._width_for(False)
        if compact != self._compact:
            self._compact = compact
            self._relabel()

    def set(self, key: str) -> None:
        if key in self.buttons:
            self.buttons[key].setChecked(True)

    def value(self) -> str:
        for k, b in self.buttons.items():
            if b.isChecked():
                return k
        return ""


class SearchBox(QLineEdit):
    def __init__(self, placeholder: str = ""):
        super().__init__()
        self.setPlaceholderText(placeholder or tr("Search"))
        self.setProperty("search", "true")
        # The room for the magnifier is "padding-left" in the style sheet in every language: Qt gives a
        # right-to-left box that room at its right, where the magnifier is drawn.
        self.setClearButtonEnabled(True)
        self.setMinimumWidth(220)

    def paintEvent(self, e):
        super().paintEvent(e)
        p = QPainter(self)
        pm = icons.pixmap("search", T().muted, 15)
        at = rtl.visual_rect(self, QRect(10, (self.height() - 15) // 2, 15, 15))
        p.drawPixmap(at.x(), at.y(), pm)


class AreaChart(QWidget):
    """Smooth area chart for follower history with hover readout."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.points: list[tuple[float, float]] = []
        self.setMouseTracking(True)
        self.setMinimumHeight(200)
        self.hover: int | None = None
        rtl.keep_ltr(self)   # time runs left to right in every language
        self.label = tr("Followers")
        self.empty_text = tr("History builds up as checks run")
        self.floor: float | None = None  # lowest value the axis may show (0 for counts)

    def set_points(self, pts: list[tuple[float, float]], label: str = "") -> None:
        self.points = [(float(t), float(v)) for t, v in pts if v is not None]
        self.label = label or tr("Followers")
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
        p = rtl.painter(self)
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
            txt = i18n.fmt_int(int(round(val))) if (vmax - vmin) < 2000 else human_count(int(round(val)))
            p.drawText(QRectF(0, y - 8, area.left() - 8, 16), Qt.AlignRight | Qt.AlignVCenter, txt)
        # x labels
        n = 4 if tmax > tmin else 1
        for i in range(n + 1):
            tt = tmin + (tmax - tmin) * i / max(1, n)
            x = area.left() + area.width() * i / max(1, n)
            fmt = "%d %b" if tmax - tmin > 2 * 86400 else "%H:%M"
            s = i18n.strftime(fmt, tt)
            p.setPen(QColor(t.muted))
            over = 0.0
            if i18n.is_rtl():   # "1 ديسمبر" is wider than "01 Dec": the last date is moved in, not cut by the edge
                over = max(0.0, x + p.fontMetrics().horizontalAdvance(s) / 2 - (self.width() - 2))
            p.drawText(QRectF(x - 40 - over, area.bottom() + 6, 80, 16), Qt.AlignCenter, s)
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
            # i18n: on a chart, under the pointer: a number and what it counts, as in "1,234 followers"
            txt = tr("{n} {what}", n=i18n.fmt_int(int(hv)), what=self.label.lower())
            sub = i18n.fmt_date(ht, "datetime")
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
        rtl.keep_ltr(self)   # a small chart over time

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


def _mirrored_in(layout: QLayout, area: QRect, item: QRect) -> QRect:
    """Where a layout that places its items by hand puts one: the place worked out from the left, or its mirror
    image inside the layout's area when the widget is right to left (Qt's own layouts do this themselves)."""
    w = layout.parentWidget()
    if w is None or w.layoutDirection() != Qt.RightToLeft:
        return item
    return QRect(2 * area.x() + area.width() - item.x() - item.width(), item.y(), item.width(), item.height())


class FlowLayout(QLayout):
    """Lays widgets out left to right and wraps to a new line when the row is full, so a row of
    buttons never pushes its card wider than the window. right=True packs each line to the right."""

    def __init__(self, parent=None, spacing: int = 8, right: bool = False):
        super().__init__(parent)
        self._items: list = []
        self._gap = spacing
        self._right = right
        self.setContentsMargins(0, 0, 0, 0)

    def addItem(self, item) -> None:
        self._items.append(item)

    def count(self) -> int:
        return len(self._items)

    def itemAt(self, i: int):
        return self._items[i] if 0 <= i < len(self._items) else None

    def takeAt(self, i: int):
        return self._items.pop(i) if 0 <= i < len(self._items) else None

    def expandingDirections(self):
        return Qt.Orientation(0)

    def hasHeightForWidth(self) -> bool:
        return True

    def heightForWidth(self, width: int) -> int:
        return self._place(QRect(0, 0, width, 0), dry=True)

    def setGeometry(self, rect: QRect) -> None:
        super().setGeometry(rect)
        self._place(rect, dry=False)

    def _live(self) -> list:
        return [i for i in self._items if not i.isEmpty()]

    def sizeHint(self) -> QSize:
        live = self._live()
        w = sum(i.sizeHint().width() for i in live) + self._gap * max(0, len(live) - 1)
        return QSize(w, max((i.sizeHint().height() for i in live), default=0))

    def minimumSize(self) -> QSize:
        live = self._live()
        return QSize(max((i.minimumSize().width() for i in live), default=0),
                     max((i.minimumSize().height() for i in live), default=0))

    def _place(self, rect: QRect, dry: bool) -> int:
        lines: list[list] = [[]]
        used = 0
        for it in self._live():
            wd = min(it.sizeHint().width(), max(rect.width(), it.minimumSize().width()))
            if lines[-1] and used + wd > rect.width():
                lines.append([])
                used = 0
            lines[-1].append((it, wd))
            used += wd + self._gap
        y = rect.y()
        for line in lines:
            if not line:
                continue
            line_h = max(it.sizeHint().height() for it, _ in line)
            total = sum(wd for _, wd in line) + self._gap * (len(line) - 1)
            x = rect.x() + (max(0, rect.width() - total) if self._right else 0)
            for it, wd in line:
                if not dry:
                    h = it.sizeHint().height()
                    it.setGeometry(_mirrored_in(self, rect, QRect(x, y + (line_h - h) // 2, wd, h)))
                x += wd + self._gap
            y += line_h + self._gap
        return max(0, y - self._gap - rect.y())


class FlowBox(QWidget):
    """A wrapping row that always reserves the height its lines need. Use it where the parent
    cannot work that out itself (inside a splitter or a tab), so a second line never overlaps
    what is below it."""

    def __init__(self, spacing: int = 8, right: bool = False):
        super().__init__()
        self.flow = FlowLayout(self, spacing=spacing, right=right)

    def add(self, w: QWidget) -> None:
        self.flow.addWidget(w)
        self._fit()

    def _fit(self) -> None:
        h = self.flow.heightForWidth(max(1, self.width()))
        if h != self.height() or self.minimumHeight() != h:
            self.setFixedHeight(max(1, h))

    def resizeEvent(self, e) -> None:
        super().resizeEvent(e)
        self._fit()

    def showEvent(self, e) -> None:
        super().showEvent(e)
        self._fit()


class TileLayout(QLayout):
    """Equal-width tiles in as many columns as fit (never narrower than min_width each),
    so a row of stat cards becomes two rows instead of running off the window."""

    def __init__(self, parent=None, min_width: int = 170, spacing: int = 14, max_cols: int = 0):
        super().__init__(parent)
        self._items: list = []
        self._min = max(110, round(min_width * 0.85))
        self._gap = max(6, round(spacing * 0.6))
        self._max = max_cols
        self.setContentsMargins(0, 0, 0, 0)

    def addItem(self, item) -> None:
        self._items.append(item)

    def count(self) -> int:
        return len(self._items)

    def itemAt(self, i: int):
        return self._items[i] if 0 <= i < len(self._items) else None

    def takeAt(self, i: int):
        return self._items.pop(i) if 0 <= i < len(self._items) else None

    def hasHeightForWidth(self) -> bool:
        return True

    def _live(self) -> list:
        return [i for i in self._items if not i.isEmpty()]

    def _cols(self, width: int, n: int) -> int:
        c = max(1, (width + self._gap) // (self._min + self._gap))
        if self._max:
            c = min(c, self._max)
        return max(1, min(c, n))

    def _row_h(self) -> int:
        return max((i.sizeHint().height() for i in self._live()), default=0)

    def heightForWidth(self, width: int) -> int:
        n = len(self._live())
        if not n:
            return 0
        rows = -(-n // self._cols(width, n))
        return rows * self._row_h() + (rows - 1) * self._gap

    def sizeHint(self) -> QSize:
        n = len(self._live())
        c = min(n, self._max) if self._max else n
        return QSize(c * self._min + max(0, c - 1) * self._gap, self._row_h())

    def minimumSize(self) -> QSize:
        return QSize(self._min, self._row_h())

    def setGeometry(self, rect: QRect) -> None:
        super().setGeometry(rect)
        live = self._live()
        if not live:
            return
        cols = self._cols(rect.width(), len(live))
        wd = (rect.width() - (cols - 1) * self._gap) // cols
        h = self._row_h()
        for k, it in enumerate(live):
            r, c = divmod(k, cols)
            it.setGeometry(_mirrored_in(self, rect, QRect(rect.x() + c * (wd + self._gap), rect.y() + r * (h + self._gap), wd, h)))


class Reflow(QObject):
    """Turns a side-by-side row into a stack when its widget is too narrow for the row,
    and back again when there is room."""

    def __init__(self, host: QWidget, layout: QBoxLayout, need: int):
        super().__init__(host)
        self.host, self.lay, self.need = host, layout, need
        host.installEventFilter(self)

    def eventFilter(self, obj, e) -> bool:
        if obj is self.host and e.type() == QEvent.Resize:
            want = QBoxLayout.LeftToRight if self.host.width() >= self.need else QBoxLayout.TopToBottom
            if self.lay.direction() != want:
                self.lay.setDirection(want)
        return False


def reflow_row(need: int, spacing: int = 16) -> tuple[QWidget, QBoxLayout]:
    """A row that stacks its children vertically below `need` pixels of width."""
    host = QWidget()
    lay = QBoxLayout(QBoxLayout.LeftToRight, host)
    lay.setContentsMargins(0, 0, 0, 0)
    lay.setSpacing(spacing)
    Reflow(host, lay, need)
    return host, lay


_UI_STATE: dict | None = None


def ui_state() -> dict:
    """Small things the window remembers between runs (where the user left each divider)."""
    global _UI_STATE
    if _UI_STATE is None:
        import json
        from .. import paths
        try:
            _UI_STATE = json.loads((paths.settings_dir() / "ui_state.json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            _UI_STATE = {}
        if not isinstance(_UI_STATE, dict):
            _UI_STATE = {}
    return _UI_STATE


def save_ui_state() -> None:
    import json
    from .. import paths
    try:
        (paths.settings_dir() / "ui_state.json").write_text(json.dumps(ui_state(), indent=1), encoding="utf-8")
    except OSError:
        pass


class Split(QSplitter):
    """Two panels side by side with a divider the user can drag. Where they leave it is
    remembered (by `key`). With `need`, the panels stack one above the other when the space is
    narrower than that, and go back side by side when there is room."""

    def __init__(self, key: str = "", need: int = 0, handle: int = 10, stacked_first: int = 0):
        super().__init__(Qt.Horizontal)
        self.key, self.need = key, need
        self.stacked_first = stacked_first  # height of the first panel when the two are stacked (0 = let Qt share it)
        self._restored = False
        self._default: list[int] | None = None  # the share of the width each panel has until the user drags the divider
        self.setHandleWidth(handle)
        self.setChildrenCollapsible(False)
        t = T()
        self.setStyleSheet("QSplitter::handle { background: transparent; border-radius: 3px; }"
                           f"QSplitter::handle:hover {{ background: {t.accent_soft}; }}"
                           f"QSplitter::handle:pressed {{ background: {t.accent}; }}")
        self.splitterMoved.connect(self._moved)
        self._save = QTimer(self)
        self._save.setSingleShot(True)
        self._save.setInterval(600)
        self._save.timeout.connect(save_ui_state)

    def addWidget(self, w) -> None:
        super().addWidget(w)
        self.handle(self.count() - 1).setToolTip(tr("Drag to resize the panels"))

    SMALLEST = 0.1   # no panel is given less than this share of the width, whatever was remembered

    def setSizes(self, sizes) -> None:
        if self._default is None and self.orientation() == Qt.Horizontal and len(sizes) > 1 and all(x > 0 for x in sizes):
            self._default = [int(x) for x in sizes]   # the first sizes the page gives are its intended shares
        super().setSizes(sizes)

    def _sound(self, sizes) -> bool:
        """Whether these widths leave every panel wide enough to read."""
        ok = isinstance(sizes, list) and len(sizes) == self.count() and all(isinstance(x, int) and x > 0 for x in sizes)
        return bool(ok and min(sizes) >= self.SMALLEST * sum(sizes))

    def _moved(self, *_a) -> None:
        if self.key and self.orientation() == Qt.Horizontal and self._sound(self.sizes()):
            ui_state()["split." + self.key] = self.sizes()
            self._save.start()

    def showEvent(self, e) -> None:
        super().showEvent(e)
        if not self._restored:
            self._restored = True
            self.restore()

    def restore(self) -> None:
        """Side by side again: the widths the user chose, or else the page's own shares. Never whatever the
        panels happened to measure while they were stacked or the window was small (that left one panel a
        sliver after the window came back from the tray)."""
        if self.orientation() != Qt.Horizontal or self.count() < 2:
            return
        sizes = ui_state().get("split." + self.key) if self.key else None
        if not self._sound(sizes):
            sizes = self._default
        if not self._sound(sizes):
            sizes = [1] * self.count()
        room = max(self.count(), self.width() - self.handleWidth() * (self.count() - 1))
        total = sum(sizes)
        super().setSizes([max(1, round(room * x / total)) for x in sizes])

    def resizeEvent(self, e) -> None:
        super().resizeEvent(e)
        if self.need:
            want = Qt.Horizontal if self.width() >= self.need else Qt.Vertical
            if self.orientation() != want:
                first = self.widget(0)
                if first is not None:  # a side panel's width limit must not apply once it sits on top
                    if want == Qt.Vertical:
                        self._first_max = first.maximumWidth()
                        first.setMaximumWidth(16777215)
                    elif getattr(self, "_first_max", None):
                        first.setMaximumWidth(self._first_max)
                self.setOrientation(want)
                if want == Qt.Horizontal:
                    self.restore()
                elif self.stacked_first and self.count() == 2:  # the list stays short so what it opens has the room
                    self.setSizes([self.stacked_first, max(100, self.height() - self.stacked_first)])


def top_box(w: QWidget) -> QWidget:
    """w at the top of its own column, so a short card does not stretch to the panel's height."""
    host = QWidget()
    v = QVBoxLayout(host)
    v.setContentsMargins(0, 0, 0, 0)
    v.addWidget(w)
    v.addStretch(1)
    return host


class Spinner(QWidget):
    """A small turning arc: something is being done right now. It only runs while it is on show."""

    def __init__(self, size: int = 14):
        super().__init__()
        self.setFixedSize(size, size)
        self._a = 0
        self._t = QTimer(self)
        self._t.setInterval(60)
        self._t.timeout.connect(self._step)

    def _step(self) -> None:
        self._a = (self._a + 24) % 360
        self.update()

    def showEvent(self, e) -> None:
        super().showEvent(e)
        self._t.start()

    def hideEvent(self, e) -> None:
        self._t.stop()
        super().hideEvent(e)

    def paintEvent(self, _e) -> None:
        t = T()
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        r = QRectF(2, 2, self.width() - 4, self.height() - 4)
        p.setPen(QPen(QColor(t.border_strong), 2))
        p.drawEllipse(r)
        pen = QPen(QColor(t.accent), 2)
        pen.setCapStyle(Qt.RoundCap)
        p.setPen(pen)
        p.drawArc(r, -self._a * 16, 100 * 16)


class Doing(QWidget):
    """One line saying what is being done right now, with a spinner while it is going on and, when
    the size of the job is known, a thin bar of how far it has got. Hidden text means nothing is
    happening; say(text) with busy=False shows a plain status line with no spinner."""

    def __init__(self, role: str = "small"):
        super().__init__()
        v = QVBoxLayout(self)
        v.setContentsMargins(0, 0, 0, 0)
        v.setSpacing(3)
        h = QHBoxLayout()
        h.setContentsMargins(0, 0, 0, 0)
        h.setSpacing(6)
        self.spin = Spinner()
        self.spin.hide()
        h.addWidget(self.spin, 0, Qt.AlignTop)
        self.text = label("", role, wrap=True)
        h.addWidget(self.text, 1)
        v.addLayout(h)
        self.bar = QProgressBar()
        self.bar.setTextVisible(False)
        self.bar.setFixedHeight(4)
        self.bar.hide()
        v.addWidget(self.bar)

    def say(self, text: str, busy: bool = False, done: int = 0, of: int | None = None) -> None:
        if self.text.text() != text:
            self.text.setText(text)
        self.spin.setVisible(busy)
        show_bar = busy and bool(of) and of > 0
        if show_bar:
            self.bar.setRange(0, int(of))
            self.bar.setValue(min(int(done), int(of)))
        elif busy:
            self.bar.setRange(0, 0)  # the size of the job is not known: a moving bar
        self.bar.setVisible(busy)
        self.setVisible(bool(text))


class FitStack(QStackedWidget):
    """A stack that is only as big as the page it is showing. (A plain one is as wide and tall as
    its biggest page, so one wide tab would push every other tab off the window.)

    Put it on a page with `fitted()`: page.addWidget(stack.fitted(), 1). Qt works out the height of a stack
    for a given width from every page in it, the hidden ones too, so a short list on one tab was stretched
    down to the height of the longest other tab. The holder that fitted() gives asks the shown page only."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._told: QSize | None = None
        self._holder: QWidget | None = None
        self.currentChanged.connect(lambda _i: self._nudge())

    def fitted(self) -> QWidget:
        if self._holder is None:
            self._holder = _FitHolder(self)
        return self._holder

    def _nudge(self) -> None:
        self.updateGeometry()
        if self._holder is not None:
            self._holder.updateGeometry()

    def sizeHint(self) -> QSize:
        w = self.currentWidget()
        return w.sizeHint() if w else super().sizeHint()

    def minimumSizeHint(self) -> QSize:
        w = self.currentWidget()
        return w.minimumSizeHint() if w else super().minimumSizeHint()

    def event(self, e) -> bool:
        # the page on show changed size after it was shown (its list was filled, or emptied): say so
        if e.type() == QEvent.LayoutRequest:
            w = self.currentWidget()
            hint = w.sizeHint() if w is not None else None
            if hint is not None and hint != self._told:
                self._told = hint
                self._nudge()
        return super().event(e)


class _FitHolder(QWidget):
    """What a FitStack sits in on its page (see FitStack.fitted). It has no layout of its own on purpose:
    a layout would ask the stack's hidden pages for their height again."""

    def __init__(self, stack: FitStack):
        super().__init__()
        self.stack = stack
        stack.setParent(self)
        sp = QSizePolicy(QSizePolicy.Preferred, QSizePolicy.Preferred)
        sp.setHeightForWidth(True)
        self.setSizePolicy(sp)

    def sizeHint(self) -> QSize:
        return self.stack.sizeHint()

    def minimumSizeHint(self) -> QSize:
        return self.stack.minimumSizeHint()

    def hasHeightForWidth(self) -> bool:
        return True

    def heightForWidth(self, width: int) -> int:
        w = self.stack.currentWidget()
        if w is not None and w.hasHeightForWidth():
            return max(w.heightForWidth(width), w.minimumSizeHint().height())
        return self.stack.sizeHint().height()

    def resizeEvent(self, e) -> None:
        super().resizeEvent(e)
        self.stack.setGeometry(self.rect())


class ElideLabel(QLabel):
    """A one-line label that shortens long text (file paths) with … in the middle instead of
    forcing its card wider; the full text is in the tooltip."""

    def __init__(self, text: str = "", kind: str = "", mode=Qt.ElideMiddle):
        super().__init__()
        if kind:
            self.setProperty("role", kind)
        self._full = ""
        self._mode = mode
        self.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Preferred)
        self.setMinimumWidth(40)
        self.setText(text)

    def setText(self, text: str) -> None:
        self._full = text or ""
        self.setToolTip(self._full)
        self._apply()

    def text(self) -> str:
        return self._full

    whole_or_none = False   # True: a note that does not fit whole is left out (it stays in the tooltip), never cut to "All g…"

    def _apply(self) -> None:
        room = max(10, self.width() - 2)
        if self.whole_or_none and self.fontMetrics().horizontalAdvance(self._full) > room:
            super().setText("")
            return
        super().setText(self.fontMetrics().elidedText(self._full, self._mode, room))

    def resizeEvent(self, e) -> None:
        super().resizeEvent(e)
        self._apply()


class SmoothScroll(QObject):
    """One natural scrolling feel for the whole app.

    The mouse wheel glides instead of jumping, a list that has reached its end hands the wheel
    on to the page behind it, and the wheel never changes a drop-down or number box by accident
    while you are scrolling past it."""

    STEP = 96  # pixels per wheel notch

    def __init__(self, app: QApplication):
        super().__init__(app)
        self._anim: dict[int, QPropertyAnimation] = {}
        self._target: dict[int, int] = {}
        app.installEventFilter(self)

    @staticmethod
    def _bar_for(obj: QObject, direction: int):
        """The nearest scroll bar above obj that can still move in this direction."""
        w = obj
        while isinstance(w, QWidget):
            name = w.metaObject().className()
            if "WebEngine" in name or "QQuick" in name or name == "QComboBoxPrivateContainer":
                return None
            if isinstance(w, QAbstractScrollArea):
                bar = w.verticalScrollBar()
                if bar.maximum() > bar.minimum() and (bar.value() > bar.minimum() if direction < 0 else bar.value() < bar.maximum()):
                    return bar
            if w.isWindow():
                break
            w = w.parentWidget()
        return None

    @staticmethod
    def _on_a_row(bar, goal: int, direction: int) -> int:
        """In a list of rows the wheel stops on the edge of a row, so no row is left cut at the top."""
        from PySide6.QtWidgets import QAbstractItemView
        from . import wholerows
        view = bar.parentWidget()
        while view is not None and not isinstance(view, QAbstractItemView):
            if isinstance(view, QAbstractScrollArea) or view.isWindow():
                return goal
            view = view.parentWidget()
        if view is None or view.verticalScrollBar() is not bar:
            return goal
        new = wholerows.snapped(view, goal, bar.maximum())
        if new == bar.value() and goal != bar.value():   # rounding must never swallow the turn of the wheel
            new = max(bar.minimum(), min(bar.maximum(), new + direction * wholerows.row_step(view)))
        return new

    def eventFilter(self, obj, e) -> bool:
        if e.type() != QEvent.Wheel or not isinstance(obj, QWidget):
            return False
        if e.modifiers() & (Qt.ControlModifier | Qt.ShiftModifier):
            return False
        dy = e.angleDelta().y()
        if dy == 0:
            return False
        w = obj
        while isinstance(w, QWidget):  # leave web pages and open drop-down lists to themselves
            name = w.metaObject().className()
            if "WebEngine" in name or "QQuick" in name or name == "QComboBoxPrivateContainer":
                return False
            if w.isWindow():
                break
            w = w.parentWidget()
        if isinstance(obj, (QComboBox, QAbstractSpinBox, QAbstractSlider)) and obj.hasFocus() \
                and not isinstance(obj.parentWidget(), QAbstractScrollArea):
            return False  # the user clicked into it: the wheel may change it
        direction = -1 if dy > 0 else 1
        bar = self._bar_for(obj, direction)
        if bar is None:
            return isinstance(obj, (QComboBox, QAbstractSpinBox))  # nothing to scroll: do not change values either
        px = e.pixelDelta().y()
        if px and e.phase() != Qt.NoScrollPhase:  # touchpad: already smooth, follow the fingers
            bar.setValue(bar.value() - px)
            return True
        key = id(bar)
        anim = self._anim.get(key)
        running = anim is not None and anim.state() == QPropertyAnimation.Running
        base = self._target.get(key, bar.value()) if running else bar.value()
        goal = max(bar.minimum(), min(bar.maximum(), base - round(dy / 120 * self.STEP)))
        goal = self._on_a_row(bar, goal, direction)
        self._target[key] = goal
        if anim is None:
            anim = QPropertyAnimation(bar, b"value", bar)
            anim.setEasingCurve(QEasingCurve.OutCubic)
            self._anim[key] = anim
            bar.destroyed.connect(lambda *_: (self._anim.pop(key, None), self._target.pop(key, None)))
        anim.stop()
        anim.setDuration(180)
        anim.setStartValue(bar.value())
        anim.setEndValue(goal)
        anim.start()
        return True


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


def fit_to_screen(w: QWidget, width: int, height: int, min_w: int, min_h: int) -> None:
    """Give a window its usual size, but never more than the screen it opens on has room for (a small
    or scaled screen), lowering its smallest size to match."""
    scr = w.screen() or QApplication.primaryScreen()
    a = scr.availableGeometry() if scr is not None else None
    if a is not None and a.width() > 300 and a.height() > 300:
        room_w, room_h = a.width() - 16, a.height() - 40  # leave space for the frame and the title bar
        min_w, min_h = min(min_w, room_w), min(min_h, room_h)
        width, height = max(min_w, min(width, room_w)), max(min_h, min(height, room_h))
    w.resize(width, height)
    w.setMinimumSize(min_w, min_h)
