"""Share cards: what goes on each card, the caption that goes with it, and the brand it wears.
No Qt here; ui/cards.py draws what these functions describe.

A card carries one message: the top gifters of a live, a battle result, a milestone, or the
headline numbers of a live. The animated versions use the same cards with a `progress` from 0 to
1; the functions at the end say what the card shows at each moment."""
from __future__ import annotations

import re
import time

from . import i18n
from .i18n import tr, N_

SIZES: dict[str, tuple[int, int]] = {"9x16": (1080, 1920), "1x1": (1080, 1080), "16x9": (1920, 1080)}
SIZE_NAMES = [("9x16", N_("9:16 vertical (TikTok, Reels, Shorts)")), ("1x1", N_("1:1 square (feed post)")),
              ("16x9", N_("16:9 wide (YouTube)"))]

# TikTok draws its own buttons and caption over a vertical video. These are the parts of a
# 1080x1920 frame it covers, as (left, top, right, bottom) insets. TikTok publishes no exact
# figures and they vary by phone; these are cautious values.
SAFE_9x16 = (60, 220, 170, 420)

DEFAULT_ACCENT, DEFAULT_ACCENT2 = "#7C6CFF", "#22D3EE"


# -- brand ------------------------------------------------------------------------------------
def colour(value: str | None, fallback: str) -> str:
    """A #RRGGBB colour, or the fallback when the text is not one."""
    s = str(value or "").strip()
    if re.fullmatch(r"#?[0-9a-fA-F]{6}", s):
        return "#" + s.lstrip("#").upper()
    if re.fullmatch(r"#?[0-9a-fA-F]{3}", s):
        return "#" + "".join(ch * 2 for ch in s.lstrip("#")).upper()
    return fallback


def _lum(hex_: str) -> float:
    def ch(v: int) -> float:
        x = v / 255
        return x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4
    r, g, b = (int(hex_[i:i + 2], 16) for i in (1, 3, 5))
    return 0.2126 * ch(r) + 0.7152 * ch(g) + 0.0722 * ch(b)


def contrast(a: str, b: str) -> float:
    """WCAG contrast ratio between two colours, 1 (none) to 21."""
    la, lb = _lum(a), _lum(b)
    return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)


def text_on(bg: str) -> str:
    """White or near-black, whichever reads better on this colour."""
    return "#FFFFFF" if contrast("#FFFFFF", bg) >= contrast("#101014", bg) else "#101014"


def readable(col: str, bg: str = "#0E0F16", minimum: float = 3.0) -> str:
    """The colour itself when it shows clearly on the card's dark ground; otherwise a lighter
    version of it, so a dark brand colour never makes a heading hard to read."""
    c = col
    for _ in range(12):
        if contrast(c, bg) >= minimum:
            return c
        r, g, b = (int(c[i:i + 2], 16) for i in (1, 3, 5))
        c = "#%02X%02X%02X" % tuple(min(255, int(v + (255 - v) * 0.25)) for v in (r, g, b))
    return "#FFFFFF"


def hashtags(text: str | None) -> list[str]:
    """'#live tiktok, #Battle' -> ['#live', '#tiktok', '#Battle'] (no repeats, order kept)."""
    out, seen = [], set()
    for w in re.split(r"[\s,;]+", str(text or "")):
        w = re.sub(r"[^\w]", "", w, flags=re.UNICODE)
        if w and w.lower() not in seen:
            seen.add(w.lower())
            out.append("#" + w)
    return out


def brand(account: dict | None, get) -> dict:
    """The brand kit of one host. `get(key)` reads a setting for this account (its own value if
    it has one, else the app-wide one)."""
    a = account or {}
    return {"handle": a.get("handle") or "", "nickname": a.get("nickname") or a.get("handle") or "",
            "avatar_path": a.get("avatar_path") or "",
            "accent": colour(get("brand.accent"), DEFAULT_ACCENT), "accent2": colour(get("brand.accent2"), DEFAULT_ACCENT2),
            "credit": " ".join(str(get("brand.credit") or "").split())[:60],
            "hashtags": hashtags(get("brand.hashtags")), "stamp": bool(get("brand.stamp"))}


# -- the cards --------------------------------------------------------------------------------
def _name(u: dict) -> str:
    return (u.get("nickname") or "").strip() or ("@" + u["handle"] if u.get("handle") else tr("A viewer"))


def _date(ts: float) -> str:
    return i18n.strftime("%d %b %Y", ts) if ts else ""


def short(n: float) -> str:
    """12,345 -> '12.3K' for the big numbers on a card."""
    n = float(n or 0)
    for div, suf in ((1e9, "B"), (1e6, "M"), (1e3, "K")):
        if abs(n) >= div * 10 or (abs(n) >= div and suf != "K"):
            return f"{n / div:.1f}".rstrip("0").rstrip(".") + suf
    return i18n.fmt_int(int(n))


def gifters_card(summary: dict, when: float = 0, top: int = 5) -> dict | None:
    """Top gifters of the night: the thank-you post. summary: analytics.live_summary()."""
    rows = [{"name": _name(r), "handle": r.get("handle") or "", "value": int(r["diamonds"]), "id": r.get("id") or ""}
            for r in summary.get("gifters", [])[:top]]
    if not rows:
        return None
    return {"kind": "gifters", "kicker": tr("TOP GIFTERS"), "title": tr("Thank you!"),
            "sub": tr("{gifters} gifters · {diamonds} diamonds", gifters=i18n.fmt_int(summary['totals']['gifters']),
                      diamonds=i18n.fmt_int(summary['totals']['diamonds'])),
            "rows": rows, "unit": tr("diamonds"), "date": _date(when)}  # i18n: "diamonds" stands under the numbers on a share card


def battle_card(bt: dict, host_name: str, when: float = 0) -> dict | None:
    """One battle's result."""
    if not bt or not bt.get("sides"):
        return None
    outcome = bt.get("result") if bt.get("result") in ("won", "lost", "draw") else ""
    # i18n: the three below are the big word on a battle card, in capitals where the language has them
    res = {"won": tr("WON"), "lost": tr("LOST"), "draw": tr("DRAW")}.get(outcome, "")
    mine = next((s for s in bt["sides"] if s.get("mine")), {})
    top = (mine.get("top") or [None])[0]
    return {"kind": "battle", "kicker": tr("BATTLE RESULT"), "title": {"won": tr("Victory!"), "lost": tr("Good fight"), "draw": tr("A draw")}.get(outcome) or tr("Battle"),
            "left": {"name": host_name, "score": int(bt.get("mine") or 0)},
            "right": {"name": bt.get("opponent") or tr("Opponent"), "score": int(bt.get("theirs") or 0)},
            "result": res, "outcome": outcome,
            "sub": tr("Top supporter: {name} · {value}", name=_name(top), value=i18n.fmt_int(int(top.get('score') or 0))) if top else "",
            "series": [(float(t), int(a), int(b)) for t, a, b in bt.get("series") or []], "date": _date(when or bt.get("start") or 0)}


def recap_card(summary: dict, when: float = 0) -> dict:
    """The headline numbers of one live."""
    t = summary["totals"]
    s = int(t["duration"])
    # i18n: a length of time on a share card, as short as it can be: "1h 15m", "45m"
    length = tr("{h}h {m}m", h=s // 3600, m=f"{s % 3600 // 60:02d}") if s >= 3600 else tr("{m}m", m=s // 60)
    tiles = [(tr("Time live"), length), (tr("Peak viewers"), short(t["peak_viewers"] or 0) if t.get("peak_viewers") else "–"),
             (tr("Diamonds"), short(t["diamonds"])), (tr("Gifts"), short(t["gifts"])),
             (tr("Comments"), short(t["comments"])), (tr("New followers"), short(t["follows"]))]
    g = summary.get("gifters") or []
    return {"kind": "recap", "kicker": tr("LIVE RECAP"), "title": tr("What a live!"), "tiles": tiles, "count": int(t["diamonds"]),
            "sub": tr("Top gifter: {name} · {diamonds} diamonds", name=_name(g[0]), diamonds=i18n.fmt_int(g[0]['diamonds'])) if g else "", "date": _date(when)}


def _round_below(n: int) -> int:
    """The last round number at or below n: 23,150 -> 23,000; 1,240 -> 1,200; 87 -> 80."""
    if n < 10:
        return n
    step = 10 ** (len(str(n)) - 2) if n >= 100 else 10
    if n >= 10000:
        step = 10 ** (len(str(n)) - 2)
    return n // step * step


def milestone_card(followers: list[tuple[float, int]], peaks: list[tuple[float, int]]) -> dict | None:
    """The newest thing worth a post: a follower milestone passed, or a peak-viewer record.

    followers: (time, count) points, oldest first. peaks: (live start, peak viewers) per live, oldest first."""
    best = None
    pts = [(t, int(n)) for t, n in followers if n]
    if len(pts) >= 2:
        last = pts[-1]
        mark = _round_below(last[1])
        crossed = next((t for (t0, n0), (t, n) in zip(pts, pts[1:]) if n0 < mark <= n), None)
        if mark >= 100 and crossed:
            best = {"kind": "milestone", "kicker": tr("MILESTONE"), "title": tr("Thank you!"), "value": mark, "unit": tr("followers"), "what": "followers",
                    "sub": tr("Now {count} and growing", count=i18n.fmt_int(last[1])), "date": _date(crossed), "when": crossed}
    pk = [(t, int(n)) for t, n in peaks if n]
    if len(pk) >= 2 and pk[-1][1] > max(n for _t, n in pk[:-1]):
        rec = {"kind": "milestone", "kicker": tr("NEW RECORD"), "title": tr("Biggest live yet!"), "value": pk[-1][1],
               "unit": tr("watching at once"), "what": "viewers",
               "sub": tr("Previous best {count}", count=i18n.fmt_int(max(n for _t, n in pk[:-1]))), "date": _date(pk[-1][0]),
               "when": pk[-1][0]}
        if best is None or rec["when"] >= best["when"]:
            best = rec
    return best


# -- captions ---------------------------------------------------------------------------------
def caption(card: dict | None, br: dict, tag: list[str] | None = None) -> str:
    """A drafted caption: one line for the card, the host, the people to tag, the hashtags."""
    host = "@" + br["handle"] if br.get("handle") else br.get("nickname", "")
    kind = (card or {}).get("kind")
    if kind == "gifters":
        line = tr("Thank you to tonight's top gifters on {host}'s live!", host=host)
        tag = tag if tag is not None else ["@" + r["handle"] for r in card["rows"] if r.get("handle")]
    elif kind == "battle":
        said = dict(host=host, mine=i18n.fmt_int(card['left']['score']), theirs=i18n.fmt_int(card['right']['score']), name=card['right']['name'])
        line = {"won": tr("{host} won the battle {mine} to {theirs} against {name}!", **said),
                "lost": tr("{host} lost the battle {mine} to {theirs} against {name}!", **said),
                "draw": tr("{host} drew the battle {mine} to {theirs} against {name}!", **said),
                }.get(card.get("outcome") or "") or tr("{host} played the battle {mine} to {theirs} against {name}!", **said)
    elif kind == "milestone":
        said = dict(host=host, value=i18n.fmt_int(card['value']), unit=card['unit'])
        line = (tr("{host} just hit {value} followers!", **said) if card.get("what") == "followers" else
                tr("{host} just hit {value} watching at once!", **said) if card.get("what") == "viewers" else
                tr("{host} just hit {value} {unit}!", **said)) + f" {card['title']}"
    elif kind == "recap":
        peak, diamonds, gifts = (v for _k, v in card["tiles"][1:4])
        line = tr("{host}'s live in numbers: {peak} peak viewers, {diamonds} diamonds, {gifts} gifts.", host=host, peak=peak, diamonds=diamonds, gifts=gifts)
    else:
        line = tr("From {host}'s live.", host=host)
    parts = [line]
    if tag:
        parts.append(" ".join(dict.fromkeys(tag)))
    if br.get("hashtags"):
        parts.append(" ".join(br["hashtags"]))
    if br.get("credit"):
        parts.append(br["credit"])
    return "\n\n".join(p for p in parts if p)


# -- animation: what a card shows part-way through ---------------------------------------------
def ease(p: float) -> float:
    """Fast start, gentle stop."""
    p = min(1.0, max(0.0, p))
    return 1 - (1 - p) ** 3


def count_at(value: float, p: float, hold: float = 0.2) -> int:
    """A number counting up to `value`, arriving before the end so the final figure can be read."""
    return int(round(value * ease(p / max(0.01, 1 - hold))))


def race_at(gifts: list[tuple[float, str, int]], names: dict[str, str], p: float, top: int = 5, hold: float = 0.2) -> list[dict]:
    """The leaderboard at fraction p of the way through the live.

    gifts: (time, gifter key, diamonds), oldest first. Returns the top rows as
    {key, name, value, rank}; `rank` is a float so rows glide while they change places."""
    if not gifts:
        return []
    t0, t1 = gifts[0][0], gifts[-1][0]
    span = max(1e-6, t1 - t0)
    q = min(1.0, max(0.0, p / max(0.01, 1 - hold)))
    now = t0 + span * q

    def board(at: float) -> list[tuple[str, int]]:
        tot: dict[str, int] = {}
        for t, k, d in gifts:
            if t > at:
                break
            tot[k] = tot.get(k, 0) + d
        return sorted(tot.items(), key=lambda kv: (-kv[1], kv[0]))

    cur = board(now)
    before = {k: i for i, (k, _v) in enumerate(board(now - span * 0.03))}  # where each row was a moment ago
    out = []
    for i, (k, v) in enumerate(cur[:top]):
        was = before.get(k, i + 1.5)
        out.append({"key": k, "name": names.get(k, tr("A viewer")), "value": v, "rank": i + (was - i) * 0.35 if q < 1 else float(i)})
    return out


def battle_at(series: list[tuple[float, int, int]], p: float, hold: float = 0.25) -> tuple[int, int, bool]:
    """(my score, their score, finished) at fraction p of a battle's replay."""
    if not series:
        return 0, 0, True
    q = min(1.0, max(0.0, p / max(0.01, 1 - hold)))
    t0, t1 = series[0][0], series[-1][0]
    at = t0 + (t1 - t0) * q
    prev = series[0]
    for s in series:
        if s[0] > at:
            f = (at - prev[0]) / max(1e-6, s[0] - prev[0])
            return int(prev[1] + (s[1] - prev[1]) * f), int(prev[2] + (s[2] - prev[2]) * f), False
        prev = s
    return series[-1][1], series[-1][2], q >= 1
