"""The report of one live, to send to the host. No Qt here.

`build(db, dp, settings, broadcast)` gives the same report three ways: a web page in one file (no scripts,
nothing fetched from anywhere, light background, prints to PDF from any browser), plain text for pasting
into a chat app, and a title. It says how the live went (when, how long, viewers, diamonds, what the host
keeps when take-home is switched on, new followers, comments), who to thank, the best moments, what to
repeat, and how the live compared with the account's usual.

Every name, gift name and comment in it was typed by a stranger. All of it goes through `esc` on its way
into the page, and the page forbids scripts and outside files to the browser as well, so nothing a viewer
called themselves can run or load anything on the host's device.

Numbers are only what the app saw while it was connected. What it does not know is called "unknown" or
"not enough yet", never guessed. Nothing is added that says which program made the report.
"""
from __future__ import annotations

import html
import statistics
import time
from pathlib import Path

from . import i18n
from .i18n import tr, ntr, N_

USUAL_LIVES = 10      # "your usual" is the middle value of up to this many lives before
USUAL_MIN = 3         # with fewer earlier lives than this there is no usual yet
TOP_GIVERS = 10
LIST_LIMIT = 20       # names shown in each thank-you list, then "and N more"
BIG_GIFTS = 5
GUEST_LIMIT = 10


def esc(v) -> str:
    """Text made safe to stand anywhere in the page (between tags or inside a quoted attribute)."""
    return html.escape(" ".join(str(v if v is not None else "").split()), quote=True)


def _n(v) -> str:
    return i18n.fmt_int(int(v)) if isinstance(v, (int, float)) and v is not None else tr("unknown")


def _length(seconds: float) -> str:
    return i18n.fmt_duration(seconds)


def _clock(seconds: float) -> str:
    s = max(0, int(seconds))
    return f"{s // 3600}:{s % 3600 // 60:02d}:{s % 60:02d}" if s >= 3600 else f"{s // 60}:{s % 60:02d}"


def _account(db, b: dict) -> dict | None:
    acc = db.account(b["account_id"]) if b.get("account_id") is not None else None
    if acc is None and b.get("handle"):
        acc = db.account(handle=b["handle"])
    return acc


def _mention(p: dict) -> str:
    name, handle = p.get("name") or "", p.get("handle") or ""
    if handle and name and name != f"@{handle}":
        return f"{name} (@{handle})"
    return f"@{handle}" if handle else (name or tr("A viewer"))


def _simple_thanks(live: dict, history: list[dict], top: int) -> dict:
    """The thank-you list from the gifter boards alone, for when the thanks module is not there."""
    def rows(a: dict) -> list[dict]:
        return (a or {}).get("top_gifters") or []

    def key(r: dict) -> str:
        return str(r.get("id") or "") or "@" + str(r.get("handle") or "").lower()
    mine = [r for r in rows(live.get("a")) if (r.get("nickname") or r.get("handle"))]
    seen: dict[str, int] = {}
    for i, h in enumerate(history):
        for r in rows(h.get("a")):
            seen[key(r)] = i

    def person(r: dict, **more) -> dict:
        nick, handle = " ".join(str(r.get("nickname") or "").split()), str(r.get("handle") or "").lstrip("@")
        return {"name": nick or (f"@{handle}" if handle else ""), "handle": handle, "id": str(r.get("id") or ""),
                "diamonds": int(r.get("diamonds") or 0), **more}
    out = {"top": [person(r, gifts=int(r.get("gifts") or 0), sent="") for r in mine[:top]], "first_time": [], "back": [],
           "streak": [], "followers": [], "guests": [], "history_lives": len(history), "unnamed": 0,
           "diamonds": sum(int(r.get("diamonds") or 0) for r in rows(live.get("a"))), "gifters": len(rows(live.get("a")))}
    if history:
        for r in mine:
            if key(r) not in seen:
                out["first_time"].append(person(r))
            elif len(history) - 1 - seen[key(r)] >= 3:
                out["back"].append(person(r, missed=len(history) - 1 - seen[key(r)], before=0))
    return out


def thank_list(live: dict, history: list[dict], top: int = TOP_GIVERS) -> dict:
    try:
        from . import thanks
        return thanks.thank_you(live, history, top)
    except Exception:  # noqa: BLE001 - the report is still worth sending with the simple list
        return _simple_thanks(live, history, top)


def _usual(before: list[dict], this: dict) -> list[dict]:
    """[{label, now, usual, text}] for the measures that can be compared; [] when there is no usual yet."""
    last = [b for b in before if (b.get("end") or 0) - (b.get("start") or 0) >= 300][-USUAL_LIVES:]
    if len(last) < USUAL_MIN:
        return []

    def val(b: dict, k: str):
        if k == "seconds":
            return (b.get("end") or 0) - (b.get("start") or 0)
        v = (b.get("a") or {}).get(k)
        return v if isinstance(v, (int, float)) else None
    out = []
    for k, label, fmt in (("diamonds", tr("Diamonds"), _n), ("peak_viewers", tr("Peak viewers"), _n), ("avg_viewers", tr("Average viewers"), _n),
                          ("seconds", tr("Length"), _length), ("comments", tr("Comments"), _n), ("follows", tr("New followers"), _n)):
        now = val(this, k)
        vals = [v for v in (val(b, k) for b in last) if v is not None]
        if now is None or len(vals) < USUAL_MIN:
            continue
        med = statistics.median(vals)
        if med > 0:
            pct = (now - med) / med * 100
            how = tr("about the same as usual") if abs(pct) < 5 else (tr("{pct}% above usual", pct=i18n.fmt_num(abs(pct), 0)) if pct > 0 else tr("{pct}% below usual", pct=i18n.fmt_num(abs(pct), 0)))
        else:
            how = tr("above usual") if now else tr("the same as usual")
        out.append({"label": label, "now": fmt(now), "usual": fmt(med), "text": how, "lives": len(vals)})
    return out


def facts(db, dp, settings, broadcast: dict) -> dict:
    """Everything the report says, as plain values (the page and the text are both written from this)."""
    from . import analytics, hostdata, hostintel, replay, views
    from .logic import who as who_text
    b = dict(broadcast)
    acc = _account(db, b)
    handle = (acc or {}).get("handle") or b.get("handle") or ""
    ov = (acc or {}).get("overrides") or {}
    if "a" in b and b.get("events") is not None:
        a, events = b["a"], b["events"]
    else:
        a, events = hostdata.load_broadcast(b)
    start = a.get("start") or b.get("start") or 0
    end = a.get("end") or b.get("end") or start
    rate, sym = float(settings.get("insights.diamond_value", ov)), str(settings.get("insights.currency", ov) or "$")
    this = {"start": start, "end": end, "title": b.get("title") or "", "key": b.get("key") or "", "events": events, "a": a,
            "open": False}
    before: list[dict] = []
    if acc is not None:
        before = [x for x in hostdata.broadcasts(db, acc["id"], 60, keep=lambda s, _e: s < (b.get("start") or start) - 1)
                  if not x.get("open")]
    s = analytics.live_summary(this, rate)
    t = s["totals"]
    d = int(t["diamonds"] or 0)
    recap = [(tr("Length"), _length(t["duration"])),
             (tr("Peak viewers"), _n(t["peak_viewers"]) if t.get("peak_viewers") else tr("unknown")),
             (tr("Average viewers"), _n(t["avg_viewers"]) if t.get("avg_viewers") else tr("unknown")),
             (tr("Diamonds"), _n(d)),
             (tr("Estimated value"), views.money(d, rate, sym)),
             (tr("New followers"), _n(t["follows"])),
             (tr("Comments"), _n(t["comments"])),
             (tr("People who gave"), _n(t["gifters"]))]
    money_note = tr("Estimated value counts one diamond as {value}.", value=f"{sym}{rate:g}")
    if settings.get("money.take_home", ov):
        p, g = float(settings.get("money.platform_pct", ov) or 0), float(settings.get("money.agency_pct", ov) or 0)
        th = hostintel.take_home(d, rate, sym, p, g)
        recap.insert(5, (tr("Take-home"), views.money(1, th["net"], sym)))
        cut = dict(p=f"{p:g}", g=f"{g:g}")
        money_note += " " + (tr("Take-home is what is left after the platform's {p}% and the agency's {g}%.", **cut) if p and g else
                             tr("Take-home is what is left after the platform's {p}%.", **cut) if p else
                             tr("Take-home is what is left after the agency's {g}%.", **cut) if g else
                             tr("Take-home has no share taken off: none is set."))
    ty = thank_list(this, before)
    items = replay.build_timeline(events, start)
    marks = replay.markers(items, top_gifts=BIG_GIFTS)
    gifts = [m for m in marks if m["kind"] == "gift"]
    guests = [m for m in marks if m["kind"] == "guest"]
    ended = [m for m in marks if m["kind"] == "battle" and m.get("ended")]
    battles = ended or [m for m in marks if m["kind"] == "battle"]
    rep = views.repeat(before + [this])
    return {"who": who_text((acc or {}).get("nickname") or b.get("nickname"), handle) if handle else tr("This live"),
            "handle": handle, "start": start, "end": end, "live_title": " ".join(str(b.get("title") or "").split()),
            "recap": recap, "money_note": money_note, "thanks": ty,
            "gifts": gifts, "guests": guests, "battles": battles,
            "repeat": list(rep.answer), "repeat_note": rep.note if rep.tiles else "",
            "usual": _usual(before, this), "earlier": len(before)}


def _when(f: dict) -> str:
    a, z = time.localtime(f["start"]), time.localtime(f["end"])
    return tr("{start} to {end}", start=i18n.strftime('%A %d %B %Y, %H:%M', a), end=time.strftime('%H:%M', z))


def title_of(f: dict) -> str:
    return tr("Live report · {who} · {date}", who=f['who'], date=i18n.strftime('%d %b %Y', f['start']))


def _people(rows: list[dict], line=None) -> list[str]:
    shown = [line(p) if line else _mention(p) for p in rows[:LIST_LIMIT]]
    if len(rows) > LIST_LIMIT:
        shown.append(tr("and {count} more", count=i18n.fmt_int(len(rows) - LIST_LIMIT)))
    return shown


def _thanks_groups(ty: dict) -> list[tuple[str, list[str]]]:
    """The thank-you lists that have somebody in them, as (heading, lines)."""
    out = []
    if ty["top"]:
        out.append((tr("Top givers"), [
            tr("{rank}. {who}: {diamonds} diamonds ({sent})", rank=i, who=_mention(p), diamonds=i18n.fmt_int(p['diamonds']), sent=p['sent'])
            if p.get("sent") else tr("{rank}. {who}: {diamonds} diamonds", rank=i, who=_mention(p), diamonds=i18n.fmt_int(p['diamonds']))
            for i, p in enumerate(ty["top"], 1)]))
    if ty["first_time"]:
        out.append((tr("Gave for the first time"), _people(ty["first_time"], lambda p: tr(
            "{who}: {diamonds} diamonds", who=_mention(p), diamonds=i18n.fmt_int(p['diamonds'])))))
    if ty["back"]:
        out.append((tr("Back after missing lives"), _people(ty["back"], lambda p: tr(
            "{who}: {diamonds} diamonds, missed {missed} lives", who=_mention(p), diamonds=i18n.fmt_int(p['diamonds']), missed=p.get('missed', 0)))))
    if ty.get("streak"):
        out.append((tr("Giving live after live"), _people(ty["streak"], lambda p: tr(
            "{who}: {lives} lives in a row", who=_mention(p), lives=p['lives']))))
    return out


def _thanks_note(ty: dict) -> str:
    n = ty.get("history_lives") or 0
    if not n:
        return tr("This is the first saved live of this account, so nobody can be called first-time or back yet.")
    return ntr("First-time and back are judged against the {n} saved live before this one, not against lives that were not saved.",
               "First-time and back are judged against the {n} saved lives before this one, not against lives that were not saved.", n)


def _moment_groups(f: dict) -> list[tuple[str, list[str]]]:
    out = []
    if f["gifts"]:
        out.append((tr("Biggest gifts"), [f"{_clock(m['pos'])}  {m['label']}" for m in sorted(f["gifts"], key=lambda m: m["pos"])]))
    if f["battles"]:
        out.append((tr("Battles"), [f"{_clock(m['pos'])}  {m['label']}" for m in f["battles"]]))
    if f["guests"]:
        g = [f"{_clock(m['pos'])}  {m['label']}" for m in f["guests"][:GUEST_LIMIT]]
        if len(f["guests"]) > GUEST_LIMIT:
            g.append(tr("and {count} more guest arrivals", count=i18n.fmt_int(len(f['guests']) - GUEST_LIMIT)))
        out.append((tr("Guests"), g))
    return out


FOOT = N_("Made from what was saved while the app was connected to this live. Viewer numbers are TikTok's own counter; "
          "new followers are the follows seen during the live.")


def as_text(f: dict) -> str:
    """The report as plain text, for pasting into a chat app."""
    out = [tr("Live report: {who}", who=f['who']), _when(f)]
    if f["live_title"]:
        out.append(f"\"{f['live_title']}\"")
    out += ["", tr("RECAP")] + [tr("{label}: {value}", label=k, value=v) for k, v in f["recap"]]
    groups = _thanks_groups(f["thanks"])
    out += ["", tr("THANK YOU")]
    if groups:
        for head, lines in groups:
            out += [tr("{heading}:", heading=head)] + [f"  {x}" for x in lines]
    else:
        out.append(tr("No gifts were saved for this live."))
    moments = _moment_groups(f)
    out += ["", tr("BEST MOMENTS")]
    if moments:
        for head, lines in moments:
            out += [tr("{heading}:", heading=head)] + [f"  {x}" for x in lines]
    else:
        out.append(tr("No big gifts, guests or battles were saved for this live."))
    out += ["", tr("WHAT TO REPEAT")] + (f["repeat"] or [tr("Not enough yet.")])
    out += ["", tr("COMPARED WITH YOUR USUAL")]
    if f["usual"]:
        out += [tr("{label}: {now} (usual {usual}, {text})", label=u['label'], now=u['now'], usual=u['usual'], text=u['text']) for u in f["usual"]]
    else:
        out.append(tr("Not enough yet: this needs at least {usual_min} saved lives before this one.", usual_min=USUAL_MIN))
    return "\n".join(out).rstrip() + "\n"


CSS = """
body { margin: 0; background: #ffffff; color: #1b1d24; font-family: "Segoe UI", -apple-system, Helvetica, Arial, sans-serif; font-size: 15px; line-height: 1.45; }
.page { max-width: 760px; margin: 0 auto; padding: 28px 22px 36px; }
h1 { font-size: 26px; margin: 0 0 2px; }
h2 { font-size: 17px; margin: 26px 0 8px; padding-bottom: 5px; border-bottom: 2px solid #e4e6ee; }
h3 { font-size: 14px; margin: 14px 0 4px; color: #3b3f4c; }
p { margin: 4px 0; }
.who { font-size: 17px; font-weight: 600; }
.muted { color: #5b6070; font-size: 13px; }
table { border-collapse: collapse; width: 100%; }
table.tiles td { width: 25%; padding: 10px 12px; border: 1px solid #e4e6ee; background: #f6f7fb; vertical-align: top; }
.n { font-size: 20px; font-weight: 700; white-space: nowrap; }
.l { font-size: 12px; color: #5b6070; }
table.rows td, table.rows th { text-align: left; padding: 5px 8px; border-bottom: 1px solid #eceef4; vertical-align: top; }
table.rows th { font-size: 12px; color: #5b6070; font-weight: 600; }
td.num { text-align: right; white-space: nowrap; }
ul { margin: 4px 0 4px 20px; padding: 0; }
li { margin: 2px 0; }
.t { color: #5b6070; white-space: nowrap; }
@media print { .page { max-width: none; padding: 0; } h2 { page-break-after: avoid; } table, li { page-break-inside: avoid; } table.tiles td { background: #ffffff; } }
"""


def as_html(f: dict) -> str:
    """The report as one self-contained page. Every value goes through esc(); there is no script in it and
    the page tells the browser to run none and to fetch nothing."""
    e = esc
    o = ["<!doctype html>", f'<html lang="{e(i18n.language())}"' + (' dir="rtl"' if i18n.is_rtl() else "") + '><head><meta charset="utf-8">',
         "<meta http-equiv=\"Content-Security-Policy\" content=\"default-src 'none'; style-src 'unsafe-inline'\">",
         '<meta name="viewport" content="width=device-width, initial-scale=1">',
         f"<title>{e(title_of(f))}</title>", f"<style>{CSS}</style></head><body><div class=\"page\">",
         f"<h1>{e(tr('Live report'))}</h1>", f'<p class="who">{e(f["who"])}</p>', f'<p class="muted">{e(_when(f))}</p>']
    if f["live_title"]:
        o.append(f'<p class="muted">{e(f["live_title"])}</p>')
    o.append(f"<h2>{e(tr('Recap'))}</h2>")
    o.append('<table class="tiles">')
    cells = list(f["recap"])
    for i in range(0, len(cells), 4):
        row = cells[i:i + 4]
        o.append("<tr>" + "".join(f'<td><div class="n">{e(v)}</div><div class="l">{e(k)}</div></td>' for k, v in row)
                 + "<td></td>" * (4 - len(row)) + "</tr>")
    o.append("</table>")
    o.append(f'<p class="muted">{e(f["money_note"])}</p>')

    ty = f["thanks"]
    o.append(f"<h2>{e(tr('Thank you'))}</h2>")
    if ty["top"]:
        o.append(f"<h3>{e(tr('Top givers'))}</h3>")
        o.append(f'<table class="rows"><tr><th>#</th><th>{e(tr("Person"))}</th><th class="num">{e(tr("Diamonds"))}</th>'
                 f'<th>{e(tr("What they sent"))}</th></tr>')
        for i, p in enumerate(ty["top"], 1):
            o.append(f'<tr><td>{i}</td><td>{e(_mention(p))}</td><td class="num">{e(i18n.fmt_int(p["diamonds"]))}</td><td>{e(p.get("sent") or "")}</td></tr>')
        o.append("</table>")
    for head, lines in _thanks_groups(ty)[1 if ty["top"] else 0:]:
        o.append(f"<h3>{e(head)}</h3><ul>" + "".join(f"<li>{e(x)}</li>" for x in lines) + "</ul>")
    if not ty["top"]:
        o.append(f"<p>{e(tr('No gifts were saved for this live.'))}</p>")
    else:
        o.append(f'<p class="muted">{e(_thanks_note(ty))}</p>')

    o.append(f"<h2>{e(tr('Best moments'))}</h2>")
    moments = _moment_groups(f)
    if not moments:
        o.append(f"<p>{e(tr('No big gifts, guests or battles were saved for this live.'))}</p>")
    for head, lines in moments:
        o.append(f"<h3>{e(head)}</h3><ul>")
        for x in lines:
            tm, _sep, rest = x.partition("  ")
            o.append(f'<li><span class="t">{e(tm)}</span> {e(rest)}</li>' if rest else f"<li>{e(x)}</li>")
        o.append("</ul>")
    if moments:
        o.append(f'<p class="muted">{e(tr("Times are counted from the start of the live."))}</p>')

    o.append(f"<h2>{e(tr('What to repeat'))}</h2>")
    if f["repeat"]:
        o.append("<ul>" + "".join(f"<li>{e(x)}</li>" for x in f["repeat"]) + "</ul>")
    else:
        o.append(f"<p>{e(tr('Not enough yet.'))}</p>")
    if f["repeat_note"]:
        o.append(f'<p class="muted">{e(f["repeat_note"])}</p>')

    o.append(f"<h2>{e(tr('Compared with your usual'))}</h2>")
    if f["usual"]:
        o.append(f'<table class="rows"><tr><th>{e(tr("Measure"))}</th><th class="num">{e(tr("This live"))}</th>'
                 f'<th class="num">{e(tr("Usual"))}</th><th>{e(tr("Difference"))}</th></tr>')
        for u in f["usual"]:
            o.append(f'<tr><td>{e(u["label"])}</td><td class="num">{e(u["now"])}</td><td class="num">{e(u["usual"])}</td><td>{e(u["text"])}</td></tr>')
        o.append("</table>")
        o.append('<p class="muted">' + e(tr("Usual is the middle value of the last {count} saved lives before this one.",
                                            count=max(u["lives"] for u in f["usual"]))) + "</p>")
    else:
        o.append("<p>" + e(tr("Not enough yet: this needs at least {usual_min} saved lives before this one.", usual_min=USUAL_MIN)) + "</p>")
    o.append(f'<p class="muted" style="margin-top:26px">{e(tr(FOOT))}</p>')
    o.append("</div></body></html>")
    return "\n".join(o) + "\n"


def build(db, dp, settings, broadcast: dict) -> dict:
    """{"html", "text", "title", "handle", "start"} for one live. `broadcast` is a row of hostdata.grouped
    (or of hostdata.broadcasts, with its account's handle). Reads chat logs: call it off the screen's thread."""
    f = facts(db, dp, settings, broadcast)
    return {"html": as_html(f), "text": as_text(f), "title": title_of(f), "handle": f["handle"], "start": f["start"]}


def file_stem(handle: str, start: float) -> str:
    from .recorder import safe_name
    return f"{safe_name(handle or 'live')}_live_report_{time.strftime('%Y-%m-%d_%H-%M', time.localtime(start))}"


def save(dp, res: dict, text_too: bool = True) -> Path:
    """Write the page (and the text beside it) into the account's Exports folder. Returns the page's path."""
    from .recorder import safe_name
    folder = Path(dp.exports) / safe_name(res.get("handle") or "live")
    folder.mkdir(parents=True, exist_ok=True)
    stem = file_stem(res.get("handle") or "", res.get("start") or 0)
    page = folder / f"{stem}.html"
    page.write_text(res["html"], encoding="utf-8")
    if text_too:
        (folder / f"{stem}.txt").write_text(res["text"], encoding="utf-8")
    return page


def after_live(db, dp, settings, acc: dict) -> str:
    """The report of the account's newest finished live, saved in Exports. '' when there is none.
    Called from the engine after a live ends (off its loop), so the report is there to send right away."""
    from . import hostdata
    done = [b for b in hostdata.grouped(db, acc["id"]) if not b.get("open")]
    if not done:
        return ""
    return str(save(dp, build(db, dp, settings, done[0])))
