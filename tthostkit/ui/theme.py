"""Design tokens and the QSS stylesheet for dark and light themes."""
from __future__ import annotations

from dataclasses import dataclass

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QFont, QFontDatabase, QGuiApplication, QPalette


@dataclass(frozen=True)
class Theme:
    name: str
    bg: str
    sidebar: str
    surface: str
    surface2: str
    hover: str
    border: str
    border_strong: str
    text: str
    text2: str
    muted: str
    accent: str
    accent2: str
    accent_soft: str
    on_accent: str
    live: str
    live_soft: str
    success: str
    success_soft: str
    warning: str
    warning_soft: str
    danger: str
    info: str
    chart: str
    chart_fill: str
    shadow: str

    @property
    def dark(self) -> bool:
        return self.name == "dark"


DARK = Theme(
    name="dark", bg="#0E1015", sidebar="#0A0C10", surface="#151821", surface2="#1B1F2A", hover="#222735",
    border="#242938", border_strong="#323848", text="#ECEEF4", text2="#C3C8D4", muted="#7E879B",
    accent="#7C6CFF", accent2="#2DD4F0", accent_soft="#2A2550", on_accent="#FFFFFF",
    live="#FF3D68", live_soft="#3A1622", success="#2BD48A", success_soft="#13301F", warning="#F5B544",
    warning_soft="#33280F", danger="#FF6B3D", info="#5AA9FF", chart="#8B7DFF", chart_fill="#7C6CFF",
    shadow="#000000",
)

LIGHT = Theme(
    name="light", bg="#F4F5F9", sidebar="#FFFFFF", surface="#FFFFFF", surface2="#F7F8FB", hover="#EEF0F6",
    border="#E4E7EE", border_strong="#D3D8E2", text="#121624", text2="#3A4152", muted="#666E80",
    accent="#5B4BF5", accent2="#0FB5D6", accent_soft="#ECEAFF", on_accent="#FFFFFF",
    live="#E8264F", live_soft="#FDE7EC", success="#119E62", success_soft="#E2F6EC", warning="#C98510",
    warning_soft="#FDF2DC", danger="#B8421A", info="#2D7FE0", chart="#5B4BF5", chart_fill="#5B4BF5",
    shadow="#1B2340",
)

_current: Theme = DARK


def current() -> Theme:
    return _current


def system_is_dark() -> bool:
    try:
        return QGuiApplication.styleHints().colorScheme() == Qt.ColorScheme.Dark
    except Exception:
        return True


def resolve(mode: str) -> Theme:
    if mode == "light":
        return LIGHT
    if mode == "dark":
        return DARK
    return DARK if system_is_dark() else LIGHT


_scale = 1.0  # text size, 1.0 normally; presentation mode makes it bigger


def set_scale(scale: float) -> None:
    global _scale
    _scale = max(0.8, min(2.5, float(scale)))


def _scaled(sheet: str) -> str:
    if abs(_scale - 1.0) < 0.01:
        return sheet
    import re
    return re.sub(r"font-size: (\d+)px", lambda m: f"font-size: {round(int(m.group(1)) * _scale)}px", sheet)


# The font that draws a language's own script well, tried before the app's usual font (which stays in the list
# for Latin letters, digits and everything else). Windows names first, then the Mac's. A name the system does
# not have is skipped by Qt, so the list is safe on every system.
SCRIPT_FONTS: dict[str, tuple[str, ...]] = {
    "zh-Hans": ("Microsoft YaHei UI", "PingFang SC"),
    "zh-Hant": ("Microsoft JhengHei UI", "PingFang TC"),
    "ja": ("Yu Gothic UI", "Hiragino Sans"),
    "ko": ("Malgun Gothic", "Apple SD Gothic Neo"),
    "gu": ("Nirmala UI", "Gujarati Sangam MN"),
    "hi": ("Nirmala UI", "Kohinoor Devanagari"),
    "ne": ("Nirmala UI", "Kohinoor Devanagari"),
    "bn": ("Nirmala UI", "Kohinoor Bangla"),
    "ar": ("Segoe UI", "Geeza Pro"),
    "ur": ("Segoe UI", "Geeza Pro"),
    "th": ("Leelawadee UI", "Thonburi"),
}
# Scripts whose letters must come from their own font even where the usual font has a (poorer) glyph: these go
# FIRST. For the others the usual font goes first (its Latin letters and digits look as in English) and the
# script font is the first fallback.
_SCRIPT_FIRST = {"zh-Hans", "zh-Hant", "ja", "ko"}


def font_families(code: str | None = None) -> list[str]:
    """The font families for a language (the one in use when none is given), best first, always ending with
    the app's usual fonts so that nothing is ever without a font."""
    from .. import i18n
    code = i18n.language() if code is None else i18n.normalize(code)
    base = ["Segoe UI Variable Text", "Segoe UI"]
    own = [n for n in SCRIPT_FONTS.get(code, ()) if n not in base]
    return (own + base) if code in _SCRIPT_FIRST else (base + own)


def apply(app, mode: str) -> Theme:
    """Give the app its font, colours and style sheet.

    While Qt restyles, it walks every widget of the app, and that takes seconds and runs a great deal of
    Python on the way. Python's clean-up of things nobody holds any more must not run in the middle of it:
    it deletes the widgets of pages that were thrown away (a change of theme builds the pages anew), and Qt
    then touches a widget that is gone. On a Mac that ended the app, now and then, when leaving presentation
    mode. So the clean-up runs once before, and waits until the restyle is over."""
    import gc
    gc.collect()
    held = gc.isenabled()
    gc.disable()
    try:
        return _apply(app, mode)
    finally:
        if held:
            gc.enable()


def _apply(app, mode: str) -> Theme:
    global _current
    t = resolve(mode)
    _current = t
    f = QFont("Segoe UI Variable Text")
    if not f.exactMatch():
        f = QFont("Segoe UI")
    families = font_families()
    if families[:2] != ["Segoe UI Variable Text", "Segoe UI"] or len(families) > 2:
        have = set(QFontDatabase.families())
        families = [n for n in families if n in have] or [f.family()]
        f.setFamilies(families)       # English keeps exactly the font it always had
    f.setPointSizeF(9.0 * _scale)
    f.setHintingPreference(QFont.PreferNoHinting)
    app.setFont(f)
    pal = QPalette()
    pal.setColor(QPalette.Window, QColor(t.bg))
    pal.setColor(QPalette.Base, QColor(t.surface))
    pal.setColor(QPalette.AlternateBase, QColor(t.surface2))
    pal.setColor(QPalette.Text, QColor(t.text))
    pal.setColor(QPalette.WindowText, QColor(t.text))
    pal.setColor(QPalette.Button, QColor(t.surface2))
    pal.setColor(QPalette.ButtonText, QColor(t.text))
    pal.setColor(QPalette.Highlight, QColor(t.accent))
    pal.setColor(QPalette.HighlightedText, QColor(t.on_accent))
    pal.setColor(QPalette.ToolTipBase, QColor(t.surface2))
    pal.setColor(QPalette.ToolTipText, QColor(t.text))
    pal.setColor(QPalette.PlaceholderText, QColor(t.muted))
    pal.setColor(QPalette.Link, QColor(t.accent))
    app.setPalette(pal)
    app.setStyleSheet(_mirrored(_scaled(qss(t))) + _arrows(t))
    return t


def _mirrored(sheet: str) -> str:
    """The style sheet for a right-to-left language: the few rules that name a side name the other one.
    Unchanged for every other language."""
    from .. import i18n
    if not i18n.is_rtl():
        return sheet
    # Not "text-align: left" and not the padding of a search box: Qt reads both as "the start" and swaps them
    # by itself. Swapping them here as well put the names of the sidebar at the wrong side and the magnifier
    # on top of the words.
    for a, b in (("QMenu::icon { padding-left: 8px; }", "QMenu::icon { padding-right: 8px; }"),
                 ("margin-right: 1px;", "margin-left: 1px;")):
        sheet = sheet.replace(a, b)
    import re
    return re.sub(r"(#Sidebar \{[^}]*?)border-right:", r"\1border-left:", sheet)


def text_align_start() -> str:
    """The value of text-align that means "the start of the line", for the few widgets that set it by hand:
    "left" in every language, because Qt itself reads "left" as "right" in a right-to-left widget."""
    return "left"


def tick_url(color: str) -> str:
    """The file holding a tick in this colour, for a ticked box in a style sheet ("" when it cannot be
    written: the box is then a filled square, as before). A style sheet can only take the tick from a file."""
    try:
        from .. import paths
        from . import icons
        folder = paths.settings_dir() / "ui"
        folder.mkdir(parents=True, exist_ok=True)
        f = folder / f"tick_{color.lstrip('#').lower()}.svg"
        text = icons.svg("check", color, 3.0)
        if not f.exists() or f.read_text(encoding="utf-8") != text:
            f.write_text(text, encoding="utf-8")
        return str(f).replace("\\", "/")
    except OSError:
        return ""


def _arrows(t: Theme) -> str:
    """The small down arrow on every drop-down and menu button, so it is plain that they open.
    (A style sheet can only take the arrow from a file, so it is written beside the settings.)"""
    try:
        from .. import paths
        from . import icons
        folder = paths.settings_dir() / "ui"
        folder.mkdir(parents=True, exist_ok=True)
        f = folder / f"chevron_{t.name}.svg"
        text = icons.svg("chevron-down", t.text2, 2.4)
        if not f.exists() or f.read_text(encoding="utf-8") != text:
            f.write_text(text, encoding="utf-8")
        url = str(f).replace("\\", "/")
        f2 = folder / f"chevron_{t.name}_on.svg"
        text2 = icons.svg("chevron-down", t.on_accent, 2.4)
        if not f2.exists() or f2.read_text(encoding="utf-8") != text2:
            f2.write_text(text2, encoding="utf-8")
        url2 = str(f2).replace("\\", "/")
    except OSError:
        return ""
    tick = tick_url(t.on_accent)
    ticked = 'QCheckBox::indicator:checked { image: url("' + tick + '"); }' if tick else ""
    return ticked + f"""
QComboBox::drop-down {{ subcontrol-origin: padding; subcontrol-position: center right; border: none; width: 22px; }}
QComboBox::down-arrow {{ image: url("{url}"); width: 12px; height: 12px; }}
QPushButton::menu-indicator {{ image: url("{url}"); width: 11px; height: 11px; subcontrol-origin: padding; subcontrol-position: center right; right: 6px; }}
QPushButton[kind="primary"]::menu-indicator {{ image: url("{url2}"); }}
QToolButton::menu-indicator {{ image: url("{url}"); width: 10px; height: 10px; }}
"""


def qss(t: Theme) -> str:
    return f"""
* {{ outline: none; }}
QWidget {{ color: {t.text}; background: transparent; selection-background-color: {t.accent}; selection-color: {t.on_accent}; }}
QMainWindow, #Root {{ background: {t.bg}; }}
QToolTip {{ background: {t.surface2}; color: {t.text}; border: 1px solid {t.border_strong}; border-radius: 6px; padding: 6px 8px; }}

/* ---------- sidebar ---------- */
#Sidebar {{ background: {t.sidebar}; border-right: 1px solid {t.border}; }}
#Sidebar[edge="right"] {{ border-right: none; border-left: 1px solid {t.border}; }}
#Sidebar[edge="left"] {{ border-left: none; border-right: 1px solid {t.border}; }}

/* ---------- the navigation bar over every page: the trail, Back and Forward ---------- */
#NavBar {{ background: transparent; }}
QPushButton[kind="crumb"] {{ background: transparent; border: none; border-radius: 6px; padding: 2px 6px; color: {t.muted}; font-size: 11px; }}
QPushButton[kind="crumb"]:hover {{ background: {t.hover}; color: {t.text}; }}
#NavHere {{ color: {t.text2}; font-weight: 600; padding: 2px 6px; }}
#FocusNote {{ color: {t.accent if not t.dark else "#B9B0FF"}; font-weight: 600; }}
QComboBox#FocusPick[focused="true"] {{ border: 1px solid {t.accent}; background: {t.accent_soft}; }}
#Brand {{ font-size: 14px; font-weight: 600; letter-spacing: 0.2px; }}
#BrandSub {{ color: {t.muted}; font-size: 11px; }}
#NavButton {{ background: transparent; text-align: left; padding: 4px 10px; border: none; border-radius: 7px; color: {t.text2}; font-size: 12px; font-weight: 400; }}
#NavButton:hover {{ background: {t.hover}; color: {t.text}; }}
#NavButton:checked {{ background: {t.accent_soft}; color: {t.text}; }}
#NavButton[chosen="true"] {{ font-weight: 600; }}
#NavBadge {{ background: {t.live}; color: white; border-radius: 9px; padding: 1px 7px; font-size: 11px; font-weight: 700; min-width: 6px; }}
#SideStatus {{ background: {t.surface}; border: 1px solid {t.border}; border-radius: 12px; }}
#SectionLabel {{ color: {t.muted}; font-size: 11px; font-weight: 600; letter-spacing: 0.8px; padding: 6px 12px 2px 12px; }}

/* ---------- typography ---------- */
QLabel[role="title"] {{ font-size: 15px; font-weight: 600; }}
QLabel[role="subtitle"] {{ color: {t.muted}; font-size: 11px; }}
QLabel[role="h2"] {{ font-size: 13px; font-weight: 600; }}
QLabel[role="h3"] {{ font-size: 12px; font-weight: 600; }}
QLabel[role="muted"] {{ color: {t.muted}; }}
QLabel[role="small"] {{ color: {t.muted}; font-size: 11px; }}
QLabel[role="stat"] {{ font-size: 15px; font-weight: 600; }}
QLabel[role="statlabel"] {{ color: {t.muted}; font-size: 11px; font-weight: 400; }}
QLabel[role="mono"] {{ font-family: "Cascadia Mono", Consolas, monospace; }}
QLabel a {{ color: {t.accent}; }}

/* ---------- surfaces ---------- */
#Card, QFrame[card="true"] {{ background: {t.surface}; border: 1px solid {t.border}; border-radius: 11px; }}
QFrame[card="flat"] {{ background: {t.surface2}; border: 1px solid {t.border}; border-radius: 12px; }}
QFrame[sep="true"] {{ background: {t.border}; max-height: 1px; min-height: 1px; border: none; }}
#Pill {{ border-radius: 10px; padding: 2px 9px; font-size: 11px; font-weight: 600; }}

/* ---------- buttons ---------- */
QPushButton {{ background: {t.surface2}; border: 1px solid {t.border_strong}; border-radius: 7px; padding: 3px 9px; font-weight: 500; color: {t.text}; }}
QPushButton:hover {{ background: {t.hover}; }}
/* keyboard focus, always visible (buttons take focus from Tab only, so a mouse click shows no ring: widgets.button) */
QPushButton:focus, QCheckBox:focus, QRadioButton:focus, QToolButton:focus {{ border: 2px solid {t.accent if not t.dark else "#B9B0FF"}; }}
QPushButton:focus {{ padding: 2px 8px; }}
QPushButton:pressed {{ background: {t.border}; }}
QPushButton:disabled {{ color: {t.muted}; background: {t.surface}; border-color: {t.border}; }}
QPushButton[kind="primary"] {{ background: {t.accent}; border: 1px solid {t.accent}; color: {t.on_accent}; }}
QPushButton[kind="primary"]:hover {{ background: {QColor(t.accent).lighter(112).name()}; }}
QPushButton[kind="live"] {{ background: {t.live}; border: 1px solid {t.live}; color: white; }}
QPushButton[kind="live"]:hover {{ background: {QColor(t.live).lighter(110).name()}; }}
QPushButton[kind="danger"] {{ color: {t.danger}; }}
QPushButton[kind="ghost"] {{ background: transparent; border: 1px solid transparent; color: {t.text2}; }}
QPushButton[kind="ghost"]:hover {{ background: {t.hover}; color: {t.text}; }}
QPushButton[kind="ghost"]:checked {{ background: {t.accent_soft}; color: {t.text}; }}
QPushButton[kind="seg"] {{ background: transparent; border: none; border-radius: 6px; padding: 2px 8px; color: {t.text2}; font-weight: 500; }}
QPushButton[kind="seg"]:checked {{ background: {t.surface}; color: {t.text}; border: 1px solid {t.border_strong}; }}
QPushButton[icononly="true"] {{ padding: 4px; min-width: 20px; }}
#Segmented {{ background: {t.surface2}; border: 1px solid {t.border}; border-radius: 9px; }}
QToolButton {{ border: none; border-radius: 8px; padding: 5px; }}
QToolButton:hover {{ background: {t.hover}; }}

/* ---------- inputs ---------- */
QLineEdit, QSpinBox, QDoubleSpinBox, QComboBox, QTimeEdit, QPlainTextEdit, QTextEdit {{
  background: {t.surface2}; border: 1px solid {t.border_strong}; border-radius: 7px; padding: 3px 8px; color: {t.text}; }}
QLineEdit:focus, QSpinBox:focus, QDoubleSpinBox:focus, QComboBox:focus, QTimeEdit:focus, QPlainTextEdit:focus {{ border: 1px solid {t.accent}; }}
QLineEdit[search="true"] {{ padding-left: 30px; border-radius: 9px; }}
QComboBox::drop-down {{ border: none; width: 22px; }}
QComboBox QAbstractItemView {{ background: {t.surface}; border: 1px solid {t.border_strong}; border-radius: 8px; padding: 4px; selection-background-color: {t.accent_soft}; selection-color: {t.text}; }}
QSpinBox::up-button, QSpinBox::down-button, QDoubleSpinBox::up-button, QDoubleSpinBox::down-button, QTimeEdit::up-button, QTimeEdit::down-button {{ width: 0px; border: none; }}
QCheckBox {{ spacing: 8px; }}
QCheckBox::indicator {{ width: 18px; height: 18px; border-radius: 5px; border: 1px solid {t.border_strong}; background: {t.surface2}; }}
QCheckBox::indicator:checked {{ background: {t.accent}; border-color: {t.accent}; }}

/* ---------- lists & tables ---------- */
QListWidget, QListView, QTreeView, QTableView, QTableWidget {{ background: transparent; border: none; }}
QTableView, QTableWidget {{ gridline-color: transparent; }}
QTableView::item, QTableWidget::item {{ padding: 0px 6px; border-bottom: 1px solid {t.border}; }}
QTableView::item:hover, QTableWidget::item:hover {{ background: {t.hover}; }}
QTableView::item:selected, QTableWidget::item:selected {{ background: {t.accent_soft}; color: {t.text}; }}
QHeaderView::section {{ background: transparent; color: {t.muted}; border: none; border-bottom: 1px solid {t.border}; padding: 3px 6px; font-size: 10px; font-weight: 600; text-transform: uppercase; }}
QListWidget::item {{ border-radius: 8px; padding: 1px; }}
QListWidget::item:hover {{ background: {t.hover}; }}
QListWidget::item:selected {{ background: {t.accent_soft}; color: {t.text}; }}

/* ---------- tabs ---------- */
QTabWidget::pane {{ border: none; }}
QTabBar::tab {{ background: transparent; color: {t.muted}; padding: 4px 8px; margin-right: 1px; border: none; border-bottom: 2px solid transparent; font-weight: 500; }}
QTabBar::tab:hover {{ color: {t.text}; }}
QTabBar::tab:selected {{ color: {t.text}; border-bottom: 2px solid {t.accent}; }}

/* ---------- scrollbars ---------- */
QScrollArea {{ border: none; background: transparent; }}
QScrollArea > QWidget > QWidget {{ background: transparent; }}
QScrollBar:vertical {{ background: transparent; width: 10px; margin: 2px; }}
QScrollBar::handle:vertical {{ background: {t.border_strong}; border-radius: 4px; min-height: 30px; }}
QScrollBar::handle:vertical:hover {{ background: {t.muted}; }}
QScrollBar:horizontal {{ background: transparent; height: 10px; margin: 2px; }}
QScrollBar::handle:horizontal {{ background: {t.border_strong}; border-radius: 4px; min-width: 30px; }}
QScrollBar::add-line, QScrollBar::sub-line {{ width: 0; height: 0; }}
QScrollBar::add-page, QScrollBar::sub-page {{ background: transparent; }}

/* ---------- menus ---------- */
QMenu {{ background: {t.surface}; border: 1px solid {t.border_strong}; border-radius: 10px; padding: 6px; }}
QMenu::item {{ padding: 4px 22px 4px 10px; border-radius: 6px; }}
QMenu::item:selected {{ background: {t.hover}; }}
QMenu::item:disabled {{ color: {t.muted}; }}
QMenu::separator {{ height: 1px; background: {t.border}; margin: 5px 8px; }}
QMenu::icon {{ padding-left: 8px; }}
QMenu::indicator {{ width: 14px; height: 14px; left: 6px; }}

QSplitter::handle {{ background: {t.border}; }}
QSlider::groove:horizontal {{ height: 4px; background: {t.border_strong}; border-radius: 2px; }}
QSlider::sub-page:horizontal {{ background: {t.accent}; border-radius: 2px; }}
QSlider::handle:horizontal {{ background: white; border: 2px solid {t.accent}; width: 12px; height: 12px; margin: -6px 0; border-radius: 8px; }}
QProgressBar {{ background: {t.surface2}; border: none; border-radius: 4px; height: 6px; text-align: center; }}
QProgressBar::chunk {{ background: {t.accent}; border-radius: 4px; }}
QDialog {{ background: {t.bg}; }}
"""
