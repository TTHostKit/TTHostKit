"""Rows that never wrap and never clip: a row of controls whose lower-priority members move into a
"More" menu when the window is too narrow for all of them, and a tab strip whose surplus tabs move
into a labelled "More views" menu (its tabs keep their names: they never shrink to icons)."""
from __future__ import annotations

from PySide6.QtCore import QEvent, QPoint, QRect, QSize, Qt, Signal
from PySide6.QtGui import QActionGroup
from PySide6.QtWidgets import QAbstractButton, QButtonGroup, QComboBox, QFrame, QMenu, QPushButton, QSizePolicy, QWidget

from . import icons, rtl
from .widgets import SEG_ICONS, T, button
from ..i18n import tr


def _under(b: QWidget, m: QMenu) -> QPoint:
    """Where on the screen a menu opens under its button: its start under the button's start, so in a
    right-to-left language the two right edges are in line."""
    if rtl.is_rtl(b):
        return b.mapToGlobal(b.rect().bottomRight()) - QPoint(m.sizeHint().width() - 1, 0)
    return b.mapToGlobal(b.rect().bottomLeft())


class FitRow(QWidget):
    """One row of controls. When they do not all fit, the ones with the lowest priority leave the row and are
    offered from a "More" button at its end instead, so the row stays one tidy line at any width.

    add(w, priority, keep, title): a higher priority stays longer; keep=True never leaves the row;
    title names the control in the More menu (a drop-down has no caption of its own).
    want(w, on): whether the page wants this control at all right now (use it instead of setVisible).
    more_text, more_tip: other words for the More button, already in the language in use.
    The row starts at the right in a right-to-left language, as a layout would."""

    def __init__(self, spacing: int = 8, more_text: str = "", more_tip: str = ""):
        super().__init__()
        self._gap = spacing
        self._items: list[dict] = []
        self._fitting = False
        self.more = button(more_text or tr("More"), "chevron-down", "ghost", more_tip or tr("The controls there is no room for on this row"))
        self.more.setParent(self)
        self.more.setAccessibleName(tr("More controls"))
        self.more.clicked.connect(self._open_more)
        self.more.hide()
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)

    # -- what is in the row -----------------------------------------------------------------
    def add(self, w: QWidget, priority: int = 0, keep: bool = False, title: str = "") -> None:
        w.setParent(self)
        self._items.append({"w": w, "pri": priority, "keep": keep, "want": True, "title": title})
        self._fit()

    def want(self, w: QWidget, on: bool) -> None:
        for it in self._items:
            if it["w"] is w and it["want"] != bool(on):
                it["want"] = bool(on)
                self._fit()

    def wanted(self, w: QWidget) -> bool:
        return any(it["w"] is w and it["want"] for it in self._items)

    def overflow(self) -> list[QWidget]:
        """The controls that are in the More menu right now."""
        return [it["w"] for it in self._items if it["want"] and it.get("over")]

    # -- sizes ----------------------------------------------------------------------------------
    def _row_h(self) -> int:
        hs = [it["w"].sizeHint().height() for it in self._items if it["want"]] + [self.more.sizeHint().height()]
        return max(hs)

    def sizeHint(self) -> QSize:
        live = [it for it in self._items if it["want"]]
        return QSize(sum(it["w"].sizeHint().width() for it in live) + self._gap * max(0, len(live) - 1), self._row_h())

    def minimumSizeHint(self) -> QSize:
        return QSize(120, self._row_h())

    def resizeEvent(self, e) -> None:
        super().resizeEvent(e)
        self._fit()

    def showEvent(self, e) -> None:
        super().showEvent(e)
        self._fit()

    def event(self, e) -> bool:
        if e.type() == QEvent.LayoutRequest and not self._fitting:   # a control changed its text, so its width
            self._fit()
        return super().event(e)

    def _fit(self) -> None:
        if self._fitting:
            return
        self._fitting = True
        try:
            live = [it for it in self._items if it["want"]]
            width = {id(it): it["w"].sizeHint().width() for it in live}
            more_w = self.more.sizeHint().width()
            avail = max(1, self.width())

            def total(shown: list[dict], with_more: bool) -> int:
                n = len(shown) + (1 if with_more else 0)
                return sum(width[id(it)] for it in shown) + (more_w if with_more else 0) + self._gap * max(0, n - 1)

            shown = list(live)
            if total(shown, False) > avail:
                order = sorted((it for it in live if not it["keep"]), key=lambda it: (it["pri"], -self._items.index(it)))
                for it in order:
                    shown.remove(it)
                    if total(shown, True) <= avail:
                        break
                for it in sorted((x for x in live if x not in shown), key=lambda x: -x["pri"]):
                    back = sorted(shown + [it], key=self._items.index)   # a smaller one may fit the room that is left
                    if total(back, True) <= avail:
                        shown = back
            over = [it for it in live if it not in shown]
            spare = avail - total(shown, bool(over))
            h = self._row_h()
            if self.minimumHeight() != h or self.maximumHeight() != h:
                self.setFixedHeight(h)
            x = 0
            for it in self._items:
                w = it["w"]
                it["over"] = it in over
                if it not in shown:
                    if not w.isHidden():
                        w.hide()
                    continue
                wd = width[id(it)]
                if spare < 0:   # even the controls that must stay are too wide: the first that can give way does
                    give = min(-spare, max(0, wd - max(40, w.minimumSizeHint().width())))
                    wd -= give
                    spare += give
                wh = min(h, w.sizeHint().height())
                w.setGeometry(rtl.visual_rect(self, QRect(x, (h - wh) // 2, wd, wh)))
                if w.isHidden():
                    w.show()
                x += wd + self._gap
            if over:
                mh = min(h, self.more.sizeHint().height())
                self.more.setGeometry(rtl.visual_rect(self, QRect(x, (h - mh) // 2, more_w, mh)))
            if self.more.isHidden() == bool(over):
                self.more.setVisible(bool(over))
        finally:
            self._fitting = False

    # -- the More menu --------------------------------------------------------------------------
    def build_menu(self) -> QMenu:
        m = QMenu(self)
        m.setToolTipsVisible(True)
        for it in self._items:
            if not (it["want"] and it.get("over")):
                continue
            w = it["w"]
            if isinstance(w, QComboBox):
                sub = m.addMenu(it["title"] or w.currentText())
                sub.setToolTip(w.toolTip())
                grp = QActionGroup(sub)
                for i in range(w.count()):
                    a = sub.addAction(w.itemText(i))
                    a.setCheckable(True)
                    a.setChecked(i == w.currentIndex())
                    grp.addAction(a)
                    a.triggered.connect(lambda _=False, w=w, i=i: (w.setCurrentIndex(i), w.activated.emit(i)))
            elif isinstance(w, QAbstractButton):
                text = (w.text().strip() or it["title"] or w.toolTip()).replace("&", "&&")
                if it["title"] and w.text().strip() and it["title"] not in w.text():
                    text = f"{it['title']}: {w.text().strip()}"
                if isinstance(w, QPushButton) and w.menu() is not None:
                    w.menu().setTitle(text)
                    m.addMenu(w.menu())
                    continue
                a = m.addAction(w.icon(), text) if not w.icon().isNull() else m.addAction(text)
                a.setToolTip(w.toolTip())
                a.setEnabled(w.isEnabled())
                a.triggered.connect(lambda _=False, w=w: w.click())
        return m

    def _open_more(self) -> None:
        m = self.build_menu()
        m.exec(_under(self.more, m))
        m.deleteLater()


class TabStrip(QFrame):
    """A row of named tabs that looks like the app's other tab bars and answers value() and set() like them.
    Tabs that do not fit are not squeezed and do not lose their names: they wait in a "More views" menu at
    the end of the row. The tab on show is always in the row itself."""

    changed = Signal(str)

    def __init__(self, options: list[tuple[str, str]], current: str = "", more_text: str = "",
                 icons_for: dict[str, str] | None = None):
        super().__init__()
        more_text = more_text or tr("More views")   # a caller's own words come already in the language in use
        self.setObjectName("Segmented")
        self._pad, self._gap = 3, 2
        self._fitting = False
        self.group = QButtonGroup(self)
        self.group.setExclusive(True)
        self.buttons: dict[str, QPushButton] = {}
        self._names: dict[str, str] = {}
        self._over: list[str] = []
        t = T()
        for key, text in options:
            b = button(text.replace("&", "&&"), kind="seg", checkable=True)
            b.setParent(self)
            ic = (icons_for or {}).get(key) or SEG_ICONS.get(key)
            if ic:
                b.setIcon(icons.icon(ic, t.muted, 15, active_color=t.accent if not t.dark else "#B9B0FF"))
                b.setIconSize(QSize(15, 15))
                b.setText(" " + b.text())
            b.setAccessibleName(text)
            b.clicked.connect(lambda _=False, k=key: self.changed.emit(k))
            self.group.addButton(b)
            self.buttons[key] = b
            self._names[key] = text
        self.more = button(" " + more_text, "chevron-down", "seg", tr("The views there is no room for on this row"))
        self.more.setParent(self)
        self.more.setAccessibleName(more_text)
        self.more.clicked.connect(self._open_more)
        self.more.hide()
        self.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Fixed)
        if options:
            self.set(current or options[0][0])

    def value(self) -> str:
        for k, b in self.buttons.items():
            if b.isChecked():
                return k
        return ""

    def set(self, key: str) -> None:
        if key in self.buttons:
            self.buttons[key].setChecked(True)
            self._fit()

    def overflow(self) -> list[str]:
        """The keys of the tabs that are in the More views menu right now."""
        return list(self._over)

    # -- sizes ----------------------------------------------------------------------------------
    def _w(self, b: QPushButton) -> int:
        return b.sizeHint().width()

    def _row_h(self) -> int:
        return max([b.sizeHint().height() for b in self.buttons.values()] + [self.more.sizeHint().height()]) + 2 * self._pad

    def sizeHint(self) -> QSize:
        n = len(self.buttons)
        return QSize(sum(self._w(b) for b in self.buttons.values()) + self._gap * max(0, n - 1) + 2 * self._pad, self._row_h())

    def minimumSizeHint(self) -> QSize:
        cur = self.buttons.get(self.value())
        return QSize((self._w(cur) if cur else 0) + self._w(self.more) + self._gap + 2 * self._pad, self._row_h())

    def resizeEvent(self, e) -> None:
        super().resizeEvent(e)
        self._fit()

    def showEvent(self, e) -> None:
        super().showEvent(e)
        self._fit()

    def _fit(self) -> None:
        if self._fitting:
            return
        self._fitting = True
        try:
            h = self._row_h()
            if self.minimumHeight() != h or self.maximumHeight() != h:
                self.setFixedHeight(h)
            keys = list(self.buttons)
            avail = max(1, self.width()) - 2 * self._pad
            full = sum(self._w(self.buttons[k]) for k in keys) + self._gap * max(0, len(keys) - 1)
            shown = list(keys)
            if full > avail:
                cur = self.value()
                room = avail - self._w(self.more) - self._gap
                if cur:
                    room -= self._w(self.buttons[cur]) + self._gap
                shown, used = [], 0
                for k in keys:
                    if k == cur:
                        shown.append(k)   # the tab on show always has its place
                        continue
                    wd = self._w(self.buttons[k]) + self._gap
                    if used + wd > room:
                        break
                    used += wd
                    shown.append(k)
                if cur and cur not in shown:
                    shown.append(cur)
            self._over = [k for k in keys if k not in shown]
            x, inner = self._pad, h - 2 * self._pad
            for k in keys:
                b = self.buttons[k]
                if k not in shown:
                    if not b.isHidden():
                        b.hide()
                    continue
                wd = self._w(b)
                b.setGeometry(rtl.visual_rect(self, QRect(x, self._pad, wd, inner)))
                if b.isHidden():
                    b.show()
                x += wd + self._gap
            if self._over:
                self.more.setGeometry(rtl.visual_rect(self, QRect(x, self._pad, self._w(self.more), inner)))
            if self.more.isHidden() == bool(self._over):
                self.more.setVisible(bool(self._over))
        finally:
            self._fitting = False

    def _open_more(self) -> None:
        m = QMenu(self)
        for k in self._over:
            b = self.buttons[k]
            a = m.addAction(b.icon(), self._names[k]) if not b.icon().isNull() else m.addAction(self._names[k])
            a.triggered.connect(lambda _=False, k=k: self._pick(k))
        m.exec(_under(self.more, m))
        m.deleteLater()

    def _pick(self, key: str) -> None:
        self.set(key)
        self.changed.emit(key)
