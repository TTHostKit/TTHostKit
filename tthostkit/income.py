"""Income by month, as an estimate from the gifts the app saw in saved lives. No Qt here.

`by_month` adds up, for each account and each month of a year: lives, hours live, diamonds, their value
at the account's value of a diamond, and (when "Show take-home money" is on for the account) the
platform's share, the agency's fee and what is left. The money is worked out by hostintel.take_home,
the one take-home calculation the rest of the app uses, from the same settings.

What this is not: TikTok's payout. A live the app did not record is missing, and a live it only partly
saw is partial. The app cannot tell that it joined a live after it began; what it can tell is listed by
`partly_seen` and counted per month, so a month that holds such a live says so.
"""
from __future__ import annotations

import csv
import html
import io
import time

from . import hostdata, hostintel, i18n
from .views import Chart, Tile, View, _hours, money
from .i18n import N_, ntr, tr

GAP_MIN = 5          # minutes in a row with nothing heard at all, inside a live, that are called a gap
ROW_GAP = 120.0      # seconds between two connections to the same live that are called a gap
# marked here, translated where it is shown: tr(ESTIMATE)
ESTIMATE = N_("These figures are estimates from the gifts this app saw in the lives it saved. They are not TikTok's payout figures. "
              "A live the app did not record is missing, and a live it only partly saw is partial.")
VIEWS = ("thanks", "income", "studio")   # the views `build` makes


def _get(settings, acc: dict | None, key: str):
    return settings.get(key, (acc or {}).get("overrides") or None)


def assumptions(db, settings, account_ids) -> list[dict]:
    """What the money is worked out with, per account: {account_id, handle, rate, sym, take_home, platform_pct, agency_pct}.
    The shares are 0 when "Show take-home money" is off for the account, as everywhere else in the app."""
    out = []
    for aid in account_ids:
        acc = db.account(int(aid))
        if not acc:
            continue
        on = bool(_get(settings, acc, "money.take_home"))
        out.append({"account_id": acc["id"], "handle": acc["handle"],
                    "rate": float(_get(settings, acc, "insights.diamond_value") or 0.0),
                    "sym": str(_get(settings, acc, "insights.currency") or "$"), "take_home": on,
                    "platform_pct": float(_get(settings, acc, "money.platform_pct") or 0.0) if on else 0.0,
                    "agency_pct": float(_get(settings, acc, "money.agency_pct") or 0.0) if on else 0.0})
    return out


def partly_seen(b: dict, a: dict, rows: dict | None = None) -> str:
    """Why a live counts as only partly seen, in a few words; '' when nothing says so.
    b: a row of hostdata.grouped. a: its analysis. rows: session id -> live_sessions row, for the gaps
    between connections. Not found: a live the app joined after it had begun."""
    if b.get("open"):
        return tr("still running")
    mine = sorted((rows[i] for i in b.get("session_ids") or [] if rows and i in rows), key=lambda r: r["started_ts"] or 0)
    if any(not r["ended_ts"] for r in mine):
        return tr("the app stopped while it was live")
    for x, y in zip(mine, mine[1:]):
        if (y["started_ts"] or 0) - (x["ended_ts"] or 0) >= ROW_GAP:
            return tr("the connection was lost for a while")
    series = a.get("series") or []
    step = int(a.get("bin") or 60)
    if any(s.get("viewers") is not None for s in series):
        quiet = 0
        for s in series[1:-1]:
            if s.get("viewers") is None and not (s.get("comments") or s.get("gifts") or s.get("follows")):
                quiet += 1
                if quiet * step >= GAP_MIN * 60:
                    return tr("nothing was heard for {gap_min} minutes or more", gap_min=GAP_MIN)
            else:
                quiet = 0
    return ""


def _blank(a: dict, month: int, kind: str = "month") -> dict:
    return {"kind": kind, "account_id": a["account_id"], "handle": a["handle"], "month": month,
            "label": i18n.month_names(alone=True)[month - 1] if month else tr("Whole year"),
            "lives": 0, "seconds": 0.0, "diamonds": 0, "partial": 0, "sym": a["sym"], "rate": a["rate"],
            "gross": 0.0, "platform": 0.0, "agency": 0.0, "net": 0.0}


def _money(r: dict, a: dict) -> dict:
    th = hostintel.take_home(r["diamonds"], a["rate"], a["sym"], a["platform_pct"], a["agency_pct"])
    r.update(gross=th["gross"], platform=th["platform"], agency=th["agency"], net=th["net"])
    return r


def by_month(db, dp, settings, account_ids, year: int, now: float | None = None) -> list[dict]:
    """Rows for one year: for each account its months in order (kind 'month'), then its whole year (kind
    'year'); and, when there are several accounts that share a currency symbol, one last row for all of
    them (kind 'total'). Months that have not begun yet are left out.

    Each row: {kind, account_id, handle, month (1-12, 0 for a year), label, lives, seconds, diamonds, gross,
    platform, agency, net, sym, rate, partial}. `partial` is how many of the month's lives were only partly
    seen (see partly_seen). A live counts in the month it began; its diamonds and its time count in the
    month they fell in, so a live that runs past midnight on the last day is split between the two months.
    dp is not used: every figure comes from the database and the saved chat logs it points to."""
    now = time.time() if now is None else now
    year = int(year)
    y0, y1 = time.mktime((year, 1, 1, 0, 0, 0, 0, 0, -1)), time.mktime((year + 1, 1, 1, 0, 0, 0, 0, 0, -1))
    edges = [time.mktime((year, m, 1, 0, 0, 0, 0, 0, -1)) for m in range(1, 13)] + [y1]
    last = max((m for m in range(1, 13) if edges[m - 1] <= now), default=0)
    out: list[dict] = []
    years: list[dict] = []
    for a in assumptions(db, settings, account_ids):
        months = {m: _blank(a, m) for m in range(1, last + 1)}
        if months:
            sessions = {r["id"]: r for r in db.sessions_for(a["account_id"])}
            for b in hostdata.grouped(db, a["account_id"]):
                end = now if b["open"] else b["end"]
                if b["start"] >= y1 or max(end, b["start"]) < y0:
                    continue
                an = hostdata.load_analysis(b)
                if y0 <= b["start"] < y1:
                    m = time.localtime(b["start"]).tm_mon
                    if m in months:
                        months[m]["lives"] += 1
                        months[m]["partial"] += bool(partly_seen(b, an, sessions))
                for m, r in months.items():
                    r["seconds"] += max(0.0, min(end, edges[m]) - max(b["start"], edges[m - 1]))
                for s in an.get("series") or []:
                    d = int(s.get("diamonds") or 0)
                    if d and y0 <= s["t"] < y1:
                        m = time.localtime(s["t"]).tm_mon
                        if m in months:
                            months[m]["diamonds"] += d
        whole = _blank(a, 0, "year")
        for m in sorted(months):
            r = _money(months[m], a)
            out.append(r)
            for k in ("lives", "seconds", "diamonds", "partial"):
                whole[k] += r[k]
        out.append(_money(whole, a))   # worked out from the year's diamonds: the same as the months added up
        years.append(whole)
    if len(years) > 1 and len({r["sym"] for r in years}) == 1:
        total = {"kind": "total", "account_id": None, "handle": "", "month": 0, "label": tr("All accounts, whole year"),
                 "sym": years[0]["sym"], "rate": None}
        for k in ("lives", "seconds", "diamonds", "partial", "gross", "platform", "agency", "net"):
            total[k] = sum(r[k] for r in years)
        out.append(total)
    return out


def years_with_lives(db, account_ids) -> list[int]:
    """The years that have a saved live for any of these accounts, newest first."""
    got: set[int] = set()
    for aid in account_ids:
        for r in db.q("SELECT DISTINCT strftime('%Y', started_ts, 'unixepoch', 'localtime') y FROM live_sessions "
                      "WHERE account_id=? AND started_ts IS NOT NULL", (int(aid),)):
            if r["y"]:
                got.add(int(r["y"]))
    return sorted(got, reverse=True)


# -- the export -------------------------------------------------------------------------------------
# the headings of the exported table, marked here and translated when the file is written: tr(heading)
HEADS = [N_("Account"), N_("Month"), N_("Lives"), N_("Hours live"), N_("Diamonds"), N_("Estimated value"), N_("Platform's share"), N_("Agency's fee"),
         N_("Take-home"), N_("Currency"), N_("Lives only partly seen")]


def _safe(v) -> str:
    """A cell of text that a spreadsheet will not run as a formula."""
    s = " ".join(str(v if v is not None else "").split())
    return "'" + s if s[:1] in ("=", "+", "-", "@") else s


def _cells(r: dict) -> list:
    return [_safe(r["handle"]) if r["handle"] else tr("All accounts"), r["label"], r["lives"], f"{r['seconds'] / 3600:.2f}", r["diamonds"], f"{r['gross']:.2f}", f"{r['platform']:.2f}",
            f"{r['agency']:.2f}", f"{r['net']:.2f}", _safe(r["sym"]), r["partial"]]   # plain figures: a spreadsheet reads them


def _assumption_lines(year: int, assume: list[dict], made: float) -> list[str]:
    lines = [tr("Income estimate from saved lives, {year}", year=year), tr(ESTIMATE),
             tr("Made on {date} at {time}, by this computer's clock and time zone.", date=i18n.strftime('%d %B %Y', made), time=i18n.strftime('%H:%M', made))]
    for a in assume:
        if a["take_home"]:
            lines.append(tr("@{handle}: one diamond counted as {sym}{rate:g}; platform's share {platform_pct:g}%, agency's fee {agency_pct:g}% of what is left after it.",
                            handle=a['handle'], sym=a['sym'], rate=a['rate'], platform_pct=a['platform_pct'], agency_pct=a['agency_pct']))
        else:
            lines.append(tr("@{handle}: one diamond counted as {sym}{rate:g}; no share taken off (Show take-home money is off for this account).",
                            handle=a['handle'], sym=a['sym'], rate=a['rate']))
    lines.append(tr("Estimated value is diamonds times the value of one diamond. Take-home is the estimated value less the platform's share, "
                 "then less the agency's fee. A live counts in the month it began; its diamonds and hours count in the month they fell in."))
    lines.append(tr("Lives only partly seen: lives where the app lost the connection, heard nothing for some minutes, or stopped before the end. "
                 "The app cannot tell when it joined a live after it had begun."))
    return lines


def as_csv(rows: list[dict], assume: list[dict], year: int, made: float | None = None) -> str:
    """The rows as a spreadsheet file: the assumptions and the warning first, one to a line, then the table."""
    out = io.StringIO()
    w = csv.writer(out, lineterminator="\r\n")
    for line in _assumption_lines(year, assume, time.time() if made is None else made):
        w.writerow([_safe(line)])
    w.writerow([])
    w.writerow([tr(h) for h in HEADS])
    for r in rows:
        w.writerow(_cells(r))
    return out.getvalue()


def as_html(rows: list[dict], assume: list[dict], year: int, made: float | None = None) -> str:
    """The same as a plain page to print: assumptions and warning on top, one table per account."""
    e = html.escape
    lines = _assumption_lines(year, assume, time.time() if made is None else made)
    out = ["<!doctype html><html><head><meta charset='utf-8'><title>", e(lines[0]), "</title><style>",
           "body{font-family:Segoe UI,Arial,sans-serif;color:#1b1d26;margin:28px auto;max-width:900px;padding:0 18px;font-size:13px}",
           "h1{font-size:21px;margin:0 0 8px}h2{font-size:15px;margin:22px 0 4px}.warn{border:1px solid #b88;padding:8px 12px;margin:8px 0}",
           "table{border-collapse:collapse;width:100%;margin:6px 0}th{font-size:10px;text-transform:uppercase;text-align:right}",
           "td,th{padding:4px 8px;border-bottom:1px solid #ccd;text-align:right}td:first-child,th:first-child{text-align:left}",
           "tr.sum td{font-weight:600;border-top:2px solid #889}.note{color:#556;font-size:11px;margin:3px 0}",
           "@media print{body{margin:0}}</style></head><body><h1>", e(lines[0]), "</h1><div class='warn'>", e(lines[1]), "</div>"]
    out += [f"<div class='note'>{e(x)}</div>" for x in lines[2:]]
    seen: list = []
    for r in rows:
        if r["account_id"] not in seen:
            seen.append(r["account_id"])
    for aid in seen:
        mine = [r for r in rows if r["account_id"] == aid]
        out += ["<h2>", e("@" + mine[0]["handle"] if mine[0]["handle"] else tr("All accounts")), "</h2><table><tr>"]
        out += [f"<th>{e(tr(h))}</th>" for h in HEADS[1:]] + ["</tr>"]
        for r in mine:
            out += [f"<tr class='{'sum' if r['kind'] != 'month' else ''}'>"] + [f"<td>{e(str(c))}</td>" for c in _cells(r)[1:]] + ["</tr>"]
        out += ["</table>"]
    out += ["</body></html>"]
    return "".join(out)


# -- the view ---------------------------------------------------------------------------------------
def view(rows: list[dict], assume: list[dict], year: int, other_years: list[int] | None = None) -> View:
    """Income by month as a View: one table per account, with the estimate warning said first."""
    from .drill import Section
    v = View("income", tr("What did the lives bring in each month of {year}, as an estimate?", year=year))
    months = [r for r in rows if r["kind"] == "month"]
    years = [r for r in rows if r["kind"] == "year"]
    others = [y for y in (other_years or []) if y != year]
    # a whole sentence of its own, said after another one
    pick = (" " + tr("Saved lives also exist for {years}: choose Custom dates on the bar, ending in that year, to see it.", years=", ".join(str(y) for y in others[:6]))
            if others else "")
    if not any(r["lives"] or r["diamonds"] for r in months):
        v.answer = [tr("No live was saved in {year}, so there is nothing to add up.", year=year) + pick,
                    tr("Each month will show lives, hours live, diamonds and their estimated value once the app has recorded lives.")]
        return v
    v.answer = [tr(ESTIMATE)]
    for a, y in zip(assume, years):
        said = {"handle": a['handle'], "year": year, "diamonds": i18n.fmt_int(y['diamonds']), "lives": i18n.fmt_int(y['lives']),
                "gross": money(1, y['gross'], a['sym']), "sym": a['sym'], "rate": f"{a['rate']:g}"}
        if a["take_home"]:
            v.answer.append(tr("@{handle}, {year}: {diamonds} diamonds over {lives} lives, about {gross} at {sym}{rate} a diamond; "
                               "take-home about {net} after the platform's {platform}% and the agency's {agency}%.",
                               net=money(1, y['net'], a['sym']), platform=f"{a['platform_pct']:g}", agency=f"{a['agency_pct']:g}", **said))
        else:
            v.answer.append(tr("@{handle}, {year}: {diamonds} diamonds over {lives} lives, about {gross} at {sym}{rate} a diamond. "
                               "No share is taken off: Show take-home money is off for this account.", **said))
    partial = sum(y["partial"] for y in years)
    if partial:
        v.answer.append(ntr("{n} live was only partly seen, so the month marked in the last column hold less than was really given.",
                            "{n} lives were only partly seen, so the months marked in the last column hold less than was really given.", partial))
    if len(years) == 1:
        y, a = years[0], assume[0]
        v.tiles = [Tile(tr("Diamonds"), i18n.fmt_int(y['diamonds']), tr("{year}, saved lives", year=year), "sparkles", "warning"),
                   Tile(tr("Estimated value"), money(1, y["gross"], a["sym"]), tr("at {sym}{rate:g} a diamond", sym=a['sym'], rate=a['rate']), "trending-up", "success"),
                   Tile(tr("Take-home"), money(1, y["net"], a["sym"]) if a["take_home"] else "–",
                        tr("after {platform_pct:g}% and {agency_pct:g}%", platform_pct=a['platform_pct'], agency_pct=a['agency_pct']) if a["take_home"] else tr("switched off in Settings"), "trending-up", "success"),
                   Tile(tr("Lives"), i18n.fmt_int(y['lives']), tr("{hours} live", hours=_hours(y['seconds'])), "radio", "live")]
    by_m: dict[int, int] = {}
    for r in months:
        by_m[r["month"]] = by_m.get(r["month"], 0) + r["diamonds"]
    v.chart = Chart("bars", [(i18n.month_names(True)[m - 1], by_m[m]) for m in sorted(by_m)],
                    tr("Diamonds by month, {year}, all accounts", year=year) if len(years) > 1 else tr("Diamonds by month, {year}", year=year))
    for a in assume:
        t = Section(tr("@{handle}, month by month (estimate)", handle=a['handle']), [tr("Month"), tr("Lives"), tr("Hours live"), tr("Diamonds"), tr("Estimated value"),
                                                                   tr("Platform's share"), tr("Agency's fee"), tr("Take-home"), tr("Only partly seen")])
        for r in rows:
            if r["account_id"] != a["account_id"]:
                continue
            # i18n: a month and its year: March 2026
            t.rows.append([r["label"] if r["kind"] == "year" else tr("{month} {year}", month=r['label'], year=year), r["lives"], i18n.fmt_num(r['seconds'] / 3600, 1), i18n.fmt_int(r['diamonds']),
                           money(1, r["gross"], a["sym"]), money(1, r["platform"], a["sym"]), money(1, r["agency"], a["sym"]),
                           money(1, r["net"], a["sym"]), tr("{partial} of {lives} lives", partial=r['partial'], lives=r['lives']) if r["partial"] else ""])
            t.people.append(None)
            t.when.append(None)
        v.tables.append(t)
    ids = [a["account_id"] for a in assume]
    v.actions = [{"label": tr("Save as a spreadsheet (CSV)"), "run": "income_export", "format": "csv", "year": year, "account_ids": ids,
                  "tip": tr("Save these months to the Exports folder, with the diamond value, shares and the estimate warning written at the top")},
                 {"label": tr("Save a page to print"), "run": "income_export", "format": "html", "year": year, "account_ids": ids,
                  "tip": tr("Save the same table as a plain page that any browser can print")},
                 {"label": tr("All accounts (CSV)"), "run": "income_export", "format": "csv", "year": year, "account_ids": None,
                  "tip": tr("Save every account's months in one spreadsheet file")}]
    v.note = (tr("Estimated value is diamonds times the value you set for one diamond. A live counts in the month it began; its diamonds and hours count in the month they fell in. 'Only partly seen' counts lives where the app lost the connection, heard nothing for {gap_min} minutes or more, or stopped before the end; the app cannot tell when it joined a live after it had begun. Months are this computer's time zone. Showing {year}, the year the period on the bar ends in.", gap_min=GAP_MIN, year=year) + pick)
    return v


# -- one place the desktop page and the phone build these views from ----------------------------------
def build(key: str, db, dp, settings, acc: dict, now: float, start: float, end: float | None) -> View:
    """The view `key` (one of VIEWS) for one account and the period on the bar."""
    if not acc or not acc.get("id"):
        return View(key, tr("Pick an account"), [tr("Add an account, or pick one on the bar, to see this view.")])
    aid = acc["id"]
    end = now if end is None else end
    if key == "thanks":
        from . import thanks
        lives = hostdata.broadcasts(db, aid)
        mine = [b for b in lives if start <= b["start"] < end]
        live = mine[-1] if mine else None
        v = thanks.view(live, [b for b in lives if live and b["start"] < live["start"]])
        cap = hostdata.cap_note(db, aid, 0)
        if cap and live:
            v.note = v.note + " " + tr("Earlier lives looked at: the newest {all_lives}.", all_lives=i18n.fmt_int(hostdata.ALL_LIVES))
        return v
    if key == "studio":
        from . import studio
        return studio.view(db, acc, start, end)
    year = time.localtime(min(end, now) - 1).tm_year
    return view(by_month(db, dp, settings, [aid], year, now), assumptions(db, settings, [aid]), year, years_with_lives(db, [aid]))
