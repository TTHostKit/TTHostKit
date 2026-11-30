"""Build a fictional demo dataset for documentation screenshots (no real people).

    .venv\\Scripts\\python -X utf8 scripts\\demo_seed.py <demo_dir>

Then render it with:
    set TIKTOKWATCH_SETTINGS_DIR=<demo_dir>\\settings & set TIKTOKWATCH_DEMO=1
    .venv\\Scripts\\python -X utf8 -m tiktokwatch --no-engine --screenshots docs\\images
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

from tiktokwatch.db import Database  # noqa: E402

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


def main(root: Path) -> None:
    root.mkdir(parents=True, exist_ok=True)
    data = root / "data"
    settings_dir = root / "settings"
    settings_dir.mkdir(exist_ok=True)
    (settings_dir / "settings.json").write_text(json.dumps({
        "storage.data_root": str(data), "general.start_with_windows": False, "notify.ntfy_topic": "tiktokwatch-demo1234abcd",
        "notify.ntfy_enabled": True,
    }, indent=1), encoding="utf-8")
    dbf = data / "tiktokwatch.sqlite3"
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
        for j in range(5):
            pid = str(7400000000000000000 + i * 100 + j)
            ts = now - j * 86400 * (1 + i) - 3600 * j
            a, b = PALETTE[(i + j) % len(PALETTE)]
            img = gradient(270, 480, a, b, i * 10 + j)
            tp = thumbs / h / f"{pid}.jpg"
            tp.parent.mkdir(parents=True, exist_ok=True)
            img.save(tp, quality=88)
            db.add_post(aid, {"id": pid, "url": f"https://www.tiktok.com/@{h}/video/{pid}",
                              "title": ["Morning routine", "Trying the viral recipe", "Sunset from the ridge",
                                        "Behind the scenes", "Q&A answers"][j] + " #demo",
                              "created_ts": ts, "duration": 15 + j * 9, "views": 1200 * (j + 1) * (i + 2),
                              "kind": "photo" if j == 3 else "video"}, baseline=False)
            db.update_post(aid, pid, downloaded=1, thumb_path=str(tp), file_path=str(tp))
    accs = {a["handle"]: a for a in db.accounts()}
    ev = [
        ("live_start", "Nova Rivera (@nova.demo) is LIVE", "Q&A + dance requests", "nova.demo", 27),
        ("audience_spotted", "Maya Studio (@maya.demo) commented in Nova Rivera (@nova.demo)'s live", "love this!!", "nova.demo", 25),
        ("guest_watched", "Kiran Cooks (@kiran.demo) joined Nova Rivera (@nova.demo)'s live as a guest", "", "nova.demo", 19),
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
    for i, (h, mins, dur, peak, com, dia) in enumerate([("nova.demo", 27, 0, 1830, 2412, 15400),
                                                       ("trail.demo", 3200, 2530, 240, 310, 820),
                                                       ("nova.demo", 1500 + 72, 4360, 2210, 3120, 22030)]):
        sid = db.start_session(accs[h]["id"], str(7713 + i), "Live")
        db.update_session(sid, started_ts=now - mins * 60, ended_ts=(now - mins * 60 + dur) if dur else None,
                          peak_viewers=peak, comments=com, diamonds=dia)
    print("demo data ready in", root)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
