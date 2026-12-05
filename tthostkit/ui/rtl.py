"""Right-to-left languages (Arabic, Urdu): what the screens need beyond translated text.

    rtl.apply(app, "ar")      once at start and again whenever the language changes

Qt does most of it from one switch, ``QApplication.setLayoutDirection``: every layout runs right to left,
menus, tabs, tables and scroll bars swap sides, and ``Qt.AlignLeft`` in a layout means "the start".
Three things Qt cannot know, and this file holds the rules for:

1. Widgets that paint themselves (PAINTED below says, for each, whether its picture swaps sides).
   A time axis never does: charts, the replay timeline and the heat map of hours read left to right in every
   language, as a clock and a video player do. Use ``keep_ltr(widget)`` on those.
2. Icons that point somewhere. A "next" chevron points left in Arabic (``icon_name``), a few pictures are
   drawn mirrored (``MIRRORED``), and the rest (play, clock, charts, refresh) stay as they are.
3. Text that is always left to right inside a right-to-left sentence: @usernames, links, file paths,
   numbers with units. ``isolate(text)`` keeps their letters in order."""
from __future__ import annotations

from PySide6.QtCore import QEvent, QObject, QRect, QSize, Qt, QTimer
from PySide6.QtGui import QIcon, QPainter, QPalette, QPixmap, QTextDocument, QTransform
from PySide6.QtWidgets import (QAbstractItemView, QApplication, QDateTimeEdit, QLabel, QLineEdit, QProxyStyle,
                               QPushButton, QStyle, QStyledItemDelegate, QStyleOption, QWidget)

from .. import i18n

# Icons with a twin that points the other way: the name is swapped.
SWAPPED = {"chevron-right": "chevron-left", "chevron-left": "chevron-right"}
# Icons whose picture is drawn mirrored: they show a direction of reading or of leaving.
MIRRORED = {"external-link", "send", "list", "panel-left", "volume", "volume-x", "message"}
# Icons that look as if they point somewhere and must NOT change: playing and time run the same way everywhere.
NEVER_MIRRORED = {"play", "pause", "stop", "record", "video", "film", "clock", "rotate-ccw", "refresh-cw", "trending-up",
                  "chart", "activity", "search", "check", "download", "chevron-down"}

# Every widget under tthostkit/ui that paints itself, and what a right-to-left language asks of it.
#   "mirror": its picture swaps sides (draw from the right; use visual_rect() for each rectangle)
#   "layout": it paints only a background or a shape and its children sit in a layout: Qt mirrors it
#   "ltr":    it must keep running left to right (call keep_ltr() on it): a time axis, a video, a picture of a screen
#   "none":   nothing in it has a side
PAINTED: dict[str, tuple[str, str]] = {
    "widgets.Pill": ("mirror", "the dot sits before the text: at the right in Arabic"),
    "widgets.Avatar": ("none", "a round picture"),
    "explore.HeatGrid": ("ltr", "a grid of figures read like a table from the left, as the heat map of hours is"),
    "widgets.StatCard": ("mirror", "the status bar runs along the card's starting edge: at the right in Arabic"),
    "widgets.Toggle": ("mirror", "the knob of a switch that is on sits at the end: at the left in Arabic"),
    "widgets.SearchBox": ("mirror", "the magnifier sits at the start of the box, and the text margin with it"),
    "widgets.AreaChart": ("ltr", "a chart over time: time runs left to right in every language"),
    "widgets.Sparkline": ("ltr", "a small chart over time"),
    "widgets.Spinner": ("none", "it turns; it has no side"),
    "replay.Timeline": ("ltr", "the timeline of a live: as a video player, never mirrored"),
    "viewer.VideoSurface": ("ltr", "the video picture"),
    "viewer.Scoreboard": ("ltr", "battle scores, left and right as on TikTok's own screen"),
    "viewer.MatchBoard": ("ltr", "the sides of a battle, as on TikTok's own screen"),
    "viewpanel.Bars": ("ltr", "a bar chart, its bars in order of time or rank from the left"),
    "pages.hosttools.Bars": ("ltr", "bars per hour of the day or day of the week: time order"),
    "pages.insights.Heatmap": ("ltr", "hours of the day across: time order. The day names move to the right edge only if a person asks"),
    "livetools.PollBars": ("mirror", "one line and one bar per option: the bar grows from the start of the line"),
    "livetools.CaptionPreview": ("ltr", "a picture of the video with its captions; the caption text itself follows its own language"),
    "copilot.GoalBar": ("mirror", "a bar that fills from the start"),
    "copilot.Hint": ("none", "centred text"),
    "recstatus.DiskBar": ("mirror", "a bar that fills from the start"),
    "recstatus._MissedRow": ("layout", "a row with a painted background"),
    "capture.SafeOverlay": ("ltr", "a picture of where TikTok's own controls sit on the screen"),
    "phone_preview._Screen": ("ltr", "a drawing of a phone; what is written on it follows the language"),
    # Not widgets with a paintEvent, but they place or paint things by hand all the same:
    "tablelook.RowLook": ("mirror", "the delegate of every table: row buttons, chip, picture and name swap sides inside the cell"),
    "fitbar.FitRow": ("mirror", "a row of buttons placed by hand: it starts from the right, and its menu opens under its own corner"),
    "fitbar.TabStrip": ("mirror", "tabs placed by hand: the first tab is at the right"),
    "pages.library.PostDelegate": ("ltr", "a tile of a post: the picture and its badges stay as they are; the two lines of text start at the start"),
    "replay controls row": ("ltr", "play, back 10 s, forward 10 s, time, speed, volume: in the order of a video player"),
}

LRI, RLI, PDI, LRM = "⁦", "⁧", "⁩", "‎"


def direction(code: str | None = None) -> Qt.LayoutDirection:
    """The layout direction of a language (of the one in use when none is given)."""
    return Qt.RightToLeft if i18n.is_rtl(code) else Qt.LeftToRight


def apply(app: QApplication | None, code: str | None = None) -> Qt.LayoutDirection:
    """Set the whole app to the direction of the language (the one in use when none is given). Call it once
    at start, before the first window is built, and again on every change of language. Widgets marked with
    keep_ltr() are not affected. Returns the direction set."""
    d = direction(code)
    app = app or QApplication.instance()
    if app is not None and app.layoutDirection() != d:
        app.setLayoutDirection(d)
    if app is not None and d == Qt.RightToLeft:
        _install(app)
    return d


# -- what Qt gets wrong by itself in a right-to-left language -----------------------------------------------
# A label takes its direction and its side from the first letter of its text: "TT HostKit في متصفح هاتفك." is
# laid out left to right and sits at the left, and a lone "@nova.demo" or "-6" in a combo box or on a button is
# drawn as "nova.demo@" and "6-". Two helpers put that right for every screen at once, and are only ever
# installed once a right-to-left language is in use (they do nothing to a left-to-right widget):
#   _Style  draws the text of labels, buttons, combo boxes, tabs and headers (QStyle.drawItemText)
#   _Watch  sees to labels that hold rich or selectable text, and keeps clocks in time boxes in order
_AL, _AR, _AH = Qt.AlignLeft.value, Qt.AlignRight.value, Qt.AlignHCenter.value
_FL, _FR, _ABS = Qt.TextForceLeftToRight.value, Qt.TextForceRightToLeft.value, Qt.AlignAbsolute.value


def shown(text: str) -> str:
    """The text as it must be handed to a painter or a table cell on a right-to-left screen: a @username, a
    clock, "-6", "+78%" or an English title keeps its order. For drawing only: it adds marks that cannot be
    seen, so never put the result on the clipboard or in a file. Unchanged when the language is left to right."""
    return i18n.shown(text)


def item_text(flags: int, text: str) -> tuple[int, str]:
    """The flags and the text to draw, for a text that a right-to-left widget draws through its style."""
    flags = int(flags)
    mixed = i18n.has_rtl(text)
    if not mixed:
        lead = len(text) - len(text.lstrip(" "))   # the gap a button leaves before its name stays next to the icon
        if lead:
            text = text[lead:] + " " * lead
    if flags & _FL:
        # A label worked out "left to right" from the first letter and chose the side to match: give it the
        # side its layout asked for, and the direction of the app when the text holds any right-to-left letter.
        if bool(flags & _AL) != bool(flags & _AR) and not flags & _AH:
            flags ^= _AL | _AR
        if not mixed:
            return flags, text
        flags = (flags & ~_FL) | _FR
    return flags, i18n.shown(text)       # a button, a combo box, a tab: the side is right already


ICON_GAP = 3    # pixels: what a left-to-right button shows between its icon and its name


def _has_icon(device) -> bool:
    return isinstance(device, QPushButton) and not device.icon().isNull()


class _Style(QProxyStyle):
    def drawItemText(self, painter, rect, flags, pal, enabled, text, role=QPalette.NoRole):
        dev = painter.device()           # the painter has the direction of the app, the widget has its own
        side = dev.layoutDirection() if isinstance(dev, QWidget) else painter.layoutDirection()
        if text and side == Qt.RightToLeft:
            flags, text = item_text(flags, text)
            if flags & (_AR if flags & _ABS else _AL) and _has_icon(dev):
                rect = rect.adjusted(0, 0, -ICON_GAP, 0)   # Qt leaves no gap between icon and name here

        super().drawItemText(painter, rect, flags, pal, enabled, text, role)


class _Watch(QObject):
    def eventFilter(self, obj, e) -> bool:
        kind = e.type()
        if kind == QEvent.Paint:
            if isinstance(obj, QLabel) and (obj.layoutDirection() == Qt.RightToLeft or obj.property("_rtl_seen")):
                _document_label(obj)
        elif kind == QEvent.Polish:
            if isinstance(obj, QDateTimeEdit):
                if obj.layoutDirection() == Qt.RightToLeft:   # Qt turns "23:00" into "00:23" in such a box
                    fmt = obj.displayFormat()
                    obj.setLayoutDirection(Qt.LeftToRight)
                    obj.setDisplayFormat(fmt)
            elif isinstance(obj, QLineEdit):
                hint = obj.placeholderText()           # "such as -1001234567890" would end in "1001234567890-"
                if hint and obj.layoutDirection() == Qt.RightToLeft and i18n.shown(hint) != hint:
                    obj.setPlaceholderText(i18n.shown(hint))
            elif isinstance(obj, QAbstractItemView):
                _cell_text(obj)
                box = obj.parent()
                if box is not None and box.inherits("QComboBoxPrivateContainer"):
                    # a combo box gives its list a delegate just after the list is polished: seen to once more
                    QTimer.singleShot(0, obj, lambda view=obj: _cell_text(view))
        return False


def _cell_text(view: QAbstractItemView) -> None:
    if view.layoutDirection() != Qt.RightToLeft or type(view.itemDelegate()) is not QStyledItemDelegate:
        return
    box = view.parent()
    in_combo = box is not None and box.inherits("QComboBoxPrivateContainer")
    view.setItemDelegate((_ComboText if in_combo else _CellText)(view))


class _CellText(QStyledItemDelegate):
    """The plain delegate of a list or a table, with the text of each cell kept in order (see shown())."""

    def initStyleOption(self, option, index) -> None:
        super().initStyleOption(option, index)
        option.text = i18n.shown(option.text)


class _ComboText(_CellText):
    """The same for the list of a combo box, whose own delegate also draws the lines between groups."""

    @staticmethod
    def _line(index) -> bool:
        return index.data(Qt.AccessibleDescriptionRole) == "separator"

    def paint(self, painter, option, index) -> None:
        view = option.widget
        if not self._line(index) or view is None:
            super().paint(painter, option, index)
            return
        opt = QStyleOption()
        opt.rect = QRect(option.rect)
        if isinstance(view, QAbstractItemView):
            opt.rect.setWidth(view.viewport().width())
        view.style().drawPrimitive(QStyle.PE_IndicatorToolBarSeparator, opt, painter, view)

    def sizeHint(self, option, index):
        if not self._line(index) or option.widget is None:
            return super().sizeHint(option, index)
        pm = option.widget.style().pixelMetric(QStyle.PM_DefaultFrameWidth, None, option.widget) + 4
        return QSize(pm, pm)


def _document_label(label: QLabel) -> None:
    """A label with rich or selectable text is laid out as a document, which takes direction and side from the
    first letter. With a right-to-left letter anywhere it is told the direction; with none (a @username, a
    path, an English bio) it keeps its own order and is only moved to the side the layout asked for."""
    doc = label.findChild(QTextDocument)
    if doc is None:
        return
    rtl_now = label.layoutDirection() == Qt.RightToLeft   # False: the app went back to a left-to-right language
    mixed = i18n.has_rtl(label.text())
    opt = doc.defaultTextOption()
    want = Qt.RightToLeft if mixed and rtl_now else Qt.LayoutDirectionAuto
    if opt.textDirection() != want:
        opt.setTextDirection(want)
        doc.setDefaultTextOption(opt)
    if rtl_now and not label.property("_rtl_seen"):
        label.setProperty("_rtl_seen", True)
    a = label.alignment()
    moved = bool(label.property("_rtl_side"))
    one_side = bool(a & Qt.AlignLeft) != bool(a & Qt.AlignRight) and not a & Qt.AlignHCenter
    if rtl_now and not mixed and not moved and one_side and not a & Qt.AlignAbsolute:
        label.setProperty("_rtl_side", True)
        label.setAlignment((a ^ (Qt.AlignLeft | Qt.AlignRight)) | Qt.AlignAbsolute)
    elif (mixed or not rtl_now) and moved and one_side:
        label.setProperty("_rtl_side", False)
        label.setAlignment((a ^ (Qt.AlignLeft | Qt.AlignRight)) & ~Qt.AlignAbsolute)


_installed: list = []


def _install(app: QApplication) -> None:
    if _installed and _installed[0] is app:
        return
    sheet = app.styleSheet()
    style = _Style()                     # over the platform's own style; the style sheet goes on top of it
    app.setStyle(style)
    if sheet:
        app.setStyleSheet(sheet)
    watch = _Watch(app)
    app.installEventFilter(watch)
    _installed[:] = [app, style, watch]


def is_rtl(widget: QWidget | None = None) -> bool:
    """Whether this widget (or, with none, the app) is laid out right to left now."""
    if widget is not None:
        return widget.layoutDirection() == Qt.RightToLeft
    app = QApplication.instance()
    return bool(app) and app.layoutDirection() == Qt.RightToLeft


def keep_ltr(widget: QWidget) -> QWidget:
    """Keep this widget left to right in every language: charts, timelines, the video, and boxes that hold
    a username, a link or a path. Its children follow it. Returns the widget."""
    widget.setLayoutDirection(Qt.LeftToRight)
    return widget


def painter(widget: QWidget) -> QPainter:
    """A painter on the widget that lays text out in the widget's own direction. Qt gives every painter the
    direction of the app, also on a widget kept left to right with keep_ltr(): there Qt.AlignLeft then meant
    the right, and a lone "@name" or "-6" was drawn as "name@" and "6-". Use it in every widget of PAINTED
    marked "ltr" that draws text. On such a widget in a right-to-left language each text is still read in its
    own direction: the date "21 نوفمبر" under a chart has its number at the right."""
    ltr = widget.layoutDirection() == Qt.LeftToRight
    p = _OwnDirection(widget) if ltr and i18n.is_rtl() else QPainter(widget)
    p.setLayoutDirection(widget.layoutDirection())
    return p


class _OwnDirection(QPainter):
    def drawText(self, *args):
        super().drawText(*[i18n.own(a) if isinstance(a, str) else a for a in args])


def visual_rect(widget: QWidget, rect: QRect) -> QRect:
    """Where a rectangle worked out for left-to-right belongs in this widget now: the same place, or its
    mirror image when the widget is right to left. For widgets that paint themselves."""
    return QStyle.visualRect(widget.layoutDirection(), widget.rect(), rect)


def align_start(widget: QWidget | None = None) -> Qt.AlignmentFlag:
    """The side text starts from, for a painter (layouts work this out by themselves): right in Arabic.
    The right-to-left answer is absolute: a painter that is itself right to left would otherwise swap it back."""
    return (Qt.AlignRight | Qt.AlignAbsolute) if is_rtl(widget) else Qt.AlignLeft


def align_end(widget: QWidget | None = None) -> Qt.AlignmentFlag:
    return (Qt.AlignLeft | Qt.AlignAbsolute) if is_rtl(widget) else Qt.AlignRight


def icon_name(name: str, rtl: bool | None = None) -> str:
    """The icon to ask for: "chevron-right" (next, open) becomes "chevron-left" in a right-to-left language."""
    rtl = is_rtl() if rtl is None else rtl
    return SWAPPED.get(name, name) if rtl else name


def needs_mirror(name: str, rtl: bool | None = None) -> bool:
    """Whether this icon's picture is drawn mirrored now."""
    rtl = is_rtl() if rtl is None else rtl
    return rtl and name in MIRRORED


def mirrored(pm: QPixmap) -> QPixmap:
    """The same picture, left and right swapped."""
    out = pm.transformed(QTransform().scale(-1, 1))
    out.setDevicePixelRatio(pm.devicePixelRatio())
    return out


def icon(name: str, color: str, size: int = 18, rtl: bool | None = None) -> QIcon:
    """``icons.icon`` with the direction rules applied: the swapped twin, or the mirrored picture."""
    from . import icons
    rtl = is_rtl() if rtl is None else rtl
    name2 = icon_name(name, rtl)
    if not needs_mirror(name2, rtl):
        return icons.icon(name2, color, size)
    ic = QIcon()
    ic.addPixmap(mirrored(icons.pixmap(name2, color, size)))
    return ic


def isolate(text: str) -> str:
    """A piece of left-to-right text (a @username, a link, a path, "12 GB") made safe to put inside a
    right-to-left sentence: its own letters stay in order and it does not reorder what is around it.
    Unchanged when the app is left to right, so it can be used everywhere."""
    return i18n.isolate(text)
