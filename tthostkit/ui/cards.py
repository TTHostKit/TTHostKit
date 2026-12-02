"""Drawing share cards. One function, render(), draws any card at any size and at any point of
its animation, so the still image and the video are the same design.

The design rules: one message per card, wide margins, three text sizes that step down clearly,
two typefaces (a display face for names and numbers, a text face for the rest), the host's two
brand colours on a dark ground with every piece of text checked for contrast, and on a vertical
card nothing inside the parts of the frame TikTok covers with its own buttons and caption."""
from __future__ import annotations

import logging
import subprocess
import threading
from pathlib import Path

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import (QBrush, QColor, QFont, QFontMetricsF, QImage, QLinearGradient, QPainter, QPainterPath, QPen,
                           QRadialGradient)

from .. import cards, i18n, plat
from ..i18n import tr

log = logging.getLogger(__name__)

GROUND = "#0B0C12"
DISPLAY, TEXT = "Segoe UI Variable Display", "Segoe UI Variable Text"


def _font(family: str, px: float, weight: int = QFont.Normal, spacing: float = 0.0) -> QFont:
    f = QFont(family)
    if not f.exactMatch():
        f = QFont("Segoe UI")
    f.setPixelSize(max(8, int(round(px))))
    f.setWeight(QFont.Weight(weight))
    f.setHintingPreference(QFont.PreferNoHinting)
    if spacing:
        f.setLetterSpacing(QFont.AbsoluteSpacing, spacing)
    return f


def _col(hex_: str, alpha: float = 1.0) -> QColor:
    c = QColor(hex_)
    c.setAlphaF(max(0.0, min(1.0, alpha)))
    return c


def _text(p: QPainter, rect: QRectF, text: str, font: QFont, colour: QColor, align=Qt.AlignLeft | Qt.AlignVCenter,
          shrink_to: float = 0.55) -> None:
    """One line of text that always fits its box: the type shrinks first, then the end is cut with …"""
    f = QFont(font)
    fm = QFontMetricsF(f)
    px = f.pixelSize()
    low = max(8, int(px * shrink_to))
    while fm.horizontalAdvance(text) > rect.width() and px > low:
        px -= 1
        f.setPixelSize(px)
        fm = QFontMetricsF(f)
    if fm.horizontalAdvance(text) > rect.width():
        text = fm.elidedText(text, Qt.ElideRight, rect.width())
    p.setFont(f)
    p.setPen(colour)
    p.drawText(rect, int(align) | int(Qt.TextSingleLine), text)


_PICS: dict[str, QImage] = {}


def _load(path: str) -> QImage:
    """A picture from disk, kept in memory (an animated card draws the same faces 270 times)."""
    if not path:
        return QImage()
    img = _PICS.get(path)
    if img is None:
        img = QImage(path)
        if len(_PICS) > 300:
            _PICS.clear()
        _PICS[path] = img
    return img


def _avatar(p: QPainter, cx: float, cy: float, d: float, br: dict, ring: QColor) -> None:
    img = _load(br.get("avatar_path") or "")
    path = QPainterPath()
    path.addEllipse(QPointF(cx, cy), d / 2, d / 2)
    p.save()
    p.setClipPath(path)
    if not img.isNull():
        side = min(img.width(), img.height())
        src = QRectF((img.width() - side) / 2, (img.height() - side) / 2, side, side)
        p.drawImage(QRectF(cx - d / 2, cy - d / 2, d, d), img, src)
    else:
        g = QLinearGradient(cx - d / 2, cy - d / 2, cx + d / 2, cy + d / 2)
        g.setColorAt(0, QColor(br["accent"]))
        g.setColorAt(1, QColor(br["accent2"]))
        p.fillPath(path, QBrush(g))
        letter = (br.get("nickname") or br.get("handle") or "?")[:1].upper()
        _text(p, QRectF(cx - d / 2, cy - d / 2, d, d), letter, _font(DISPLAY, d * 0.46, QFont.Bold),
              QColor(cards.text_on(br["accent"])), Qt.AlignCenter)
    p.restore()
    p.setPen(QPen(ring, max(2.0, d * 0.035)))
    p.setBrush(Qt.NoBrush)
    p.drawEllipse(QPointF(cx, cy), d / 2 + d * 0.05, d / 2 + d * 0.05)


def safe_rect(size: str) -> QRectF:
    """Where a card may put its content."""
    w, h = cards.SIZES[size]
    if size == "9x16":
        l, t, r, b = cards.SAFE_9x16
        return QRectF(l + 20, t + 10, w - l - r - 40, h - t - b - 20)
    m = 90 if size == "1x1" else 100
    return QRectF(m, m * 0.8, w - 2 * m, h - m * 1.6)


def render(card: dict, br: dict, size: str = "9x16", progress: float = 1.0, guide: bool = False,
           race: list[dict] | None = None) -> QImage:
    """Draw a card. progress 0..1 is the point of its animation (1 = the finished still).
    guide=True also draws the TikTok safe-zone guide, for previews only."""
    w, h = cards.SIZES[size]
    img = QImage(w, h, QImage.Format_ARGB32_Premultiplied)
    img.fill(QColor(GROUND))
    p = QPainter(img)
    p.setRenderHints(QPainter.Antialiasing | QPainter.TextAntialiasing | QPainter.SmoothPixmapTransform)
    accent, accent2 = br["accent"], br["accent2"]
    hi = QColor(cards.readable(accent2, GROUND, 4.5))  # the colour for small coloured text
    white = QColor("#FFFFFF")
    u = min(w, h) / 1080.0

    # ground: the brand colours as light, never as a flat fill, so white text always reads
    g = QLinearGradient(0, 0, 0, h)
    g.setColorAt(0.0, _col(accent, 0.55))
    g.setColorAt(0.55, _col(accent, 0.08))
    g.setColorAt(1.0, _col(GROUND, 0.0))
    p.fillRect(0, 0, w, h, QBrush(g))
    rg = QRadialGradient(QPointF(w * 0.88, h * 0.10), w * 0.75)
    rg.setColorAt(0.0, _col(accent2, 0.38))
    rg.setColorAt(1.0, _col(accent2, 0.0))
    p.fillRect(0, 0, w, h, QBrush(rg))
    shade = QLinearGradient(0, h * 0.6, 0, h)
    shade.setColorAt(0.0, _col("#000000", 0.0))
    shade.setColorAt(1.0, _col("#000000", 0.45))
    p.fillRect(0, 0, w, h, QBrush(shade))
    p.fillRect(0, 0, w, h, _col("#000000", 0.18))

    r = safe_rect(size)
    wide = size == "16x9"
    head = QRectF(r.left(), r.top(), r.width() * (0.42 if wide else 1.0), r.height())
    intro = cards.ease(min(1.0, progress * 5)) if progress < 1 else 1.0  # the heading settles in first

    # who
    d = 118 * u
    _avatar(p, head.left() + d / 2 + 6 * u, head.top() + d / 2 + 6 * u, d, br, _col(accent2, 0.95))
    tx = head.left() + d + 34 * u
    _text(p, QRectF(tx, head.top() + 8 * u, head.right() - tx, 62 * u), br.get("nickname") or "", _font(DISPLAY, 46 * u, QFont.DemiBold), white)
    if br.get("handle"):
        _text(p, QRectF(tx, head.top() + 70 * u, head.right() - tx, 44 * u), "@" + br["handle"], _font(TEXT, 30 * u), _col("#FFFFFF", 0.72))

    # the message: kicker, title, one supporting line
    y = head.top() + d + 70 * u
    _text(p, QRectF(head.left(), y, head.width(), 40 * u), card.get("kicker") or "", _font(TEXT, 26 * u, QFont.DemiBold, 4 * u), hi)
    y += 48 * u
    p.setOpacity(intro)
    _text(p, QRectF(head.left(), y + (1 - intro) * 18 * u, head.width(), 112 * u), card.get("title") or "",
          _font(DISPLAY, 88 * u, QFont.Bold), white, shrink_to=0.5)
    p.setOpacity(1.0)
    y += 122 * u
    if card.get("sub"):
        sx = head.left()
        if card.get("sub_avatar"):  # the person the line is about, with their picture
            sd = 50 * u
            _avatar(p, sx + sd / 2 + 3 * u, y + 24 * u, sd, {"avatar_path": card["sub_avatar"], "nickname": "", "accent": accent,
                                                              "accent2": accent2}, _col(accent2, 0.9))
            sx += sd + 20 * u
        _text(p, QRectF(sx, y, head.right() - sx, 48 * u), card["sub"], _font(TEXT, 31 * u), _col("#FFFFFF", 0.78), shrink_to=0.7)
        y += 50 * u

    # footer: the editor's credit and the date
    fy = r.bottom() - 40 * u
    if br.get("credit"):
        _text(p, QRectF(r.left(), fy, r.width() * 0.62, 40 * u), br["credit"], _font(TEXT, 25 * u), _col("#FFFFFF", 0.62))
    if card.get("date"):
        _text(p, QRectF(r.left() + r.width() * 0.62, fy, r.width() * 0.38, 40 * u), card["date"], _font(TEXT, 25 * u),
              _col("#FFFFFF", 0.62), Qt.AlignRight | Qt.AlignVCenter)

    body = QRectF(r.left() + r.width() * 0.47, r.top(), r.width() * 0.53, fy - r.top() - 26 * u) if wide else \
        QRectF(r.left(), y + 44 * u, r.width(), fy - y - 44 * u - 30 * u)
    kind = card.get("kind")
    if kind == "gifters":
        _rows(p, body, card, br, u, progress, race)
    elif kind == "battle":
        _battle(p, body, card, br, u, progress)
    elif kind == "milestone":
        _number(p, body, card, br, u, progress, hi)
    elif kind == "recap":
        _tiles(p, body, card, br, u, progress, wide)
    if guide and size == "9x16":
        _guide(p, w, h)
    p.end()
    return img


def _rows(p: QPainter, body: QRectF, card: dict, br: dict, u: float, progress: float, race: list[dict] | None) -> None:
    """The leaderboard: up to five people, biggest first, each with a bar of their share."""
    rows = race if race is not None else [dict(r, rank=float(i)) for i, r in enumerate(card["rows"])]
    if not rows:
        return
    n = max(5 if race is not None else len(rows), 1)
    gap = 18 * u
    rh = min(150 * u, (body.height() - gap * (n - 1)) / n)
    top = body.top() + max(0.0, (body.height() - (rh * n + gap * (n - 1))) / 2) * (0 if race is not None else 0.35)
    best = max(r["value"] for r in rows) or 1
    grow = 1.0 if race is not None else cards.ease(progress / 0.8) if progress < 1 else 1.0
    for i, row in enumerate(rows):
        y = top + row.get("rank", float(i)) * (rh + gap)
        box = QRectF(body.left(), y, body.width(), rh)
        path = QPainterPath()
        path.addRoundedRect(box, 26 * u, 26 * u)
        p.fillPath(path, _col("#FFFFFF", 0.10 if i else 0.16))
        first = round(row.get("rank", i)) == 0
        bd = rh * 0.58
        bx, by = box.left() + 20 * u + bd / 2, box.top() + rh * 0.42
        # the gifter's own picture (their initial on the brand colours when there is none), with
        # their place as a small badge on it
        _avatar(p, bx, by, bd, {"avatar_path": row.get("avatar_path") or "", "nickname": row["name"], "accent": br["accent"],
                               "accent2": br["accent2"]}, QColor(br["accent2"]) if first else _col("#FFFFFF", 0.30))
        kd = bd * 0.44
        kx, ky = bx + bd * 0.38, by + bd * 0.36
        p.setPen(QPen(QColor(GROUND), max(2.0, 3 * u)))
        p.setBrush(QColor(br["accent2"]) if first else QColor("#3A3D4A"))
        p.drawEllipse(QPointF(kx, ky), kd / 2, kd / 2)
        _text(p, QRectF(kx - kd / 2, ky - kd / 2, kd, kd), str(int(round(row.get("rank", i))) + 1), _font(DISPLAY, kd * 0.62, QFont.Bold),
              QColor(cards.text_on(br["accent2"])) if first else QColor("#FFFFFF"), Qt.AlignCenter)
        value = int(round(row["value"] * grow))
        vw = box.width() * 0.34
        _text(p, QRectF(box.right() - vw - 24 * u, box.top() + rh * 0.10, vw, rh * 0.62), i18n.fmt_int(value),
              _font(DISPLAY, rh * 0.36, QFont.Bold), QColor("#FFFFFF"), Qt.AlignRight | Qt.AlignVCenter)
        nx = bx + bd / 2 + 30 * u
        _text(p, QRectF(nx, box.top() + rh * 0.10, box.right() - vw - 40 * u - nx, rh * 0.62), row["name"],
              _font(DISPLAY, rh * 0.30, QFont.DemiBold), QColor("#FFFFFF"))
        track = QRectF(box.left() + 22 * u, box.bottom() - rh * 0.17, box.width() - 44 * u, max(6.0, rh * 0.07))
        tp = QPainterPath()
        tp.addRoundedRect(track, track.height() / 2, track.height() / 2)
        p.fillPath(tp, _col("#FFFFFF", 0.14))
        fill = QRectF(track.left(), track.top(), max(track.height(), track.width() * (row["value"] / best) * grow), track.height())
        fp = QPainterPath()
        fp.addRoundedRect(fill, track.height() / 2, track.height() / 2)
        g = QLinearGradient(fill.left(), 0, fill.right(), 0)
        g.setColorAt(0, QColor(cards.readable(br["accent"], GROUND, 2.2)))
        g.setColorAt(1, QColor(br["accent2"]))
        p.fillPath(fp, QBrush(g))


def _battle(p: QPainter, body: QRectF, card: dict, br: dict, u: float, progress: float) -> None:
    mine, theirs, done = (card["left"]["score"], card["right"]["score"], True) if progress >= 1 or not card.get("series") \
        else cards.battle_at(card["series"], progress)
    half = body.width() / 2
    top = body.top() + max(0.0, body.height() - 440 * u) * 0.28
    for i, (side, score) in enumerate(((card["left"], mine), (card["right"], theirs))):
        box = QRectF(body.left() + i * half + (0 if i == 0 else 20 * u), top, half - 20 * u, body.height() * 0.42)
        align = Qt.AlignLeft if i == 0 else Qt.AlignRight
        _text(p, QRectF(box.left(), box.top(), box.width(), 50 * u), side["name"], _font(TEXT, 34 * u, QFont.DemiBold),
              _col("#FFFFFF", 0.82), align | Qt.AlignVCenter)
        lead = (mine >= theirs) if i == 0 else (theirs > mine)
        _text(p, QRectF(box.left(), box.top() + 56 * u, box.width(), 150 * u), i18n.fmt_int(score), _font(DISPLAY, 124 * u, QFont.Bold),
              QColor("#FFFFFF") if lead else _col("#FFFFFF", 0.62), align | Qt.AlignVCenter, shrink_to=0.35)
    by = top + 240 * u
    track = QRectF(body.left(), by, body.width(), 34 * u)
    tp = QPainterPath()
    tp.addRoundedRect(track, 17 * u, 17 * u)
    p.fillPath(tp, _col("#FFFFFF", 0.22))
    share = mine / (mine + theirs) if (mine + theirs) else 0.5
    fill = QRectF(track.left(), track.top(), max(track.height(), track.width() * share), track.height())
    fp = QPainterPath()
    fp.addRoundedRect(fill, 17 * u, 17 * u)
    g = QLinearGradient(fill.left(), 0, fill.right(), 0)
    g.setColorAt(0, QColor(cards.readable(br["accent"], GROUND, 2.2)))
    g.setColorAt(1, QColor(br["accent2"]))
    p.fillPath(fp, QBrush(g))
    if done and card.get("result"):
        pop = 1.0 if progress >= 1 else cards.ease((progress - 0.75) / 0.12)
        pw, ph = 300 * u * pop, 92 * u * pop
        pill = QRectF(body.center().x() - pw / 2, by + 86 * u + (92 * u - ph) / 2, pw, ph)
        pp = QPainterPath()
        pp.addRoundedRect(pill, ph / 2, ph / 2)
        p.fillPath(pp, QColor(br["accent2"]))
        if pop > 0.6:
            _text(p, pill, card["result"], _font(DISPLAY, 50 * u, QFont.Bold, 3 * u), QColor(cards.text_on(br["accent2"])), Qt.AlignCenter)


def _number(p: QPainter, body: QRectF, card: dict, br: dict, u: float, progress: float, hi: QColor) -> None:
    value = card["value"] if progress >= 1 else cards.count_at(card["value"], progress)
    bh = min(300 * u, body.height() * 0.5)
    box = QRectF(body.left(), body.top() + max(0.0, body.height() - bh - 80 * u) * 0.25, body.width(), bh)
    _text(p, box, i18n.fmt_int(value), _font(DISPLAY, 250 * u, QFont.Bold), QColor("#FFFFFF"), Qt.AlignLeft | Qt.AlignVCenter, shrink_to=0.3)
    _text(p, QRectF(body.left(), box.bottom() + 6 * u, body.width(), 64 * u), card.get("unit") or "", _font(TEXT, 46 * u, QFont.DemiBold), hi)


def _tiles(p: QPainter, body: QRectF, card: dict, br: dict, u: float, progress: float, wide: bool) -> None:
    tiles = card["tiles"]
    cols = 2
    rows = (len(tiles) + cols - 1) // cols
    gap = 22 * u
    tw = (body.width() - gap * (cols - 1)) / cols
    th = min(230 * u, (body.height() - gap * (rows - 1)) / rows)
    for i, (label, value) in enumerate(tiles):
        show = 1.0 if progress >= 1 else cards.ease((progress - 0.08 * i) / 0.25)
        if show <= 0:
            continue
        box = QRectF(body.left() + (i % cols) * (tw + gap), body.top() + (i // cols) * (th + gap) + (1 - show) * 24 * u, tw, th)
        p.setOpacity(show)
        path = QPainterPath()
        path.addRoundedRect(box, 28 * u, 28 * u)
        p.fillPath(path, _col("#FFFFFF", 0.11))
        _text(p, QRectF(box.left() + 28 * u, box.top() + th * 0.14, tw - 56 * u, th * 0.46), str(value), _font(DISPLAY, th * 0.36, QFont.Bold),
              QColor("#FFFFFF"), shrink_to=0.5)
        _text(p, QRectF(box.left() + 28 * u, box.top() + th * 0.62, tw - 56 * u, th * 0.24), label, _font(TEXT, th * 0.15),
              _col("#FFFFFF", 0.74))
        p.setOpacity(1.0)


def _guide(p: QPainter, w: int, h: int) -> None:
    """The parts of a vertical frame TikTok covers. Drawn on previews only, never saved."""
    l, t, r, b = cards.SAFE_9x16
    p.setPen(Qt.NoPen)
    red = _col("#FF3B5C", 0.28)
    for rect in (QRectF(0, 0, w, t), QRectF(0, h - b, w, b), QRectF(w - r, t, r, h - t - b), QRectF(0, t, l, h - t - b)):
        p.fillRect(rect, red)
    p.setPen(QPen(_col("#FF3B5C", 0.9), 3, Qt.DashLine))
    p.setBrush(Qt.NoBrush)
    p.drawRect(QRectF(l, t, w - l - r, h - t - b))
    f = _font(TEXT, 30, QFont.DemiBold)
    for rect, text in ((QRectF(0, 0, w, t), tr("TikTok's top bar")), (QRectF(0, h - b, w, b), tr("Caption, sound and navigation")),):
        _text(p, rect, text, f, QColor("#FFFFFF"), Qt.AlignCenter)
    p.save()
    p.translate(w - r / 2, h / 2)
    p.rotate(90)
    _text(p, QRectF(-300, -r / 2, 600, r), tr("TikTok's buttons"), f, QColor("#FFFFFF"), Qt.AlignCenter)
    p.restore()


# -- the brand stamp on screenshots and recordings ----------------------------------------------
def stamp_strip(br: dict, width: int, scale: float = 1.0) -> QImage:
    """A slim strip with the host's picture and handle and the editor's credit, the width of a capture."""
    hgt = int(round(58 * scale)) // 2 * 2
    img = QImage(max(2, width), hgt, QImage.Format_ARGB32_Premultiplied)
    img.fill(QColor(GROUND))
    p = QPainter(img)
    p.setRenderHints(QPainter.Antialiasing | QPainter.TextAntialiasing | QPainter.SmoothPixmapTransform)
    g = QLinearGradient(0, 0, width, 0)
    g.setColorAt(0, _col(br["accent"], 0.55))
    g.setColorAt(1, _col(br["accent2"], 0.25))
    p.fillRect(0, 0, width, hgt, QBrush(g))
    p.fillRect(0, 0, width, hgt, _col("#000000", 0.35))
    d = hgt * 0.66
    _avatar(p, hgt * 0.62, hgt / 2, d, br, _col(br["accent2"], 0.9))
    x = hgt * 1.25
    name = ("@" + br["handle"]) if br.get("handle") else (br.get("nickname") or "")
    _text(p, QRectF(x, 0, width * 0.55 - x, hgt), name, _font(DISPLAY, hgt * 0.40, QFont.DemiBold), QColor("#FFFFFF"))
    if br.get("credit"):
        _text(p, QRectF(width * 0.55, 0, width * 0.45 - hgt * 0.4, hgt), br["credit"], _font(TEXT, hgt * 0.34), _col("#FFFFFF", 0.78),
              Qt.AlignRight | Qt.AlignVCenter)
    p.end()
    return img


def stamped(img: QImage, br: dict) -> QImage:
    """The picture with the brand strip added under it (nothing in the picture is covered)."""
    scale = max(1.0, img.width() / 1280.0)
    strip = stamp_strip(br, img.width(), scale)
    out = QImage(img.width(), img.height() + strip.height(), QImage.Format_ARGB32_Premultiplied)
    out.fill(QColor(GROUND))
    p = QPainter(out)
    p.drawImage(0, 0, img)
    p.drawImage(0, img.height(), strip)
    p.end()
    return out


# -- animated cards -----------------------------------------------------------------------------
def render_video(ffmpeg: str, out: str | Path, frame_at, size: str = "9x16", seconds: float = 8.0, fps: int = 30,
                 done=None) -> threading.Thread:
    """Make an MP4 from frames drawn off the screen's thread. frame_at(progress 0..1) -> QImage.
    done(path, error) is called from the worker thread when it finishes."""
    w, h = cards.SIZES[size]
    out = Path(out)

    def work() -> None:
        err = ""
        try:
            out.parent.mkdir(parents=True, exist_ok=True)
            n = max(2, int(seconds * fps))
            proc = subprocess.Popen([ffmpeg, "-hide_banner", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra",
                                     "-s", f"{w}x{h}", "-r", str(fps), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
                                     "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(out)],
                                    stdin=subprocess.PIPE, stderr=subprocess.PIPE, creationflags=plat.NO_WINDOW)
            try:
                for i in range(n):
                    img = frame_at(i / (n - 1)).convertToFormat(QImage.Format_ARGB32)
                    proc.stdin.write(bytes(img.constBits()))
                proc.stdin.close()
            except (BrokenPipeError, OSError):
                pass
            tail = proc.stderr.read().decode("utf-8", "replace")
            if proc.wait(timeout=600) != 0 or not out.exists():
                raise RuntimeError(tail.strip()[-300:] or tr("ffmpeg failed"))
        except Exception as e:  # noqa: BLE001 - reported to the user
            err = str(e)
            log.warning("animated card not made: %s", err)
        if done is not None:
            done("" if err else str(out), err)

    t = threading.Thread(target=work, name="card-video", daemon=True)
    t.start()
    return t
