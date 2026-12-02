"""Host intelligence: the calculations behind the live helpers and the extra analytics. No Qt here.

Every threshold, window and wording is passed in by the caller from the settings, so nothing in
this file is a fixed choice. Numbers cover what the app saw while it was connected."""
from __future__ import annotations

import statistics
import time
from collections import Counter, defaultdict, deque

from . import i18n, insights, views
from .drill import Section, clock, key_of, name_of
from .views import Chart, Tile, View
from .i18n import N_, ntr, tr

HOUR = 3600.0


# -- 6. net take-home ---------------------------------------------------------------------------
def net_money(diamonds: float, rate: float, platform_pct: float = 0.0, agency_pct: float = 0.0) -> float:
    """What the host keeps: diamonds at their value, less the platform's share, less the agency's fee
    (the fee is taken from what is left after the platform)."""
    gross = float(diamonds) * float(rate)
    after_platform = gross * (1 - min(100.0, max(0.0, platform_pct)) / 100.0)
    return after_platform * (1 - min(100.0, max(0.0, agency_pct)) / 100.0)


def take_home(diamonds: float, rate: float, sym: str, platform_pct: float, agency_pct: float) -> dict:
    gross = diamonds * rate
    after = gross * (1 - platform_pct / 100.0)
    net = net_money(diamonds, rate, platform_pct, agency_pct)
    money, pp, ap = views.money(1, net, sym), f"{platform_pct:g}", f"{agency_pct:g}"
    if platform_pct and agency_pct:
        text = tr("{money} after the platform's {platform}% and the agency's {agency}%", money=money, platform=pp, agency=ap)
    elif platform_pct:
        text = tr("{money} after the platform's {platform}%", money=money, platform=pp)
    elif agency_pct:
        text = tr("{money} after the agency's {agency}%", money=money, agency=ap)
    else:
        text = ""
    return {"gross": gross, "platform": gross - after, "agency": after - net, "net": net, "text": text}


# -- 1. drop alerts ------------------------------------------------------------------------------
class DropWatch:
    """Says when viewers or the chat rate fall by a set share within a set window.

    feed() it readings as they come; it returns a warning dict at most once per cooldown and measure."""

    def __init__(self, share_pct: float = 30.0, window_s: float = 120.0, cooldown_s: float = 300.0,
                 measures: tuple[str, ...] = ("viewers", "chat"), min_base: dict | None = None):
        self.share, self.window, self.cooldown = share_pct / 100.0, max(10.0, window_s), cooldown_s
        self.measures = tuple(measures)
        self.min_base = {"viewers": 20, "chat": 6, **(min_base or {})}  # below this a fall is just noise
        self._viewers: deque = deque()
        self._chat: deque = deque()
        self._last: dict[str, float] = {}

    def _trim(self, q: deque, now: float, keep: float) -> None:
        while q and q[0][0] < now - keep:
            q.popleft()

    def viewers(self, ts: float, n: int) -> dict | None:
        self._viewers.append((ts, int(n)))
        self._trim(self._viewers, ts, self.window)
        if "viewers" not in self.measures or len(self._viewers) < 2:
            return None
        peak = max(v for _t, v in self._viewers)
        return self._check("viewers", ts, peak, n, tr("Viewers fell from {peak} to {n}", peak=i18n.fmt_int(peak), n=i18n.fmt_int(int(n))))

    def comment(self, ts: float) -> dict | None:
        """Note one comment; compares the last half-window's chat with the half before it."""
        self._chat.append((ts, 1))
        self._trim(self._chat, ts, self.window * 2)
        if "chat" not in self.measures:
            return None
        return self.tick(ts)

    def tick(self, ts: float) -> dict | None:
        """Call now and then even when nobody chats, so a chat that stops dead is noticed."""
        if "chat" not in self.measures:
            return None
        self._trim(self._chat, ts, self.window * 2)
        before = sum(1 for t, _n in self._chat if t < ts - self.window)
        after = sum(1 for t, _n in self._chat if t >= ts - self.window)
        return self._check("chat", ts, before, after, tr("Chat slowed from {before} to {after} comments in {window} s", before=before, after=after, window=int(self.window)))

    def _check(self, what: str, ts: float, base: float, cur: float, text: str) -> dict | None:
        if base < self.min_base.get(what, 1) or base <= 0:
            return None
        fall = (base - cur) / base
        if fall < self.share or ts - self._last.get(what, -1e18) < self.cooldown:
            return None
        self._last[what] = ts
        return {"kind": "drop", "measure": what, "fall": fall, "text": tr("{text} ({pct} down)", text=text, pct=f"{fall:.0%}"), "ts": ts}  # i18n: {text} is a whole sentence, "Viewers fell from 120 to 60"


# -- 17. spam and repeats ------------------------------------------------------------------------
class RepeatFilter:
    """Spots a message repeated too often: the same text from one person, or from anyone."""

    def __init__(self, repeats: int = 3, window_s: float = 60.0):
        self.repeats, self.window = max(2, int(repeats)), max(5.0, window_s)
        self._seen: deque = deque()

    def is_repeat(self, ts: float, user_key: str, text: str) -> bool:
        """True when this message makes `repeats` or more of the same text inside the window."""
        norm = " ".join(str(text or "").lower().split())
        if not norm:
            return False
        while self._seen and self._seen[0][0] < ts - self.window:
            self._seen.popleft()
        self._seen.append((ts, user_key, norm))
        same = sum(1 for _t, _u, n in self._seen if n == norm)
        return same >= self.repeats


def warn_hit(text: str, words: list[str]) -> str:
    """The first of the user's own warn words found in the text ('' when none). Whole words only."""
    import re
    low = str(text or "").lower()
    for w in words:
        w = str(w).strip().lower()
        if w and re.search(r"(?<!\w)" + re.escape(w) + r"(?!\w)", low, flags=re.UNICODE):
            return w
    return ""


# -- 9. a goal that raises itself ------------------------------------------------------------------
def next_goal(target: int, value: int, step_pct: float = 25.0, cap: int = 0) -> int:
    """The new target once the old one is reached: up by `step_pct`, rounded to a tidy number, never
    past `cap` (0 = no cap). Returns the same target when it is not reached or cannot rise."""
    if target <= 0 or value < target:
        return target
    new = target
    while new <= value:
        raw = new * (1 + max(1.0, step_pct) / 100.0)
        mag = 10 ** max(0, len(str(int(raw))) - 2)
        nxt = int(-(-raw // mag) * mag)
        if nxt <= new:
            nxt = new + mag
        new = nxt
        if cap and new >= cap:
            return max(target, cap)
    return new


# -- 21. gift tiers ---------------------------------------------------------------------------
def tiers(text: str) -> list[int]:
    """'100, 1000 5000' -> [100, 1000, 5000]."""
    import re
    out = sorted({int(x) for x in re.findall(r"\d+", str(text or "")) if int(x) > 0})
    return out


def tier_of(diamonds: int, levels: list[int]) -> int:
    """The highest tier a gift reaches (0 when it reaches none)."""
    hit = [t for t in levels if diamonds >= t]
    return hit[-1] if hit else 0


# -- 3. battle gap --------------------------------------------------------------------------------
def battle_gap(series: list[tuple[float, int, int]], now: float, ends: float, final_window: float = 30.0,
               rate_window: float = 30.0) -> dict:
    """Where a battle stands for the host: the gap, how fast each side is scoring, and whether the
    closing seconds have begun. series: (time, my score, their score), oldest first."""
    if not series:
        return {"gap": 0, "leading": None, "my_rate": 0.0, "their_rate": 0.0, "final": False, "left": 0.0, "needed": 0.0}
    _t, mine, theirs = series[-1]
    base = next((s for s in reversed(series) if s[0] <= now - rate_window), series[0])
    span = max(1.0, series[-1][0] - base[0])
    my_rate, their_rate = (mine - base[1]) / span * 60, (theirs - base[2]) / span * 60
    left = max(0.0, ends - now) if ends else 0.0
    gap = mine - theirs
    # to finish level from behind, the host must outscore the other side by the gap in the time left
    needed = (-gap / left * 60 + their_rate) if (gap < 0 and left > 0) else 0.0
    return {"gap": gap, "leading": None if gap == 0 else gap > 0, "my_rate": max(0.0, my_rate), "their_rate": max(0.0, their_rate),
            "final": bool(ends) and 0 < left <= final_window, "left": left, "needed": max(0.0, needed)}


def gap_text(g: dict) -> str:
    if g["leading"] is None:
        lead = tr("Level")  # i18n: a battle where both sides have the same score
    elif g["leading"]:
        lead = tr("Ahead by {gap}", gap=i18n.fmt_int(abs(g['gap'])))
    else:
        lead = tr("Behind by {gap}", gap=i18n.fmt_int(abs(g['gap'])))
    bits = [lead, tr("you {my_rate} a min · them {their_rate} a min", my_rate=i18n.fmt_num(g['my_rate'], 0), their_rate=i18n.fmt_num(g['their_rate'], 0))]
    if g["needed"]:
        bits.append(tr("need {needed} a min to draw level", needed=i18n.fmt_num(g['needed'], 0)))
    return " · ".join(bits)


# -- 4. digest after a live -------------------------------------------------------------------
def live_digest(b: dict, before: list[dict], moments: int = 5, drops: int = 3, supporters: int = 5,
                drop_pct: float = 20.0) -> dict:
    """What to take from one live: its top moments, where viewers left, who was new among the top
    gifters, and a short list of things to do. `before`: the host's earlier lives, oldest first."""
    a = b.get("a") or {}
    start = b.get("start") or a.get("start") or 0
    tops = [{"at": h["ts"] - start, "ts": h["ts"], "label": insights.label_of(h), "detail": insights.detail_of(h)} for h in (a.get("highlights") or [])[:moments]]
    series = [(s["t"], s["viewers"]) for s in a.get("series") or [] if s.get("viewers")]
    falls = []
    for (t0, v0), (t1, v1) in zip(series, series[1:]):
        if v0 >= 20 and (v0 - v1) / v0 * 100 >= drop_pct:
            falls.append({"at": t1 - start, "ts": t1, "from": v0, "to": v1, "pct": (v0 - v1) / v0 * 100})
    falls.sort(key=lambda f: -(f["from"] - f["to"]))
    known = set()
    for old in before:
        known.update(key_of(r) for r in (old.get("a") or {}).get("top_gifters") or [])
    top = (a.get("top_gifters") or [])[:supporters]
    new_top = [r for r in top if key_of(r) not in known]
    typical = statistics.median([int((x.get("a") or {}).get("diamonds") or 0) for x in before[-10:]]) if before else 0
    d = int(a.get("diamonds") or 0)
    acts = []
    if new_top:
        acts.append(tr("Thank the new top gifters by name next live: {names}.", names=", ".join(name_of(r) for r in new_top[:3])))
    if falls[:drops]:
        f = falls[0]
        acts.append(tr("Look at what happened {clock} in: viewers fell from {value} to {to}.", clock=clock(f['at']), value=i18n.fmt_int(f['from']), to=i18n.fmt_int(f['to'])))
    if tops:
        acts.append(tr("Clip the moment at {clock} ({label}: {detail}).", clock=clock(tops[0]['at']), label=tops[0]['label'].lower(), detail=tops[0]['detail']))
    if typical and d < typical * 0.6:
        acts.append(tr("This live brought {d} diamonds against your usual {typical}: compare its day, time and length with your best ones.", d=i18n.fmt_int(d), typical=i18n.fmt_int(int(typical))))
    elif typical and d > typical * 1.4:
        acts.append(tr("This live beat your usual ({d} against {typical} diamonds): repeat its day, time and format.", d=i18n.fmt_int(d), typical=i18n.fmt_int(int(typical))))
    wb = views.win_back(before + [b]).tables
    if wb and wb[0].rows:
        acts.append(ntr("{n} regular gifter has gone quiet: see Analytics → Gifters → Win back.",
                        "{n} regular gifters have gone quiet: see Analytics → Gifters → Win back.", len(wb[0].rows)))
    head = tr("{d} diamonds from {value} gifters · peak {value2} viewers · {hours} live", d=i18n.fmt_int(d), value=i18n.fmt_int(int(a.get('gifters') or 0)), value2=i18n.fmt_int(int(a.get('peak_viewers') or 0)), hours=views._hours(views._dur(b)))
    return {"headline": head, "moments": tops, "drops": falls[:drops], "new_top": new_top, "actions": acts[:5], "start": start}


def digest_text(d: dict, who: str) -> str:
    """The digest as plain text (for a file, a note or a phone alert)."""
    out = [tr("After the live · {who} · {strftime}", who=who, strftime=i18n.strftime('%a %d %b %Y, %H:%M', d['start'])), d["headline"], ""]
    if d["moments"]:
        out += [tr("Top moments")] + [f"  {clock(m['at'])}  {m['label']}: {m['detail']}" for m in d["moments"]] + [""]
    if d["drops"]:
        out += [tr("Biggest drop-offs")] + ["  " + tr("{clock}  viewers {before} to {after} ({pct}% down)", clock=clock(f['at']), before=i18n.fmt_int(f['from']),
                                                      after=i18n.fmt_int(f['to']), pct=f"{f['pct']:.0f}") for f in d["drops"]] + [""]
    if d["new_top"]:
        out += [tr("New among your top gifters")] + ["  " + tr("{name}  {diamonds} diamonds", name=name_of(r), diamonds=i18n.fmt_int(int(r['diamonds'])))
                                                     for r in d["new_top"]] + [""]
    if d["actions"]:
        out += [tr("Suggested")] + [f"  {i}. {a}" for i, a in enumerate(d["actions"], 1)]  # i18n: the heading of a list of things to do
    return "\n".join(out).rstrip() + "\n"


# -- 19. forecast ---------------------------------------------------------------------------------
def forecast(broadcasts: list[dict], planned_hours: float, rate: float, sym: str, lookback: int = 12,
             platform_pct: float = 0.0, agency_pct: float = 0.0) -> View:
    """A simple estimate of diamonds for the hours you plan to go live, from your recent lives."""
    bl = [b for b in views._ordered(broadcasts) if views._dur(b) >= 600][-max(3, lookback):]
    v = View("forecast", tr("What can I expect from the hours I plan?"))
    if len(bl) < 3:
        v.answer = [tr("This needs at least three saved lives of ten minutes or more.")]
        return v
    rates = sorted(int((b.get("a") or {}).get("diamonds") or 0) / (views._dur(b) / HOUR) for b in bl)
    med = statistics.median(rates)
    lo, hi = rates[len(rates) // 4], rates[min(len(rates) - 1, (len(rates) * 3) // 4)]
    est, e_lo, e_hi = med * planned_hours, lo * planned_hours, hi * planned_hours
    v.tiles = [Tile(tr("Planned"), tr("{planned_hours:g} hours", planned_hours=planned_hours), tr("set in Settings → Goals & reports"), "clock", "accent"),
               Tile(tr("Estimate"), i18n.fmt_num(est, 0), tr("diamonds"), "sparkles", "warning"),
               Tile(tr("Likely range"), tr("{e_lo} to {e_hi}", e_lo=i18n.fmt_num(e_lo, 0), e_hi=i18n.fmt_num(e_hi, 0)), tr("the middle half of your lives"), "trending-up", "info"),
               Tile(tr("Take-home"), views.money(1, net_money(est, rate, platform_pct, agency_pct), sym), tr("estimate"), "trending-up", "success")]
    v.answer = [tr("An estimate: about {est} diamonds for {planned_hours:g} hours live, likely between {e_lo} and {e_hi}.", est=i18n.fmt_num(est, 0), planned_hours=planned_hours, e_lo=i18n.fmt_num(e_lo, 0), e_hi=i18n.fmt_num(e_hi, 0)),
                tr("It is based on your last {count} lives, which brought a middle rate of {med} diamonds an hour.", count=len(bl), med=i18n.fmt_num(med, 0))]
    v.chart = Chart("bars", [(i18n.strftime("%d %b", b["start"]),
                              round(int((b.get("a") or {}).get("diamonds") or 0) / (views._dur(b) / HOUR))) for b in bl], tr("Diamonds an hour in the lives it is based on"))
    v.note = tr("An estimate from past lives, not a promise: one big gifter or one quiet night moves it a lot.")
    return v


# -- 12 and 13. posts and the live that follows ------------------------------------------------------
# the names are keys here (rows are grouped by them): tr(name) where shown. _GAP_SHORT: the same, short, under a bar
GAPS = [(N_("under 1 hour"), 0, 1), (N_("1 to 3 hours"), 1, 3), (N_("3 to 6 hours"), 3, 6), (N_("6 to 12 hours"), 6, 12), (N_("12 to 24 hours"), 12, 24),
        (N_("1 to 2 days"), 24, 48)]
_GAP_SHORT = {"under 1 hour": N_("under 1h"), "1 to 3 hours": N_("1 to 3h"), "3 to 6 hours": N_("3 to 6h"), "6 to 12 hours": N_("6 to 12h"),
              "12 to 24 hours": N_("12 to 24h"), "1 to 2 days": N_("1 to 2 days")}


def posts_to_lives(posts: list[dict], broadcasts: list[dict], window_h: float = 24.0, norm_lives: int = 10, min_sample: int = 2) -> View:
    """For each post, how the next live after it compared with the host's usual; and which gap
    between posting and going live has gone best."""
    bl = [b for b in views._ordered(broadcasts) if views._dur(b) >= 600]
    v = View("postlive", tr("Do posts lift the next live?"))
    rate = lambda b: int((b.get("a") or {}).get("diamonds") or 0) / (views._dur(b) / HOUR)  # noqa: E731
    t = Section(tr("Each post and the live that followed"), [tr("Posted"), tr("Post"), tr("Live started"), tr("Gap"), tr("Diamonds an hour"), tr("Your usual then"), tr("Against usual")])
    by_gap: dict[str, list[float]] = defaultdict(list)
    used = 0
    for p in sorted(posts, key=lambda p: p.get("created_ts") or 0):
        ts = p.get("created_ts")
        if not ts:
            continue
        nxt = next((b for b in bl if b["start"] >= ts and b["start"] - ts <= window_h * HOUR), None)
        if nxt is None:
            continue
        earlier = [rate(b) for b in bl if b["start"] < nxt["start"]][-norm_lives:]
        if len(earlier) < 2:
            continue
        usual = statistics.median(earlier)
        if usual <= 0:
            continue
        lift = rate(nxt) / usual - 1
        gap_h = (nxt["start"] - ts) / HOUR
        used += 1
        label = next((g for g, lo, hi in GAPS if lo <= gap_h < hi), GAPS[-1][0])
        by_gap[label].append(lift)
        t.rows.append([i18n.strftime("%a %d %b %H:%M", ts), " ".join(str(p.get("title") or tr("(no caption)")).split())[:60],
                       i18n.strftime("%a %d %b %H:%M", nxt["start"]), tr("{hours} h", hours=i18n.fmt_num(gap_h, 1)), i18n.fmt_num(rate(nxt), 0), i18n.fmt_num(usual, 0), f"{lift:+.0%}"])
        t.when.append(nxt["start"] + 1)
        t.people.append(None)
    if not used:
        v.answer = [tr("No post was followed by a live within {window_h:g} hours with enough earlier lives to compare against.", window_h=window_h)]
        return v
    t.rows.reverse()
    t.when.reverse()
    g = Section(tr("By the gap between posting and going live"), [tr("Gap"), tr("Posts"), tr("Next live against usual"), tr("Enough to go on?")])
    best = None
    bars = []
    for label, _lo, _hi in GAPS:
        if label in by_gap:
            lifts = by_gap[label]
            avg = statistics.fmean(lifts)
            enough = len(lifts) >= min_sample
            pct = f"{avg:+.0%}"
            g.rows.append([tr(label), len(lifts), pct, tr("yes") if enough else tr("no, only {count}", count=len(lifts))])
            bars.append((tr(_GAP_SHORT[label]), max(0, round(float(pct.strip('%+')) if pct[0] != '-' else 0))))
            if enough and (best is None or avg > best[1]):
                best = (label, avg, len(lifts))
    all_lifts = [x for xs in by_gap.values() for x in xs]
    avg_all = statistics.fmean(all_lifts)
    v.tiles = [Tile(tr("Posts with a live after"), i18n.fmt_int(used), tr("within {window_h:g} hours", window_h=window_h), "film", "info"),
               Tile(tr("Next live, on average"), f"{avg_all:+.0%}", tr("against your usual"), "trending-up", "success" if avg_all >= 0 else "warning")]
    v.answer = [tr("Lives that started within {window_h:g} hours of a post ran {avg_all:+.0%} against your usual diamonds an hour, over {used} posts.", window_h=window_h, avg_all=avg_all, used=used)]
    if best:
        v.answer.append(tr("Best gap so far: {best0} ({best1:+.0%}, from {best2} posts).", best0=tr(best[0]), best1=best[1], best2=best[2]))
    else:
        v.answer.append(tr("No gap has {min_sample} or more posts yet, so there is no best gap to name.", min_sample=min_sample))
    v.chart = Chart("bars", bars,
                    tr("Lift of the next live, % above usual (bars at 0 are at or below usual)"))
    v.tables = [g, t]
    v.note = (tr("'Your usual' is the middle diamonds an hour of the {norm_lives} lives before. A pattern in {used} posts is not proof that the post caused it.", norm_lives=norm_lives, used=used))
    return v


# -- 15 and 16. a rival -------------------------------------------------------------------------
def rival(me: str, mine: list[dict], them: str, theirs: list[dict], rate_of, measures: list[str] | None = None) -> View:
    """One watched host against another on the same measures, and the gifters seen in their room but never in mine."""
    v = View("rival", tr("How do I compare with @{them}?", them=them))
    if not mine or not theirs:
        v.answer = [tr("Both hosts need saved lives in this period. Pick a rival that this app watches (Settings → Goals & reports).")]
        return v
    a, b = views.headline(mine), views.headline(theirs)
    ra, sa = rate_of(me)
    rb, sb = rate_of(them)
    rows = [("lives", tr("Lives"), i18n.fmt_int(a['lives']), i18n.fmt_int(b['lives']), a["lives"], b["lives"]),
            ("hours", tr("Hours live"), i18n.fmt_num(a['seconds'] / HOUR, 1), i18n.fmt_num(b['seconds'] / HOUR, 1), a["seconds"], b["seconds"]),
            ("diamonds", tr("Diamonds"), i18n.fmt_int(a['diamonds']), i18n.fmt_int(b['diamonds']), a["diamonds"], b["diamonds"]),
            # money in two currencies cannot be ranked: with different symbols the diamonds decide who is ahead
            ("value", tr("Estimated value"), views.money(a["diamonds"], ra, sa), views.money(b["diamonds"], rb, sb),
             a["diamonds"] * ra if sa == sb else a["diamonds"], b["diamonds"] * rb if sa == sb else b["diamonds"]),
            ("rate", tr("Diamonds an hour"), i18n.fmt_num(a['diamonds_per_hour'], 0), i18n.fmt_num(b['diamonds_per_hour'], 0), a["diamonds_per_hour"], b["diamonds_per_hour"]),
            ("gifters", tr("Gifters"), i18n.fmt_int(a['gifters']), i18n.fmt_int(b['gifters']), a["gifters"], b["gifters"]),
            ("peak", tr("Peak viewers"), i18n.fmt_int(a['peak']), i18n.fmt_int(b['peak']), a["peak"], b["peak"]),
            ("viewers", tr("Average viewers"), i18n.fmt_int(a['avg_viewers']), i18n.fmt_int(b['avg_viewers']), a["avg_viewers"], b["avg_viewers"]),
            ("comments", tr("Comments"), i18n.fmt_int(a['comments']), i18n.fmt_int(b['comments']), a["comments"], b["comments"]),
            ("follows", tr("New follows"), i18n.fmt_int(a['follows']), i18n.fmt_int(b['follows']), a["follows"], b["follows"])]
    keep = set(measures) if measures else {r[0] for r in rows}
    t = Section(tr("Side by side"), [tr("Measure"), f"@{me}", f"@{them}", tr("Ahead")])
    wins = 0
    for key, label, x, y, nx, ny in rows:
        if key not in keep:
            continue
        # i18n: neither host is ahead on this measure
        ahead = tr("level") if nx == ny else (f"@{me}" if nx > ny else f"@{them}")
        wins += nx > ny
        t.rows.append([label, x, y, ahead])
    v.answer = [tr("You are ahead on {wins} of {count} measures.", wins=wins, count=len(t.rows))]
    if b["diamonds_per_hour"] and a["diamonds_per_hour"]:
        ratio = a["diamonds_per_hour"] / b["diamonds_per_hour"]
        v.answer.append(tr("Your diamonds an hour are {ratio} times theirs.", ratio=i18n.fmt_num(ratio, 1)) if ratio >= 1 else tr("Their diamonds an hour are {ratio} times yours.", ratio=i18n.fmt_num(1 / ratio, 1)))
    # gifters in their room who have never been seen in mine
    seen_mine = set()
    for x in mine:
        seen_mine.update(views._people(x))
    gave: Counter = Counter()
    users: dict[str, dict] = {}
    for x in theirs:
        for e, k, d in views._gifts(x):
            if k:
                gave[k] += d
                users[k] = views._user(e)
    only = Section(tr("Gifters in @{them}'s lives never seen in yours", them=them), [tr("Gifter"), tr("Gave @{them}", them=them)])
    for k, d in gave.most_common():
        if k not in seen_mine:
            only.rows.append([name_of(users[k]), i18n.fmt_int(d)])
            only.people.append(users[k])
    if gave:
        v.answer.append(tr("{count} of their {count2} gifters have never been seen in your lives.", count=i18n.fmt_int(len(only.rows)), count2=i18n.fmt_int(len(gave))))
    v.tiles = [Tile(tr("Ahead on"), tr("{wins} of {count}", wins=wins, count=len(t.rows)), tr("measures"), "trending-up", "success"),
               Tile(tr("Their gifters new to you"), i18n.fmt_int(len(only.rows)), tr("of {count}", count=i18n.fmt_int(len(gave))), "crown", "warning")]
    v.chart = Chart("bars", [(f"@{me}", round(a["diamonds_per_hour"])), (f"@{them}", round(b["diamonds_per_hour"]))], tr("Diamonds an hour"))
    v.tables = [t, only]
    v.note = tr("Only hosts this app watches can be compared, and only over lives it saved for both.")
    return v


# -- 10. a supporter's usual hours ---------------------------------------------------------------
def usual_hours(broadcasts: list[dict], who: dict) -> list[tuple[int, int]]:
    """(hour of the day 0-23, diamonds) for one gifter, biggest first: when they usually give."""
    from .drill import same
    by: Counter = Counter()
    for b in broadcasts:
        for e in b.get("events") or []:
            if e.get("t") == "gift" and same(e.get("user"), who):
                by[time.localtime(e["ts"]).tm_hour] += int(e.get("diamonds") or 0)
    return by.most_common()


def hours_text(hours: list[tuple[int, int]]) -> str:
    if not hours:
        return ""
    total = sum(d for _h, d in hours) or 1
    top = hours[:2]
    pct = f"{sum(d for _h, d in top) / total:.0%}"
    if len(top) == 1:
        return tr("Usually gives around {hour} ({pct} of their diamonds).", hour=f"{top[0][0]:02d}:00", pct=pct)
    return tr("Usually gives around {first} and {second} ({pct} of their diamonds).", first=f"{top[0][0]:02d}:00", second=f"{top[1][0]:02d}:00", pct=pct)


# -- 11. a message for someone gone quiet ----------------------------------------------------------
def winback_message(template: str, user: dict, host: str, days: int | None = None) -> str:
    """Fill the user's own template. Known fields: {name} {username} {host} {days}. Unknown ones are left as typed."""
    class _Keep(dict):
        def __missing__(self, k):
            return "{" + k + "}"
    name = (user.get("nickname") or "").strip() or (user.get("handle") or tr("there", ctx="in place of a name"))  # i18n: stands where a person's name would go in a message when nobody knows the name, as in "Hi there, we have missed you": use your word for "friend" or leave a neutral word that reads well after a greeting
    return str(template or "").format_map(_Keep(name=name, username="@" + (user.get("handle") or ""), host=host, days="" if days is None else days)).strip()


# -- 14. diamonds for every viewer hour -----------------------------------------------------------
def add_per_viewer_hour(grid: list[list[dict]]) -> None:
    """Add 'diamonds_per_viewer_hour' to each cell of insights.best_times()'s grid: what an hour of
    one viewer's attention brought. 0 where no viewer counts were saved."""
    for row in grid:
        for c in row:
            vh = c.get("avg_viewers", 0) * (c.get("minutes", 0) / 60.0)
            c["diamonds_per_viewer_hour"] = c["diamonds"] / vh if vh > 0 else 0.0
