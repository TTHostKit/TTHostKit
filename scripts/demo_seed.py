"""Build a fictional demo dataset for documentation screenshots (no real people).

    .venv\\Scripts\\python -X utf8 scripts\\demo_seed.py <demo_dir>

Then render it with:
    set TTHOSTKIT_SETTINGS_DIR=<demo_dir>\\settings & set TTHOSTKIT_DEMO=1
    .venv\\Scripts\\python -X utf8 -m tthostkit --no-engine --screenshots docs\\images
"""
from __future__ import annotations

import json
import math
import random
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from PIL import Image, ImageDraw, ImageFilter  # noqa: E402

from tthostkit.db import Database  # noqa: E402

ACCOUNTS = [
    ("nova.demo", "Nova Rivera", "Dance + daily vlogs. Bookings via link.", 48210, 1.9e6, 312, True),
    ("kiran.demo", "Kiran Cooks", "15-minute dinners. New recipe every day.", 128400, 4.4e6, 905, False),
    ("trail.demo", "Pixel Trails", "Hiking, maps and sunsets.", 9620, 2.1e5, 88, False),
    ("maya.demo", "Maya Studio", "Art timelapses. Commissions open.", 23150, 8.2e5, 240, False),
]
PALETTE = [((124, 108, 255), (45, 212, 240)), ((255, 107, 139), (255, 179, 107)), ((43, 212, 138), (45, 212, 240)),
           ((245, 181, 68), (255, 107, 139)), ((90, 169, 255), (124, 108, 255))]


def gradient(w: int, h: int, a, b, seed: int) -> Image.Image:
    rnd = random.Random(seed)
    img = Image.new("RGB", (w, h))
    px = img.load()
    for y in range(h):
        for x in range(w):
            t = (x / w * 0.4 + y / h * 0.6)
            px[x, y] = tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))
    d = ImageDraw.Draw(img, "RGBA")
    for _ in range(6):
        r = rnd.randint(w // 8, w // 3)
        cx, cy = rnd.randint(0, w), rnd.randint(0, h)
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(255, 255, 255, rnd.randint(25, 60)))
    return img.filter(ImageFilter.GaussianBlur(6))


VIEWERS = [("ana.demo", "Ana"), ("bo.demo", "Bo K"), ("cy.demo", "Cyrus"), ("dee.demo", "Dee Dee"), ("eli.demo", "Eli"),
           ("fay.demo", "Fay"), ("gus.demo", "Gus"), ("hana.demo", "Hana"), ("ivo.demo", "Ivo"), ("jun.demo", "Jun"),
           ("kai.demo", "Kai"), ("lea.demo", "Lea"), ("mo.demo", "Mo"), ("nia.demo", "Nia"), ("oz.demo", "Oz")]
GIFTS = [("Rose", 1), ("Heart", 5), ("Finger Heart", 5), ("Doughnut", 30), ("Perfume", 20), ("Hat", 99),
         ("Corgi", 299), ("Galaxy", 1000)]
LINES = ["love this!!", "where are you from?", "first time here", "play that song again", "hahaha", "so good",
         "what time tomorrow?", "hello from the demo crew", "can you do a shoutout?", "this is my favourite live"]


def user(i: int) -> dict:
    h, n = VIEWERS[i]
    return {"id": str(9000 + i), "handle": h, "nickname": n}


def write_live(folder: Path, start: float, minutes: int, seed: int, regulars: list[int], guest: int | None,
               still_live: bool = False) -> tuple[Path, int, int, int]:
    """One fictional broadcast as a chat log. Returns (path, peak viewers, comments, diamonds)."""
    rnd = random.Random(seed)
    recs = [{"t": "connect", "ts": start, "room_id": str(7700 + seed), "title": "Demo live"}]
    peak = com = dia = 0
    for m in range(minutes):
        t0 = start + m * 60
        spike = 2.6 if m in (minutes // 3, minutes // 3 + 1) else 1.0
        g_on = guest is not None and minutes * 0.45 <= m < minutes * 0.75
        viewers = int((120 + 60 * math.sin(m / 6) + m * 2) * (1.35 if g_on else 1) * spike ** 0.5)
        peak = max(peak, viewers)
        for q in range(4):
            recs.append({"t": "stats", "ts": t0 + q * 15, "viewers": viewers, "likes": m * 40})
        for _ in range(int(rnd.randint(2, 6) * spike * (1.3 if g_on else 1))):
            # regulars talk most; a few passers-by (never the first eight, so regulars can "go quiet")
            i = rnd.choice(regulars * 3 + [rnd.randrange(8, len(VIEWERS))])
            recs.append({"t": "comment", "user": user(i), "text": rnd.choice(LINES), "ts": t0 + rnd.random() * 60})
            com += 1
        if rnd.random() < 0.45 * spike:
            i = rnd.choice(regulars)
            name, d = rnd.choice(GIFTS[:6] if rnd.random() < 0.9 else GIFTS)
            n = rnd.randint(1, 5) if d < 50 else 1
            recs.append({"t": "gift", "user": user(i), "gift": name, "count": n, "diamonds": d * n,
                         "ts": t0 + rnd.random() * 60})
            dia += d * n
        if rnd.random() < 0.08:
            recs.append({"t": "follow", "user": user(rnd.randrange(8, len(VIEWERS))), "ts": t0 + 30})
    if guest is not None:
        gi = dict(user(guest), key=f"user:{9000 + guest}", joined=start + minutes * 0.45 * 60, resolved=True)
        recs.append({"t": "guests", "guests": [gi], "ts": gi["joined"]})
        recs.append({"t": "guests", "guests": [dict(gi, left=start + minutes * 0.75 * 60)], "ts": start + minutes * 0.75 * 60})
    recs.sort(key=lambda r: r["ts"])
    # Nobody says the same thing twice running, and no line is the echo of the one before it: such a line is
    # swapped for the next one in the list (no random number is used, so everything else stays as it was).
    before, said = "", {}
    for r in recs:
        if r["t"] != "comment":
            continue
        k = LINES.index(r["text"])
        while LINES[k] in (before, said.get(r["user"]["id"])):
            k = (k + 1) % len(LINES)
        r["text"] = before = said[r["user"]["id"]] = LINES[k]
    folder.mkdir(parents=True, exist_ok=True)
    f = folder / (time.strftime("%Y-%m-%d_%H-%M-%S", time.localtime(start)) + ".jsonl")
    f.write_text("\n".join(json.dumps(r) for r in recs) + "\n", encoding="utf-8")
    return f, peak, com, dia


def seed_lives(db: Database, data: Path, accs: dict, now: float) -> None:
    plan = [  # (handle, days ago, minutes, regular viewers, guest index, live now)
        ("nova.demo", 13, 55, [0, 1, 2, 3, 4], None, False), ("nova.demo", 10, 70, [0, 1, 2, 3, 5], 12, False),
        ("nova.demo", 7, 62, [0, 1, 3, 5, 6], None, False), ("nova.demo", 4, 80, [1, 3, 5, 6, 7], 13, False),
        ("nova.demo", 2, 66, [1, 3, 6, 7, 8], None, False), ("nova.demo", 0, 27, [1, 3, 6, 7, 8], None, True),
        ("kiran.demo", 6, 45, [1, 3, 9, 10], None, False), ("trail.demo", 3, 40, [3, 9, 11], None, False),
    ]
    for n, (h, days, minutes, regs, guest, live) in enumerate(plan):
        start = now - 27 * 60 if live else now - days * 86400 - (4 - n % 3) * 3600
        f, peak, com, dia = write_live(data / "ChatLogs" / h, start, minutes, 100 + n, regs, guest, live)
        sid = db.start_session(accs[h]["id"], str(7713 + n), "Demo live", str(f))
        db.update_session(sid, started_ts=start, ended_ts=None if live else start + minutes * 60,
                          peak_viewers=peak, comments=com, diamonds=dia)


def seed_followers_and_samples(db: Database, accs: dict, now: float) -> None:
    aid = accs["nova.demo"]["id"]
    rnd = random.Random(7)
    c = db.conn()
    rows = []
    for i in range(160):  # the first read: everyone already following
        rows.append((aid, "followers", str(50000 + i), f"fan{i}.demo", f"Fan {i}", now - 20 * 86400, now, None))
    for i in range(46):   # later gains, clustered after lives
        first = now - rnd.choice([13, 10, 10, 7, 4, 4, 4, 2]) * 86400 + rnd.randint(3, 30) * 3600
        rows.append((aid, "followers", str(60000 + i), f"new{i}.demo", f"New {i}", first, now, None))
    for i in range(9):    # some who left
        rows.append((aid, "followers", str(70000 + i), f"gone{i}.demo", f"Gone {i}", now - 20 * 86400, now - 3 * 86400,
                     now - rnd.choice([9, 6, 3]) * 86400 + 5 * 3600))
    c.executemany("INSERT OR REPLACE INTO relations(account_id, kind, user_id, handle, nickname, first_seen, last_seen, "
                  "gone_ts) VALUES(?,?,?,?,?,?,?,?)", rows)
    c.commit()


def seed_post_samples(db: Database, accs: dict, now: float) -> None:
    """View, like, comment and share readings about every hour for a post's first 14 days, as the posts check notes them.
    Nova has enough posts for a usual: one taking off, one slow burner still growing, one flop, two that were
    first read days late (so their early numbers are unknown) and the rest finished. Kiran has too few to judge."""
    rnd = random.Random(11)
    talk = random.Random(12)   # comments and shares: their own draws, so the views and likes stay as they were
    c = db.conn()
    rows = []
    for h in ("nova.demo", "kiran.demo"):
        aid = accs[h]["id"]
        for n, p in enumerate(db.q("SELECT id, created_ts FROM posts WHERE account_id=? ORDER BY created_ts DESC", (aid,))):
            created = p["created_ts"]
            lt = time.localtime(created)
            final = rnd.randint(2600, 5200) * (1.5 if lt.tm_hour >= 17 else 1.0) * (1.4 if lt.tm_wday == 5 else 1.0)
            tau, first, like = rnd.uniform(9.0, 20.0), 600 + rnd.randint(0, 900), rnd.uniform(0.05, 0.11)   # tau: hours to reach about 63% of its views
            if h == "nova.demo":
                if n == 0:
                    final *= 9            # the newest post is taking off
                elif n == 4:
                    tau = 110.0           # a slow burner, still growing days later
                elif n == 6:
                    final *= 0.35         # a flop
                elif n in (9, 13):
                    first = 2.5 * 86400   # the app was closed when these were posted
            com, share = talk.uniform(0.004, 0.012), talk.uniform(0.002, 0.009)
            t, stop = created + first, min(now, created + 14 * 86400)
            while t < stop:
                views = int(final * (1 - math.exp(-(t - created) / 3600 / tau)))
                rows.append((aid, p["id"], t, views, int(views * like), int(views * com), int(views * share)))
                t += 3600 + rnd.randint(0, 1200)
    c.executemany("INSERT INTO post_samples(account_id, post_id, ts, views, likes, comments, shares) VALUES(?,?,?,?,?,?,?)", rows)
    c.commit()


def main(root: Path) -> None:
    root.mkdir(parents=True, exist_ok=True)
    data = root / "data"
    settings_dir = root / "settings"
    settings_dir.mkdir(exist_ok=True)
    (settings_dir / "settings.json").write_text(json.dumps({
        "storage.data_root": str(data), "general.start_with_windows": False, "notify.ntfy_topic": "tthostkit-demo1234abcd",
        "notify.ntfy_enabled": True,
    }, indent=1), encoding="utf-8")
    dbf = data / "tthostkit.sqlite3"
    if dbf.exists():
        dbf.unlink()
    db = Database(dbf)
    now = time.time()
    thumbs = data / "Downloads"
    thumbs.mkdir(parents=True, exist_ok=True)
    for i, (h, nick, bio, fol, hearts, vids, live) in enumerate(ACCOUNTS):
        aid = db.add_account(h)
        db.update_account(aid, user_id=str(7000000000000000000 + i), nickname=nick, signature=bio, followers=fol,
                          following=100 + i * 37, hearts=int(hearts), videos=vids, last_profile_ts=now - 60 * (i + 1),
                          last_posts_ts=now - 120, last_live_ts=now - 30, posts_baselined=1,
                          is_live=int(live), live_since=now - 1620 if live else None,
                          live_title="Q&A + dance requests" if live else None)
        rnd = random.Random(i)
        for k in range(30 * 6):
            ts = now - (30 * 86400) + k * 4 * 3600
            grow = fol * (0.86 + 0.14 * (k / 180)) + 400 * math.sin(k / 9) * (i + 1) / 4
            db.add_history(aid, ts, int(grow + rnd.randint(-40, 40)), 100, int(hearts), vids)
        midnight = time.mktime(time.localtime(now)[:3] + (0, 0, 0, 0, 0, -1))
        for j in range(22 if i == 0 else 5):   # the first account posts every day, at midday or in the evening
            pid = str(7400000000000000000 + i * 100 + j)
            ts = now - j * 86400 * (1 + i) - 3600 * j
            if i == 0:
                ts = now - 5 * 3600 if j == 0 else midnight - j * 86400 + (19 if j % 3 else 12) * 3600 + (j * 7) % 50 * 60
            a, b = PALETTE[(i + j) % len(PALETTE)]
            img = gradient(270, 480, a, b, i * 10 + j)
            tp = thumbs / h / f"{pid}.jpg"
            tp.parent.mkdir(parents=True, exist_ok=True)
            img.save(tp, quality=88)
            db.add_post(aid, {"id": pid, "url": f"https://www.tiktok.com/@{h}/video/{pid}",
                              "title": ["Morning routine", "Trying the viral recipe", "Sunset from the ridge",
                                        "Behind the scenes", "Q&A answers", "New choreography, take one", "Packing for the trip",
                                        "Studio tour", "Outtakes from Friday", "A song you asked for", "Slow morning"][j % 11] + " #demo",
                              "created_ts": ts, "duration": 15 + j * 9, "views": 1200 * (j + 1) * (i + 2),
                              "kind": "photo" if j % 11 == 3 else "video"}, baseline=False)
            db.update_post(aid, pid, downloaded=1, thumb_path=str(tp), file_path=str(tp))
    accs = {a["handle"]: a for a in db.accounts()}
    ev = [
        ("live_start", "Nova Rivera (@nova.demo) is LIVE", "Q&A + dance requests", "nova.demo", 27),
        ("audience_spotted", "Maya Studio (@maya.demo) commented in Nova Rivera (@nova.demo)'s live", "love this!!", "nova.demo", 25),
        ("guest_watched", "Kiran Cooks (@kiran.demo) joined Nova Rivera (@nova.demo)'s live as a guest", "", "nova.demo", 19),
        ("post_takeoff", "Nova Rivera (@nova.demo)'s post is taking off", "8,900 views 3 hours after posting, 8.1 times the usual 1,100 at that age. Morning routine #demo", "nova.demo", 120),
        ("new_post", "Kiran Cooks (@kiran.demo) posted a new video", "Trying the viral recipe #demo", "kiran.demo", 95),
        ("download_done", "Saved post from Kiran Cooks (@kiran.demo)", "2026-11-30_7400000000000000101.mp4", "kiran.demo", 94),
        ("profile_bio", "Pixel Trails (@trail.demo) changed bio", "Hiking, maps and sunsets.", "trail.demo", 240),
        ("followers_milestone", "Maya Studio (@maya.demo) passed 23,000 followers", "22,980 → 23,150", "maya.demo", 600),
        ("recording_done", "Recording of Nova Rivera (@nova.demo) saved", "nova.demo_2026-11-29.mp4 · 412 MB · 1:12:40", "nova.demo", 1500),
        ("profile_nickname", "Maya Studio (@maya.demo) changed nickname", "maya → Maya Studio", "maya.demo", 2600),
        ("live_end", "Pixel Trails (@trail.demo)'s live ended", "Lasted 0:42:10", "trail.demo", 3200),
    ]
    for kind, title, body, h, mins in ev:
        db.add_event(kind, title, body, accs[h]["id"], h, f"https://www.tiktok.com/@{h}", ts=now - mins * 60)
    seed_lives(db, data, accs, now)
    seed_followers_and_samples(db, accs, now)
    seed_post_samples(db, accs, now)
    print("demo data ready in", root)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
