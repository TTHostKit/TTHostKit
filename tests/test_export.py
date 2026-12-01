"""Every list can be exported: the whole list, with numbers a spreadsheet can read."""
from __future__ import annotations

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtCore import QPoint  # noqa: E402
from PySide6.QtWidgets import QApplication, QListWidget, QMenu, QVBoxLayout, QWidget  # noqa: E402

from tiktokwatch.ui import export  # noqa: E402


class Win:
    """The few things export needs from the main window."""

    def __init__(self, folder):
        class DP:
            exports = folder

        class Eng:
            dp = DP

        self.engine, self.toasts, self.revealed = Eng, [], []

    def toast(self, text, tone=""):
        self.toasts.append(text)

    def reveal(self, p):
        self.revealed.append(p)


def app():
    return QApplication.instance() or QApplication([])


def test_paged_table_exports_every_row_with_plain_numbers(tmp_path):
    app()
    from tiktokwatch.ui.pages.insights import fill, make_table
    host = QWidget()
    lay = QVBoxLayout(host)
    t = make_table(["Viewer", "Diamonds", "Share"])
    lay.addWidget(t)
    fill(t, [[f"V{i}", f"{1000 + i:,}", "5%"] for i in range(250)])
    assert t.rowCount() == 100  # only the first page is on show
    heads, rows = export.table_of(t)
    assert heads == ["Viewer", "Diamonds", "Share"] and len(rows) == 250
    assert rows[0] == ["V0", "1000", "5%"] and rows[249][1] == "1249"
    win = Win(tmp_path)
    t.setProperty("exportName", "Top gifters!")
    dest = export.export_view(win, t)
    text = dest.read_text(encoding="utf-8-sig")
    assert dest.name.startswith("top_gifters_") and dest.suffix == ".csv"
    assert text.splitlines()[0] == "Viewer,Diamonds,Share" and len(text.splitlines()) == 251
    assert win.revealed == [dest] and "250" in win.toasts[-1]


def test_fast_ranking_table_exports_all_rows(tmp_path):
    app()
    from tiktokwatch.ui import livetabs as lt
    q = lt.QuickTable(Win(tmp_path), ["#", "Gifter", "Diamonds"], {0: 44, 2: 96})
    q.export_name = "ranking"
    q.set_rows([((i, f"G{i}", f"{i * 1000:,}"), None) for i in range(1, 181)])
    assert q.table.rowCount() == 100
    heads, rows = export.table_of(q.table)
    assert heads == ["#", "Gifter", "Diamonds"] and len(rows) == 180 and rows[1] == ["2", "G2", "2000"]


def test_plain_list_and_empty_list(tmp_path):
    app()
    lw = QListWidget()
    lw.addItems(["one", "two, with a comma"])
    heads, rows = export.table_of(lw)
    assert rows == [["one"], ["two, with a comma"]]
    assert export.to_csv(heads, rows) == 'one\r\n"two, with a comma"\r\n'
    win = Win(tmp_path)
    assert export.export_view(win, QListWidget()) is None and "empty" in win.toasts[-1]
    assert export.copy_view(win, lw) == 2 and QApplication.clipboard().text().splitlines()[0] == "one"


def test_hook_adds_export_to_a_lists_menu_but_not_to_navigation(tmp_path):
    a = app()
    hook = export.ExportHook(a)
    hook.win = Win(tmp_path)
    try:
        lw, nav = QListWidget(), QListWidget()
        nav.setProperty(export.NO_EXPORT, True)
        for view, expect in ((lw, True), (nav, False)):
            m = QMenu(view)
            m.addAction("Open")
            m.popup(QPoint(5, 5))
            a.processEvents()
            texts = [x.text() for x in m.actions()]
            m.close()
            assert ("Export this list (CSV)" in texts) is expect
            assert texts.count("Export this list (CSV)") <= 1
    finally:
        a.removeEventFilter(hook)


def test_sorting_covers_the_whole_list_and_keeps_row_actions_right():
    app()
    from tiktokwatch.ui.pages.insights import fill, make_table, sort_key
    assert sort_key("1,234") < sort_key("4.2K") and sort_key("12%") < sort_key("50%")
    assert sort_key("59:59") < sort_key("1:00:00") and sort_key("$3.50") < sort_key("$20.00")
    assert sort_key("") == sort_key("–") and sort_key("5")[0] < sort_key("abc")[0] < sort_key("")[0]
    host = QWidget()
    lay = QVBoxLayout(host)
    t = make_table(["Viewer", "Diamonds"])
    lay.addWidget(t)
    data = [[f"V{i:03d}", f"{(i * 37) % 251:,}"] for i in range(250)]
    people = [{"id": str(i), "handle": f"v{i}.demo", "nickname": f"V{i}"} for i in range(250)]
    fill(t, data, people=people)
    got = []
    t.on_double(lambda r, _c: got.append(r))
    t._header_clicked(1)  # numbers: biggest first, across all 250 rows, not only the 100 on show
    best = max(range(250), key=lambda i: (i * 37) % 251)
    assert t.item(0, 1).text() == "250" and t.src(0) == best and t.rowCount() == 100
    t.cellDoubleClicked.emit(0, 0)
    assert got == [best]  # the action gets the row in the data, not the row on screen
    t._header_clicked(1)
    assert t.item(0, 1).text() == "0"
    t._header_clicked(1)  # third click: back to the order it was given in
    assert t.item(0, 0).text() == "V000" and t.src(5) == 5
    heads, rows = export.table_of(t)
    assert len(rows) == 250


def test_a_dragged_column_width_is_kept():
    app()
    from tiktokwatch.ui.pages.insights import fill, make_table
    t = make_table(["Viewer", "Diamonds", "Share"])
    t.resize(600, 300)
    fill(t, [["A", "10", "5%"], ["B", "20", "9%"]])
    hh = t.horizontalHeader()
    hh.resizeSection(1, 173)  # as if the user dragged the edge
    fill(t, [["A", "10", "5%"], ["B", "20", "9%"], ["C", "30", "1%"]])
    assert hh.sectionSize(1) == 173
    t.reset_columns()
    assert hh.sectionSize(1) != 173
