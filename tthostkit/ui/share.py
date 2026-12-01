"""Share cards, animated cards, captions and the end-of-live pack: made from a live's data,
saved beside the screenshots, shown in a preview, with the caption put on the clipboard."""
from __future__ import annotations

import logging
import time
from pathlib import Path

from PySide6.QtCore import QMimeData, QObject, Qt, Signal
from PySide6.QtGui import QGuiApplication, QImage, QKeySequence, QPixmap, QShortcut
from PySide6.QtWidgets import QCheckBox, QHBoxLayout, QLabel, QVBoxLayout, QWidget

from .. import APP_NAME, analytics, capture, cards, paths
from . import cards as draw
from . import theme

log = logging.getLogger(__name__)

CARD_NAMES = [("gifters", "Top gifters card"), ("battle", "Battle result card"), ("recap", "Live recap card"),
              ("milestone", "Milestone card")]
VIDEO_NAMES = [("race", "Leaderboard race"), ("countup", "Diamond count-up"), ("battle", "Battle score replay")]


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
        self.host = self.acc.get("nickname") or self.acc.get("handle") or "Host"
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
        return {"gifters": "No gifts were saved for this live.", "battle": "No battle was saved for this live.",
                "milestone": "No follower milestone or viewer record to show yet.",
                "race": "No gifts were saved for this live.", "countup": "No gifts were saved for this live."}.get(kind, "Nothing to show.")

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
                    names[k] = (u.get("nickname") or "").strip() or ("@" + u["handle"] if u.get("handle") else "A viewer")
                    gifts.append((e["ts"], k, int(e.get("diamonds") or 0)))
            gifts.sort()
            pics = {k: self.pic(k) for k in names}
            live_card = dict(base, title="The race to the top", kicker="TOP GIFTERS")
            return base, (lambda p: draw.render(base if p >= 0.999 else live_card, br, size, p,
                                                race=None if p >= 0.999 else [dict(r, avatar_path=pics.get(r["key"], "")) for r in cards.race_at(gifts, names, p)])), 9.0
        if kind == "countup":
            total = self.summary["totals"]["diamonds"]
            if not total:
                return None
            g = self.summary["gifters"]
            c = {"kind": "milestone", "kicker": "LIVE RECAP", "title": "What a live!", "value": int(total), "unit": "diamonds",
                 "sub": f"from {len(g):,} gifter{'s' if len(g) != 1 else ''}", "date": cards._date(self.when)}
            return c, (lambda p: draw.render(c, br, size, p)), 6.0
        if kind == "battle":
            c = self.card("battle")
            if c is None:
                return None
            running = dict(c, title="The battle", sub="")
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
        win.toast("The card could not be saved", "danger")
        return None
    text = cards.caption(card, data.brand)
    if show:
        copy_with_caption(img, text)
        win.last_capture = dest
        win.toast(f"Card saved · picture and caption copied · {dest.parent.name}/{dest.name}", "success")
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
        win.toast("Animated cards need ffmpeg. See About for how to get it.", "danger")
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
            win.toast("The animated card could not be made: " + (err or "unknown reason"), "danger")
            return
        copy_with_caption(None, text)
        win.last_capture = Path(path)
        win.toast(f"Animated card saved · caption copied · {Path(path).name}", "success")
        Preview.open(win, Path(path), text, card, data.brand, size)

    bridge.done.connect(finished)
    if on_done is None:
        win.toast("Making the animated card - about half a minute")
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
        (made if p else missing).append({"recap": "recap card", "gifters": "top gifters card"}[kind])
    lines = []
    for kind in ("recap", "gifters", "battle"):
        c = data.card(kind)
        if c:
            lines.append(f"--- {dict(CARD_NAMES)[kind]} ---\n{cards.caption(c, data.brand)}")
    (folder / "captions.txt").write_text("\n\n\n".join(lines) + "\n", encoding="utf-8")
    made.append("captions")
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
                made.append("highlight reel")
            except OSError as e:
                missing.append(f"highlight reel ({e})")
        else:
            missing.append("highlight reel (" + (msg or "this live was not recorded") + ")")
        text = "Pack ready: " + ", ".join(made) + "."
        if missing:
            text += " Not included: " + "; ".join(missing) + "."
        win.toast(text, "success" if not missing else "neutral")
        win.open_path(folder)

    bridge.done.connect(finish)

    def reel_done(fut) -> None:
        try:
            path, msg = fut.result()
        except Exception as e:  # noqa: BLE001 - the worker thread must never raise into Qt
            path, msg = "", str(e)
        bridge.done.emit(path, msg, None)

    win.toast("Making the end-of-live pack - the highlight reel can take a minute")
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
        v.addWidget(label(("Animated card (the finished frame is shown). " if video else "") + f"Saved as {self.path.parent.name}/{self.path.name}",
                          "small", wrap=True))
        cap = label(caption, "", wrap=True, sel=True)
        cap.setTextFormat(Qt.PlainText)
        v.addWidget(cap)
        row = QHBoxLayout()
        row.setSpacing(6)
        self.guide = QCheckBox("TikTok safe zones")
        self.guide.setToolTip("Shows where TikTok's own buttons and caption sit. A guide for checking only: it is never in the saved file.")
        self.guide.setChecked(bool(win.settings.get("capture.safe_zone")))
        self.guide.setVisible(size == "9x16")
        self.guide.toggled.connect(self._draw)
        row.addWidget(self.guide)
        row.addStretch(1)
        if video:
            b = button("Play", "play", "", "Open the video in your player")
            b.clicked.connect(lambda: win.open_path(self.path))
            row.addWidget(b)
        else:
            b = button("Copy picture", "copy", "", "Copy the picture and the caption")
            b.clicked.connect(lambda: (copy_with_caption(QImage(str(self.path)), self.caption), win.toast("Picture and caption copied")))
            row.addWidget(b)
        b2 = button("Copy caption", "message", "", "Copy the drafted caption")
        b2.clicked.connect(lambda: (QGuiApplication.clipboard().setText(self.caption), win.toast("Caption copied")))
        row.addWidget(b2)
        b3 = button("Show in folder", "folder-open", "", "Open the folder this was saved in")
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
