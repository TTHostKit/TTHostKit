"""Away from Windows the tests run without a screen, and Qt's built-in browser must be loaded
before the first QApplication (the app itself does the same in app.py). On Windows nothing changes."""
import os
import sys

if sys.platform != "win32":
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    os.environ.setdefault("QTWEBENGINE_CHROMIUM_FLAGS", "--disable-gpu")
    from PySide6.QtCore import QCoreApplication, Qt
    QCoreApplication.setAttribute(Qt.ApplicationAttribute.AA_ShareOpenGLContexts)
    from PySide6 import QtWebEngineWidgets  # noqa: F401


import pytest  # noqa: E402


@pytest.fixture(autouse=True, scope="module")
def _no_windows_left_behind():
    """Destroy every window a test file leaves alive. A hidden window is still restyled by Qt on every
    theme or language switch, so windows left by earlier files made later files many times slower."""
    yield
    try:
        from PySide6.QtCore import QCoreApplication, QEvent
        from PySide6.QtWidgets import QApplication
    except Exception:
        return
    app = QApplication.instance()
    if not isinstance(app, QApplication):
        return
    for w in list(app.topLevelWidgets()):
        try:
            w.close()
            w.deleteLater()
        except RuntimeError:
            pass
    QCoreApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete)
