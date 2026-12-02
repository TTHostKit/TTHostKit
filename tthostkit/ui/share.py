"""Share cards, animated cards, captions and the end-of-live pack: made from a live's data,
saved beside the screenshots, shown in a preview, with the caption put on the clipboard."""
from __future__ import annotations

import logging
import time
from pathlib import Path

from PySide6.QtCore import QMimeData, QObject, Qt, Signal
from PySide6.QtGui import QGuiApplication, QImage, QKeySequence, QPixmap, QShortcut
from PySide6.QtWidgets import (QCheckBox, QDialog, QHBoxLayout, QLabel, QPlainTextEdit, QStackedWidget, QTextBrowser, QVBoxLayout,
                               QWidget)

from .. import APP_NAME, analytics, capture, cards, paths
from . import cards as draw
from . import theme
from .widgets import Card
from ..i18n import tr, ntr, N_

log = logging.getLogger(__name__)

# Marked for translation here; whoever shows a name calls tr() on it.
CARD_NAMES = [("gifters", N_("Top gifters card")), ("battle", N_("Battle result card")), ("recap", N_("Live recap card")),
              ("milestone", N_("Milestone card"))]
VIDEO_NAMES = [("race", N_("Leaderboard race")), ("countup", N_("Diamond count-up")), ("battle", N_("Battle score replay"))]


def brand_for(win, acc: dict | None) -> dict:
    a = dict(acc) if acc else {}
    return cards.brand(a, lambda k: win.engine.acc_get(a, k) if a else win.settings.get(k))


def size_of(win) -> str:
    s = str(win.settings.get("capture.size") or "9x16")
    return s if s in cards.SIZES else "9x16"


def folder_for(win, acc: dict | None) -> Path:
    from .capture import screenshots_root
    return screenshots_root(win) / capture.folder_name((acc or {}).get("handle"))


def copy_with_caption(image: QImage | None, text: str) -> None:
    """Put the picture and its caption on the clipboard together: paste into an editor for the
    picture, into a text box for the caption."""
    mime = QMimeData()
    if image is not None and not image.isNull():
        mime.setImageData(image)
    if text:
        mime.setText(text)
    QGuiApplication.clipboard().setMimeData(mime)


# -- the data for one live ----------------------------------------------------------------------
class LiveData:
    """Everything the cards of one live are made from."""

    def __init__(self, win, acc: dict, b: dict, a: dict, events: list[dict]):
        self.win, self.acc, self.b, self.events = win, dict(acc), b, events
        rate = win.engine.money(acc)[0]
        self.summary = analytics.live_summary({"start": b["start"], "end": a["end"], "key": b.get("key") or "",
                                               "events": events, "a": a}, rate)
        self.brand = brand_for(win, acc)
        self.when = b["start"]
        self.host = self.acc.get("nickname") or self.acc.get("handle") or tr("Host")  # i18n: the person whose live it is, when no name is known
        self._links: dict[str, str] | None = None  # viewer id -> TikTok's link to their picture, newest seen

    def links(self) -> dict[str, str]:
        """TikTok's link to each viewer's picture, as this live's chat log has it. The events held in memory
        leave those links out (they are most of a log's size), so the log is read for them here, once, and
        only when a card needs a picture that has not been saved yet."""
        if self._links is None:
            from .. import insights as ins
            logs = self.b.get("logs") or []
            self._links = {}
            for e in (ins.load_events(logs) if logs else self.events):
                u = e.get("user") if isinstance(e.get("user"), dict) else None
                if u and u.get("id") and u.get("avatar"):
                    self._links[str(u["id"])] = str(u["avatar"])
        return self._links

    def pic(self, user_id: str) -> str:
        """The saved picture of a viewer, or '' when there is none."""
        p = self.win.engine.dp.viewer_pic(user_id) if user_id else None
        return str(p) if p is not None and p.exists() else ""

    def with_pics(self, people: list[dict]) -> None:
        """Give each of these people (dicts with an id) their picture, fetching the missing ones now."""
        missing = [r for r in people if r.get("id") and not self.pic(str(r["id"]))]
        want = [{"id": r.get("id"), "avatar": self.links().get(str(r.get("id") or ""))
                 or (self.win.db.one("SELECT avatar FROM users_cache WHERE user_id=?", (str(r.get("id")),)) or {"avatar": ""})["avatar"]}
                for r in missing]
        if want:
            self.win.engine.fetch_viewer_pics(want)
        for r in people:
            r["avatar_path"] = self.pic(str(r.get("id") or ""))

    def card(self, kind: str) -> dict | None:
        s = self.summary
        if kind == "gifters":
            c = cards.gifters_card(s, self.when)
            if c:
                self.with_pics(c["rows"])
            return c
        if kind == "recap":
            c = cards.recap_card(s, self.when)
            if s["gifters"]:
                top = [{"id": s["gifters"][0]["id"]}]
                self.with_pics(top)
                c["sub_avatar"] = top[0]["avatar_path"]
            return c
        if kind == "battle":
            done = [x for x in s["battles"] if x.get("result")]
            best = max(done or s["battles"], key=lambda x: (x.get("mine") or 0) + (x.get("theirs") or 0), default=None)
            c = cards.battle_card(best, self.host, self.when) if best else None
            mine = next((x for x in best["sides"] if x.get("mine")), {}) if best else {}
            if c and mine.get("top"):
                top = [{"id": mine["top"][0].get("id")}]
                self.with_pics(top)
                c["sub_avatar"] = top[0]["avatar_path"]
            return c
        if kind == "milestone":
            from .. import hostdata
            hist = [(r["ts"], r["followers"]) for r in self.win.db.history(self.acc["id"]) if r["followers"]]
            peaks = []
            for g in reversed(hostdata.grouped(self.win.db, self.acc["id"])[:200]):
                if g["start"] <= self.b["start"]:
                    pa, _ev = hostdata.load_broadcast(g)
                    peaks.append((g["start"], pa.get("peak_viewers") or g.get("peak_viewers") or 0))
            return cards.milestone_card(hist, peaks)
        return None

    def why_not(self, kind: str) -> str:
        return {"gifters": tr("No gifts were saved for this live."), "battle": tr("No battle was saved for this live."),
                "milestone": tr("No follower milestone or viewer record to show yet."),
                "race": tr("No gifts were saved for this live."), "countup": tr("No gifts were saved for this live.")}.get(kind, tr("Nothing to show."))

    # animated: (card, frame function, seconds)
    def animation(self, kind: str, size: str):
        br = self.brand
        if kind == "race":
            base = self.card("gifters")
            if base is None:
                return None
            gifts, names = [], {}
            for e in self.events:
                if e.get("t") == "gift" and isinstance(e.get("ts"), (int, float)):
                    u = e.get("user") or {}
                    k = str(u.get("id") or u.get("handle") or u.get("nickname") or "?")
                    names[k] = (u.get("nickname") or "").strip() or ("@" + u["handle"] if u.get("handle") else tr("A viewer"))
                    gifts.append((e["ts"], k, int(e.get("diamonds") or 0)))
            gifts.sort()
            pics = {k: self.pic(k) for k in names}
            live_card = dict(base, title=tr("The race to the top"), kicker=tr("TOP GIFTERS"))
            return base, (lambda p: draw.render(base if p >= 0.999 else live_card, br, size, p,
                                                race=None if p >= 0.999 else [dict(r, avatar_path=pics.get(r["key"], "")) for r in cards.race_at(gifts, names, p)])), 9.0
        if kind == "countup":
            total = self.summary["totals"]["diamonds"]
            if not total:
                return None
            g = self.summary["gifters"]
            c = {"kind": "milestone", "kicker": tr("LIVE RECAP"), "title": tr("What a live!"), "value": int(total), "unit": tr("diamonds"),  # i18n: under the big number on a card
                 "sub": ntr("from {n} gifter", "from {n} gifters", len(g)), "date": cards._date(self.when)}
            return c, (lambda p: draw.render(c, br, size, p)), 6.0
        if kind == "battle":
            c = self.card("battle")
            if c is None:
                return None
            running = dict(c, title=tr("The battle"), sub="")
            return c, (lambda p: draw.render(c if p >= 0.76 else running, br, size, p)), 8.0
        return None


class _Bridge(QObject):
    done = Signal(str, str, object)  # path, error, what to do next on the screen's thread


def card_path(win, acc: dict | None, what: str, ext: str = "png") -> Path:
    from .capture import screenshots_root
    return capture.shot_path(screenshots_root(win), (acc or {}).get("handle"), what=what, ext=ext)


def make_card(win, data: LiveData, kind: str, show: bool = True, folder: Path | None = None) -> Path | None:
    """Draw one card, save it, and put it and its caption on the clipboard."""
    card = data.card(kind)
    if card is None:
        if show:
            win.toast(data.why_not(kind))
        return None
    size = size_of(win)
    img = draw.render(card, data.brand, size)
    dest = (folder / f"{kind}_card_{size}.png") if folder else card_path(win, data.acc, f"card_{kind}_{size}")
    dest.parent.mkdir(parents=True, exist_ok=True)
    if not img.save(str(dest), "PNG"):
        win.toast(tr("The card could not be saved"), "danger")
        return None
    text = cards.caption(card, data.brand)
    if show:
        copy_with_caption(img, text)
        win.last_capture = dest
        win.toast(tr("Card saved · picture and caption copied · {folder}/{file}", folder=dest.parent.name, file=dest.name), "success")
        Preview.open(win, dest, text, card, data.brand, size)
    return dest


def make_video(win, data: LiveData, kind: str, on_done=None, folder: Path | None = None) -> bool:
    """Render an animated card to MP4 off the screen's thread."""
    size = size_of(win)
    anim = data.animation(kind, size)
    if anim is None:
        if on_done is None:
            win.toast(data.why_not(kind))
        return False
    ffmpeg = paths.find_ffmpeg(win.settings.get("live.ffmpeg_path"))
    from .capture import ffmpeg_ready
    if not ffmpeg_ready(ffmpeg):
        win.toast(tr("Animated cards need ffmpeg. See About for how to get it."), "danger")
        return False
    card, frame_at, seconds = anim
    dest = (folder / f"{kind}_animated_{size}.mp4") if folder else card_path(win, data.acc, f"animated_{kind}_{size}", "mp4")
    text = cards.caption(card, data.brand)
    bridge = _Bridge(win)
    keep = getattr(win, "_bridges", [])
    keep.append(bridge)
    win._bridges = keep

    def finished(path: str, err: str, _x=None) -> None:
        if bridge in keep:
            keep.remove(bridge)
        if on_done is not None:
            on_done(path, err)
            return
        if err or not path:
            win.toast(tr("The animated card could not be made: {reason}", reason=err or tr("unknown reason")), "danger")
            return
        copy_with_caption(None, text)
        win.last_capture = Path(path)
        win.toast(tr("Animated card saved · caption copied · {name}", name=Path(path).name), "success")
        Preview.open(win, Path(path), text, card, data.brand, size)

    bridge.done.connect(finished)
    if on_done is None:
        win.toast(tr("Making the animated card - about half a minute"))
    draw.render_video(ffmpeg, dest, frame_at, size, seconds, 30, lambda p, e: bridge.done.emit(p, e, None))
    return True


def make_pack(win, data: LiveData, reel_btn_hook=None) -> Path:
    """The end-of-live pack: one folder with the recap card, the top gifters card, the caption
    text and (when the live was recorded) the highlight reel."""
    from .. import hostjobs
    stamp = time.strftime("%Y-%m-%d_%H-%M", time.localtime(data.when))
    folder = folder_for(win, data.acc) / f"pack_{stamp}"
    folder.mkdir(parents=True, exist_ok=True)
    made, missing = [], []
    for kind in ("recap", "gifters"):
        p = make_card(win, data, kind, show=False, folder=folder)
        (made if p else missing).append({"recap": tr("recap card"), "gifters": tr("top gifters card")}[kind])
    lines = []
    for kind in ("recap", "gifters", "battle"):
        c = data.card(kind)
        if c:
            lines.append(f"--- {tr(dict(CARD_NAMES)[kind])} ---\n{cards.caption(c, data.brand)}")
    (folder / "captions.txt").write_text("\n\n\n".join(lines) + "\n", encoding="utf-8")
    made.append(tr("captions"))  # i18n: one of the things in the pack: the file of caption texts
    bridge = _Bridge(win)
    keep = getattr(win, "_bridges", [])
    keep.append(bridge)
    win._bridges = keep

    def finish(path: str, msg: str, _x=None) -> None:
        if bridge in keep:
            keep.remove(bridge)
        if path:
            try:
                dest = folder / ("highlight_reel" + Path(path).suffix)
                Path(path).replace(dest)
                made.append(tr("highlight reel"))
            except OSError as e:
                missing.append(tr("highlight reel ({reason})", reason=e))
        else:
            missing.append(tr("highlight reel ({reason})", reason=msg or tr("this live was not recorded")))
        # i18n: {made} and {missing} are lists of what is in the pack: "recap card, top gifters card, captions"
        text = (tr("Pack ready: {made}. Not included: {missing}.", made=", ".join(made), missing="; ".join(missing)) if missing
                else tr("Pack ready: {made}.", made=", ".join(made)))
        win.toast(text, "success" if not missing else "neutral")
        win.open_path(folder)

    bridge.done.connect(finish)

    def reel_done(fut) -> None:
        try:
            path, msg = fut.result()
        except Exception as e:  # noqa: BLE001 - the worker thread must never raise into Qt
            path, msg = "", str(e)
        bridge.done.emit(path, msg, None)

    win.toast(tr("Making the end-of-live pack - the highlight reel can take a minute"))
    win.engine.submit(hostjobs.make_reel(win.engine, data.b)).add_done_callback(reel_done)
    return folder


# -- preview ------------------------------------------------------------------------------------
class Preview(QWidget):
    """What was just made, at a size that fits the screen, with the TikTok safe-zone guide to
    check it against. The guide is only ever drawn here; it is not in the saved file."""

    @staticmethod
    def open(win, path: Path, caption: str, card: dict, br: dict, size: str) -> "Preview":
        w = Preview(win, path, caption, card, br, size)
        keep = getattr(win, "_previews", [])
        keep.append(w)
        win._previews = keep
        w.destroyed.connect(lambda *_: keep.remove(w) if w in keep else None)
        w.show()
        w.raise_()
        return w

    def __init__(self, win, path: Path, caption: str, card: dict, br: dict, size: str):
        super().__init__(None, Qt.Window)
        self.win, self.path, self.caption, self.card, self.br, self.size = win, Path(path), caption, card, br, size
        self.setAttribute(Qt.WA_DeleteOnClose, True)
        self.setObjectName("Root")
        t = theme.current()
        self.setStyleSheet(f"QWidget#Root {{ background: {t.bg}; }}")
        self.setWindowTitle(f"{self.path.name} - {APP_NAME}")
        from .widgets import button, label
        v = QVBoxLayout(self)
        v.setContentsMargins(14, 12, 14, 12)
        v.setSpacing(8)
        self.pic = QLabel()
        self.pic.setAlignment(Qt.AlignCenter)
        v.addWidget(self.pic, 1)
        video = self.path.suffix.lower() == ".mp4"
        where = {"folder": self.path.parent.name, "file": self.path.name}
        v.addWidget(label(tr("Animated card (the finished frame is shown). Saved as {folder}/{file}", **where) if video
                          else tr("Saved as {folder}/{file}", **where), "small", wrap=True))
        cap = label(caption, "", wrap=True, sel=True)
        cap.setTextFormat(Qt.PlainText)
        v.addWidget(cap)
        row = QHBoxLayout()
        row.setSpacing(6)
        self.guide = QCheckBox(tr("TikTok safe zones"))
        self.guide.setToolTip(tr("Shows where TikTok's own buttons and caption sit. A guide for checking only: it is never in the saved file."))
        self.guide.setChecked(bool(win.settings.get("capture.safe_zone")))
        self.guide.setVisible(size == "9x16")
        self.guide.toggled.connect(self._draw)
        row.addWidget(self.guide)
        row.addStretch(1)
        if video:
            b = button(tr("Play"), "play", "", tr("Open the video in your player"))
            b.clicked.connect(lambda: win.open_path(self.path))
            row.addWidget(b)
        else:
            b = button(tr("Copy picture"), "copy", "", tr("Copy the picture and the caption"))
            b.clicked.connect(lambda: (copy_with_caption(QImage(str(self.path)), self.caption), win.toast(tr("Picture and caption copied"))))
            row.addWidget(b)
        b2 = button(tr("Copy caption"), "message", "", tr("Copy the drafted caption"))
        b2.clicked.connect(lambda: (QGuiApplication.clipboard().setText(self.caption), win.toast(tr("Caption copied"))))
        row.addWidget(b2)
        b3 = button(tr("Show in folder"), "folder-open", "", tr("Open the folder this was saved in"))
        b3.clicked.connect(lambda: win.reveal(self.path))
        row.addWidget(b3)
        v.addLayout(row)
        w, h = cards.SIZES[size]
        scr = (self.screen() or QGuiApplication.primaryScreen()).availableGeometry()
        ph = min(h, int(scr.height() * 0.62))
        pw = int(ph * w / h)
        if pw > scr.width() * 0.6:
            pw = int(scr.width() * 0.6)
            ph = int(pw * h / w)
        self._pw, self._ph = pw, ph
        self.pic.setMinimumSize(pw, ph)
        self._draw()
        self.adjustSize()
        QShortcut(QKeySequence("Esc"), self, activated=self.close)

    def _draw(self) -> None:
        img = draw.render(self.card, self.br, self.size, guide=self.guide.isChecked() and self.size == "9x16")
        dpr = self.devicePixelRatioF()
        pm = QPixmap.fromImage(img.scaled(int(self._pw * dpr), int(self._ph * dpr), Qt.KeepAspectRatio, Qt.SmoothTransformation))
        pm.setDevicePixelRatio(dpr)
        self.pic.setPixmap(pm)


# -- the report of a live, to send to the host ----------------------------------------------------
class ReportDialog(QDialog):
    """The report of one live (report.build): a look at it, then Save, Copy text, Open in browser or a
    summary card. Building reads chat logs, so it is done off the screen's thread."""
    _built = Signal(object, str)

    def __init__(self, win, acc: dict | None, b: dict):
        super().__init__(win)
        from .widgets import FlowLayout, Segmented, button, fit_to_screen, label
        self.win, self.b = win, dict(b)
        self.acc = dict(acc) if acc else (win.db.account(b["account_id"]) if b.get("account_id") is not None
                                          else (win.db.account(handle=b["handle"]) if b.get("handle") else None))
        self.res: dict | None = None
        self.loaded: tuple[dict, list[dict]] | None = None
        self.setWindowTitle(tr("Report of this live - {app_name}", app_name=APP_NAME))
        fit_to_screen(self, 860, 720, 520, 420)
        v = QVBoxLayout(self)
        v.setContentsMargins(16, 14, 16, 14)
        v.setSpacing(10)
        self.head = label(tr("Report of this live"), "h2")
        self.head.setTextFormat(Qt.PlainText)
        self.head.setWordWrap(True)
        v.addWidget(self.head)
        v.addWidget(label(tr("A page to send to the host: the recap, who to thank, the best moments, what to repeat and how the live "
                          "compared with the usual. It opens in any browser and prints to PDF from there."), "small", wrap=True))
        self.kind = Segmented([("page", tr("Page")), ("text", tr("Text for a chat app"))], "page")
        self.kind.setAccessibleName(tr("Show the page or the text"))
        self.kind.setToolTip(tr("Page: what the saved file looks like. Text: the same report as plain text, for pasting into a chat app."))
        self.kind.changed.connect(self._show)
        v.addWidget(self.kind, 0, Qt.AlignLeft)
        self.stack = QStackedWidget()
        self.page = QTextBrowser()
        self.page.setOpenLinks(False)
        self.page.setAccessibleName(tr("The report as a page"))
        # the saved page is always light, whatever the app's theme: this is a look at the paper, not part of the app
        self.page.setStyleSheet("QTextBrowser { background: #ffffff; color: #1b1d24; padding: 6px; }")
        self.text = QPlainTextEdit()
        self.text.setReadOnly(True)
        self.text.setAccessibleName(tr("The report as text"))
        self.wait = label(tr("Making the report…"), "muted", wrap=True)
        self.wait.setAlignment(Qt.AlignCenter)
        self.wait.setTextFormat(Qt.PlainText)
        for w in (self.wait, self.page, self.text):
            self.stack.addWidget(w)
        v.addWidget(self.stack, 1)
        row = FlowLayout(spacing=8)
        self.save_btn = button(tr("Save HTML"), "download", "primary", tr("Save the report as one web page file, ready to send"))
        self.save_btn.clicked.connect(self._save)
        self.copy_btn = button(tr("Copy text"), "copy", "", tr("Copy the report as plain text, to paste into a chat app"))
        self.copy_btn.clicked.connect(self._copy)
        self.open_btn = button(tr("Open in browser"), "external-link", "", tr("Save the report in Exports and open it in your browser. Print it there to make a PDF."))
        self.open_btn.clicked.connect(self._open)
        self.card_btn = button(tr("Summary card"), "image", "", tr("Make the recap card of this live as a picture (PNG), in the size chosen under Settings, Capture"))
        self.card_btn.clicked.connect(self._card)
        close = button(tr("Close"), "x", "ghost", tr("Close this window"))
        close.clicked.connect(self.reject)
        self.acts = (self.save_btn, self.copy_btn, self.open_btn, self.card_btn)
        for w in self.acts + (close,):
            w.setAccessibleName(w.text())
            row.addWidget(w)
            if w is not close:
                w.setEnabled(False)
        v.addLayout(row)
        self._built.connect(self._ready)
        db, dp, settings, bb = win.db, win.engine.dp, win.settings, self.b

        def work() -> None:
            res, err = None, ""
            try:
                from .. import hostdata, report
                a, ev = hostdata.load_broadcast(bb)
                res = (report.build(db, dp, settings, dict(bb, a=a, events=ev)), a, ev)
            except Exception as e:  # noqa: BLE001 - said in the window
                log.exception("report of a live")
                err = str(e) or type(e).__name__
            try:
                self._built.emit(res, err)
            except RuntimeError:
                pass  # the window was closed meanwhile
        import threading
        threading.Thread(target=work, name="live-report", daemon=True).start()

    def _ready(self, res, err: str) -> None:
        if res is None:
            self.wait.setText(tr("The report could not be made: {reason}", reason=err))
            return
        self.res, a, ev = res
        self.loaded = (a, ev)
        self.head.setText(self.res["title"])
        # The preview draws the page in the app's own fonts for the language in use (the page names a Latin font,
        # and the font Windows then falls back to for Gujarati or Devanagari is wider and taller than the rest
        # of the app's, which made one tile's value push its label down). The saved file is not changed.
        from . import theme
        fams = ", ".join(f'"{n}"' for n in theme.font_families())
        self.page.setHtml(self.res["html"].replace("</head>", f"<style>body, p, td, th, li, div, h1, h2, h3 {{ font-family: {fams}; }}</style></head>", 1))
        self.text.setPlainText(self.res["text"])
        for w in self.acts:
            w.setEnabled(True)
        self.card_btn.setEnabled(self.acc is not None)
        self._show(self.kind.value())

    def _show(self, key: str) -> None:
        if self.res is not None:
            self.stack.setCurrentWidget(self.text if key == "text" else self.page)

    def _save(self) -> None:
        from PySide6.QtWidgets import QFileDialog

        from .. import report
        from ..recorder import safe_name
        folder = Path(self.win.engine.dp.exports) / safe_name(self.res.get("handle") or "live")
        folder.mkdir(parents=True, exist_ok=True)
        name, _f = QFileDialog.getSaveFileName(self, tr("Save the report"), str(folder / (report.file_stem(self.res.get("handle") or "", self.res.get("start") or 0) + ".html")),
                                               tr("Web page (*.html)"))
        if not name:
            return
        try:
            Path(name).write_text(self.res["html"], encoding="utf-8")
        except OSError as e:
            self.win.toast(tr("The report could not be saved: {e}", e=e), "danger")
            return
        self.win.toast(tr("Report saved as {name}", name=Path(name).name), "success")
        self.win.reveal(Path(name))

    def _copy(self) -> None:
        QGuiApplication.clipboard().setText(self.res["text"])
        self.win.toast(tr("Report copied as text"))

    def _open(self) -> None:
        from .. import report
        try:
            page = report.save(self.win.engine.dp, self.res)
        except OSError as e:
            self.win.toast(tr("The report could not be saved: {e}", e=e), "danger")
            return
        self.win.open_path(page)

    def _card(self) -> None:
        if self.acc is None or self.loaded is None:
            return
        a, ev = self.loaded
        make_card(self.win, LiveData(self.win, self.acc, self.b, a, ev), "recap")


def open_report(win, acc: dict | None, b: dict | None) -> None:
    """Open the report of one past live (a hostdata.grouped row). Says so when there is no live to report on."""
    if not b:
        win.toast(tr("Choose a past live first"))
        return
    if b.get("open"):
        win.toast(tr("This live is still on. The report can be made when it has ended."))
        return
    d = ReportDialog(win, acc, b)
    keep = getattr(win, "_report_dialogs", [])
    keep.append(d)
    win._report_dialogs = keep
    d.finished.connect(lambda *_: keep.remove(d) if d in keep else None)
    d.show()


def report_button(win, acc: dict | None, b: dict):
    """The "Report" button for a past live: opens the report to look at, save, copy or open in a browser."""
    from .widgets import button
    btn = button(tr("Report"), "send", "", tr("A report of this live to send to the host: recap, who to thank, best moments and what to repeat"))
    btn.setAccessibleName(tr("Report of this live"))
    btn.clicked.connect(lambda: open_report(win, acc, b))
    return btn


# -- alerts for a team: Discord and Telegram --------------------------------------------------------
class TeamAlerts(Card):
    """The two team channels on the Notifications page: on or off, the key each needs, and a test button.
    The keys are typed as passwords, saved where the ntfy token is saved, and never shown in the log."""
    _tested = Signal(str, str, str)   # channel, text, tone
    _moved = Signal(object)           # settings changed somewhere (maybe on another thread)

    def __init__(self, win):
        super().__init__()
        from PySide6.QtWidgets import QGridLayout, QLineEdit

        from .widgets import CardHeader, Toggle, button, label
        self.win, self.settings = win, win.settings
        self.add(CardHeader(tr("Alerts for a team"), "users", tr("Send the alerts you choose to a Discord channel or a Telegram chat")))
        self.add(label(tr("Everyone in that channel or chat can read these alerts, and Discord or Telegram receives their text: the account, "
                       "what happened and, for some alerts, a viewer's name or words. Choose which alerts go there in the Events table below "
                       "(under Advanced)."), "small", wrap=True))
        g = QGridLayout()
        g.setHorizontalSpacing(10)
        g.setVerticalSpacing(6)
        g.setColumnStretch(1, 1)
        self.toggles: dict[str, Toggle] = {}
        self.edits: dict[str, QLineEdit] = {}
        self.tests: dict[str, object] = {}
        self.notes: dict[str, object] = {}

        def edit(key: str, name: str, hint: str, tip: str, secret: bool) -> QLineEdit:
            e = QLineEdit(str(self.settings.get(key) or ""))
            if secret:
                e.setEchoMode(QLineEdit.Password)
            e.setPlaceholderText(hint)
            e.setAccessibleName(name)
            e.setToolTip(tip)
            e.setMinimumWidth(110)
            e.editingFinished.connect(lambda k=key, w=e: self._typed(k, w))
            self.edits[key] = e
            return e

        def block(r: int, channel: str, name: str, fields: list, how: str) -> None:
            tg = Toggle(bool(self.settings.get(f"notify.{channel}_enabled")))
            tg.setAccessibleName(tr("{name} alerts for a team", name=name))
            tg.setToolTip(tr("Send the alerts ticked for {name} in the Events table to your team's {name}", name=name))
            tg.toggled.connect(lambda on, c=channel: self.settings.set(f"notify.{c}_enabled", bool(on)))
            self.toggles[channel] = tg
            head = QHBoxLayout()
            head.setSpacing(8)
            head.addWidget(tg)
            nm = label(name, "h3")
            nm.setMinimumWidth(70)
            head.addWidget(nm)
            g.addLayout(head, r, 0)
            box = QHBoxLayout()
            box.setSpacing(6)
            for i, w in enumerate(fields):
                box.addWidget(w, 3 if i == 0 else 2)
            g.addLayout(box, r, 1)
            t = button(tr("Send a test message"), "send", "", tr("Send one test message to your team's {name} now, with what is typed here", name=name))
            t.setAccessibleName(tr("Send a test message to {name}", name=name))
            t.clicked.connect(lambda _c=False, c=channel: self._test(c))
            self.tests[channel] = t
            g.addWidget(t, r, 2)
            note = label(how, "small", wrap=True)
            note.setTextFormat(Qt.PlainText)
            self.notes[channel] = (note, how)
            g.addWidget(note, r + 1, 1, 1, 2)

        block(0, "discord", "Discord",
              [edit("notify.discord_webhook", tr("Discord webhook link"), "https://discord.com/api/webhooks/…",
                    tr("The webhook link of the channel. Keep it private: anyone who has it can post in that channel."), True)],
              tr("In Discord: the channel's settings, Integrations, Webhooks, New Webhook, Copy Webhook URL. Paste it here."))
        block(2, "telegram", "Telegram",
              [edit("notify.telegram_token", tr("Telegram bot token"), tr("Bot token from BotFather"),
                    tr("The token BotFather gave you for your own bot. Keep it private: anyone who has it can send as the bot."), True),
               edit("notify.telegram_chat", tr("Telegram chat ID"), tr("Chat ID, e.g. -1001234567890"),
                    tr("The number of the chat or group the bot posts in (a group's starts with -), or a public @channelname."), False)],
              tr("In Telegram: talk to @BotFather to make a bot, add the bot to your group, and paste its token and the group's chat ID here."))
        self.add(g)
        self._tested.connect(self._test_done)
        self._moved.connect(self._follow)
        self.settings.on_change(self._on_settings)
        self.destroyed.connect(lambda *_a, s=self.settings, cb=self._on_settings: s.off_change(cb))

    def _on_settings(self, keys) -> None:
        try:
            self._moved.emit(set(keys))
        except RuntimeError:
            pass  # the page was rebuilt

    def _follow(self, keys) -> None:
        """A value changed somewhere else (the rows under Advanced, an import): show it, unless it is being typed in here."""
        try:
            for c, tg in self.toggles.items():
                if f"notify.{c}_enabled" in keys and tg.isChecked() != bool(self.settings.get(f"notify.{c}_enabled")):
                    tg.blockSignals(True)
                    tg.setChecked(bool(self.settings.get(f"notify.{c}_enabled")))
                    tg.blockSignals(False)
            for k, e in self.edits.items():
                if k in keys and not e.hasFocus():
                    e.setText(str(self.settings.get(k) or ""))
        except RuntimeError:
            pass

    def _typed(self, key: str, e) -> None:
        self.settings.set(key, e.text().strip())
        channel = "discord" if "discord" in key else "telegram"
        self._check(channel)

    def _check(self, channel: str) -> bool:
        """Say what is wrong with what is typed (never repeating it), or put the how-to line back."""
        from .. import notifier
        note, how = self.notes[channel]
        try:
            if channel == "discord":
                if self.settings.get("notify.discord_webhook"):
                    notifier.discord_request(self.settings.get("notify.discord_webhook"))
            elif self.settings.get("notify.telegram_token") or self.settings.get("notify.telegram_chat"):
                notifier.telegram_request(self.settings.get("notify.telegram_token"), self.settings.get("notify.telegram_chat"))
        except notifier.ChannelError as err:
            note.setText(tr("Not ready: {reason}.", reason=str(err)))
            return False
        note.setText(how)
        return True

    def _test(self, channel: str) -> None:
        import threading
        self.settings.set_many({k: e.text().strip() for k, e in self.edits.items() if channel in k})  # what is typed now is what is tested
        btn = self.tests[channel]
        btn.setEnabled(False)
        team = self.win.engine.notifier.team

        def go() -> None:
            from .. import notifier
            try:
                text, tone = team.test(channel), "success"
            except notifier.ChannelError as e:
                text, tone = tr("The test was not sent: {reason}.", reason=str(e)), "danger"
            except Exception as e:  # noqa: BLE001 - said in the window, with nothing secret in it
                text, tone = tr("The test was not sent: {reason}", reason=notifier.mask(type(e).__name__)), "danger"
            try:
                self._tested.emit(channel, text, tone)
            except RuntimeError:
                pass
        threading.Thread(target=go, name=f"test-{channel}", daemon=True).start()

    def _test_done(self, channel: str, text: str, tone: str) -> None:
        try:
            self.tests[channel].setEnabled(True)
            note, _how = self.notes[channel]
            note.setText(tr("{text} Check the channel.", text=text) if tone == "success" else text)  # i18n: {text} is a whole sentence: "Test sent to Discord."
            self.win.toast(text, tone)
        except RuntimeError:
            pass


def team_alerts_card(win) -> QWidget:
    return TeamAlerts(win)
