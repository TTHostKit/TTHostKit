"""The language picker: a drop-down of every language, and beside it a button that always reads "English".

The order is the owner's: English, Gujarati, Nepali, a line, then every language by its English name (the
first three again in their place). Each entry shows the language in its own script and its English name.
The button switches the app to English in one click. Its text is the plain word "English" in Latin letters
with a globe, in every language, so that a person who cannot read what is on the screen can still find it.

The setting is ``general.language``: a language code, or "" for "the language of this PC when the app has
it, else English". The main window follows the setting (``MainWindow.apply_language``)."""
from __future__ import annotations

from PySide6.QtCore import QLocale, Qt, QTimer, Signal
from PySide6.QtWidgets import QComboBox, QHBoxLayout, QMenu, QWidget

from .. import i18n, paths
from ..i18n import tr
from . import icons, theme
from .widgets import button

ENGLISH = "English"            # never translated
ENGLISH_TIP = "Switch the app to English"   # never translated either: it is for someone who cannot read the screen
KEY = "general.language"


def system_language() -> str:
    """The language this PC is set to, if the app has it AND it has been translated; English otherwise."""
    try:
        names = list(QLocale.system().uiLanguages()) + [QLocale.system().name()]
    except Exception:  # noqa: BLE001 - no locale at all: English
        names = []
    code = i18n.guess_language(*names)
    return code if i18n.has_translations(code) else i18n.SOURCE


def resolve(settings) -> str:
    """The language to use now: TTHOSTKIT_LANG (tests, screenshots), else the setting, else the PC's."""
    forced = paths.env("LANG")
    if forced:
        return i18n.normalize(forced)
    saved = str(settings.get(KEY) or "").strip()
    return i18n.normalize(saved) if saved else system_language()


def offered() -> list:
    """The picker's entries (``None`` is a line). The testing language shows only when TTHOSTKIT_PSEUDO is
    set or it is the language in use."""
    return i18n.languages(pseudo=bool(paths.env("PSEUDO")) or i18n.language() == i18n.PSEUDO)


def choose(settings, code: str) -> None:
    """Make this the app's language. The main window hears the setting change and redraws itself."""
    settings.set(KEY, i18n.normalize(code))


class LanguagePicker(QWidget):
    """The drop-down and the "English" button. ``picked`` is sent with the code after the setting is saved."""
    picked = Signal(str)

    def __init__(self, settings, parent: QWidget | None = None):
        super().__init__(parent)
        self.settings = settings
        h = QHBoxLayout(self)
        h.setContentsMargins(0, 0, 0, 0)
        h.setSpacing(8)
        self.combo = QComboBox()
        self.combo.setAccessibleName(tr("Language"))
        self.combo.setToolTip(tr("The language of the app. It changes at once."))
        self.combo.setSizeAdjustPolicy(QComboBox.AdjustToContents)
        self.combo.setMaxVisibleItems(16)
        self.combo.setProperty("language_list", True)   # its entries are names of languages: never translated
        for lang in offered():
            if lang is None:
                self.combo.insertSeparator(self.combo.count())
            else:
                self.combo.addItem(lang.label, lang.code)
        self.show_current()
        self.combo.activated.connect(self._picked)
        h.addWidget(self.combo)
        self.english = button(ENGLISH, "globe", "", ENGLISH_TIP)
        self.english.setAccessibleName(ENGLISH)
        self.english.setLayoutDirection(Qt.LeftToRight)
        self.english.clicked.connect(lambda: self._set(i18n.SOURCE))
        h.addWidget(self.english)

    def show_current(self) -> None:
        i = self.combo.findData(i18n.language())      # the first match: the pinned entry for English, Gujarati, Nepali
        self.combo.blockSignals(True)
        self.combo.setCurrentIndex(max(0, i))
        self.combo.blockSignals(False)

    def _picked(self, index: int) -> None:
        code = self.combo.itemData(index)
        if code:
            self._set(code)

    def _set(self, code: str) -> None:
        if i18n.normalize(code) == i18n.language() and str(self.settings.get(KEY) or "") == code:
            return
        self.picked.emit(code)
        settings = self.settings
        # after this click has been dealt with: the change builds the pages again, this picker included
        QTimer.singleShot(0, lambda: choose(settings, code))


def fill_menu(menu: QMenu, settings) -> None:
    """The same list as a menu (the tray): "English" first with the globe, then the rest; the one in use is ticked."""
    t = theme.current()
    now = i18n.language()
    first = True
    for lang in offered():
        if lang is None:
            menu.addSeparator()
            continue
        text = ENGLISH if lang.code == i18n.SOURCE else lang.label
        act = menu.addAction(icons.icon("globe", t.text2, 16), text) if first else menu.addAction(text)
        first = False
        act.setCheckable(True)
        act.setChecked(lang.code == now)
        act.triggered.connect(lambda _c=False, c=lang.code: choose(settings, c))


def menu_title() -> str:
    """"Language" in the language in use, and in English as well when that is another word."""
    here = tr("Language")
    return here if here == "Language" else f"{here} · Language"
