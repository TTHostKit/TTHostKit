"""Build the website into site/ (published at tthostkit.github.io by the workflow in the tthostkit/tthostkit.github.io repository, which copies this folder).

Plain pages: no scripts, no trackers, no fonts or files from other sites. Every link inside the
site is relative, so it keeps working if a domain is added later; only the sitemap, the canonical
address and the link-preview image need the full address (BASE below). Pictures come from
docs/images, which are made from demo data (scripts/demo_seed.py).

    .venv\\Scripts\\python scripts\\build_site.py
"""
from __future__ import annotations

import html
import re
import shutil
import time
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "site"
IMG = ROOT / "docs" / "images"
BASE = "https://tthostkit.github.io/"          # change here if a domain is added
REPO = "https://github.com/tthostkit/tthostkit"
SETUP = REPO + "/releases/latest/download/TTHostKit-Setup.exe"  # always the newest release
NAME = "TT HostKit"
NOT_AFFILIATED = "Not affiliated with, endorsed by or sponsored by TikTok."

CSS = """
:root{--bg:#0d0f15;--card:#161924;--line:#262b3a;--text:#e9ebf3;--muted:#a3a9bd;--accent:#7c6cff;--accent2:#22d3ee;--ok:#2bd48a}
*{box-sizing:border-box}html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--bg);color:var(--text);font:16px/1.6 "Segoe UI",system-ui,-apple-system,Roboto,Arial,sans-serif}
a{color:#a99cff}a:hover{color:#fff}img{max-width:100%;height:auto;display:block}
.wrap{max-width:1040px;margin:0 auto;padding:0 20px}
header.top{border-bottom:1px solid var(--line);background:#0b0d12}
header.top .wrap{display:flex;align-items:center;gap:14px;flex-wrap:wrap;padding-top:12px;padding-bottom:12px}
.brand{display:flex;align-items:center;gap:10px;font-weight:700;font-size:19px;color:var(--text);text-decoration:none}
.brand img{width:34px;height:34px;border-radius:9px}
nav{display:flex;gap:16px;flex-wrap:wrap;margin-left:auto;font-size:15px}nav a{color:var(--muted);text-decoration:none}nav a:hover{color:#fff}
h1{font-size:clamp(30px,5.2vw,50px);line-height:1.12;margin:38px 0 12px;letter-spacing:-.5px}
h2{font-size:clamp(22px,3vw,28px);margin:44px 0 10px;line-height:1.25}h3{font-size:18px;margin:22px 0 6px}
.lead{font-size:clamp(17px,2.2vw,20px);color:#cdd1e0;max-width:760px}
.grad{background:linear-gradient(90deg,#ff5c8a,var(--accent));-webkit-background-clip:text;background-clip:text;color:transparent}
.btn{display:inline-block;background:var(--accent);color:#fff;text-decoration:none;font-weight:700;padding:13px 22px;border-radius:12px;font-size:17px}
.btn:hover{background:#8f81ff;color:#fff}.btn.ghost{background:transparent;border:1px solid var(--line);color:var(--text);font-weight:600}
.cta{display:flex;gap:12px;flex-wrap:wrap;align-items:center;margin:22px 0 8px}.small{font-size:14px;color:var(--muted)}
.shot{border:1px solid var(--line);border-radius:14px;overflow:hidden;margin:22px 0;background:#000}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:14px;margin:18px 0}
.card{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:16px 18px}
.card h3{margin-top:0}.card p{margin:6px 0 0;color:#c5c9d8;font-size:15px}.card a.more{display:inline-block;margin-top:8px;font-size:15px}
ul.plain{padding-left:20px}ul.plain li{margin:6px 0}
ol.steps{padding-left:22px}ol.steps li{margin:8px 0}
.note{background:var(--card);border:1px solid var(--line);border-left:4px solid var(--accent2);border-radius:10px;padding:12px 16px;margin:18px 0;color:#cfd3e2}
code,pre{font-family:Consolas,"Cascadia Mono",monospace;font-size:14px}pre{background:#090b10;border:1px solid var(--line);border-radius:10px;padding:12px 14px;overflow-x:auto}
.two{display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:14px}
.warn{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:14px;margin:16px 0}
.dialog{background:#1f6fd0;color:#fff;border-radius:6px;padding:16px 18px;font-size:14px;min-height:150px;display:flex;flex-direction:column}
.dialog b{font-size:17px;font-weight:600}.dialog u{margin-top:8px}.dialog .row{margin-top:auto;display:flex;gap:8px;justify-content:flex-end}
.dialog .k{border:2px solid #fff;padding:4px 14px}.dialog .hit{background:#fff;color:#1f6fd0;font-weight:700}
.doc h1{font-size:clamp(28px,4.4vw,40px)}.doc h2{border-top:1px solid var(--line);padding-top:26px}.doc h3{font-size:17px;margin:20px 0 4px;color:#fff}
.doc p{margin:6px 0 10px;color:#cfd3e2;max-width:820px}.doc code{background:#090b10;border:1px solid var(--line);border-radius:5px;padding:1px 5px}
footer{border-top:1px solid var(--line);margin-top:56px;padding:22px 0 40px;color:var(--muted);font-size:14px}
footer a{color:var(--muted)}footer .links{display:flex;gap:16px;flex-wrap:wrap;margin-bottom:10px}
"""

NAV = [("index.html", "Home"), ("download.html", "Download"), ("privacy.html", "Privacy"), ("help.html", "How do I…?")]

# One page per thing a host searches for: (file, title, description, h1, lead, picture, alt, sections)
FEATURES = [
    ("record-tiktok-live-on-pc.html", "How to record your TikTok live on a PC, automatically",
     "Record your own TikTok lives on a Windows PC without pressing anything: TT HostKit starts when you go live and saves the video with its chat.",
     "Record your TikTok live on your PC, automatically",
     "Add your account once. When you go live, the recording starts by itself and stops when you end, so every live is saved even when you forget.",
     "dark_live.png", "The Live page with a live playing and its chat, gifts and viewers beside it",
     [("How it works", ["Install the app and add your @username. No TikTok login is needed.",
                        "Leave it running in the tray, by the clock. It checks whether you are live.",
                        "When you go live it tells you, starts recording, and saves the chat, gifts, follows and battle scores next to the video.",
                        "When the live ends you get an MP4 on your own PC, ready to replay, clip or hand to your editor."]),
      ("Good to know", ["Recording uses ffmpeg, a free tool the installer fetches for you.",
                        "The video is the public stream TikTok sends to viewers, at the quality TikTok offers.",
                        "The app checks on a timer, so a very short live can be missed and the first seconds may not be caught.",
                        "It is made for your own lives and the ones you work on as an editor or moderator. Respect other creators' rights."])]),
    ("tiktok-live-replay-with-chat.html", "TikTok live replay with chat, gifts and battle scores",
     "Watch a past TikTok live again on your PC with the chat, gifts and battle scores playing back in time with the video.",
     "Replay any saved live, with its chat",
     "A saved live plays back with everything that happened around it: the chat scrolls, gifts land and the battle bar moves, all in time with the video.",
     "dark_replay.png", "Replay of a saved live with chat, gifts and the battle bar in step with the video",
     [("What you can do", ["Jump to any moment by clicking a comment, a gift or a spike on the timeline.",
                           "See who gifted most across the whole live, not only what was on screen at the end.",
                           "Search every saved chat for a name or a word and open the live at that second.",
                           "Mark the moments worth clipping and export them for your editor."]),
      ("Good to know", ["Replay needs the live to have been saved by the app while it was running. It cannot fetch lives from before you installed it.",
                        "Chat, gifts and scores are saved even when video recording is off."])]),
    ("top-gifters-tracker.html", "Top gifters tracker for TikTok lives",
     "See who your top gifters are across every live, who is new, who is fading and who to win back. A free tracker for TikTok hosts on Windows.",
     "Know your top gifters, live by live",
     "Every gift the app sees is counted, so you know who supports you most, how that changes over weeks and months, and who has gone quiet.",
     "dark_analytics_giving.png", "Gifting over a period, by day, with the top gifter of each day",
     [("What it shows", ["A leaderboard for one live, a period you pick, or all time.",
                         "Gifting over time by day, week or month, for one account or all of your accounts together.",
                         "A profile for each gifter: what they give, when they usually turn up, their biggest gift and whether they are rising or fading.",
                         "A win-back list of regular gifters who have missed your recent lives.",
                         "Diamonds as money, at a value you set yourself."]),
      ("Good to know", ["It counts the gifts sent while the app was connected to the live. Gifts from before that are not known.",
                        "The money figure is an estimate: what TikTok pays varies by region and programme."])]),
    ("tiktok-live-analytics.html", "TikTok live analytics for hosts",
     "Free TikTok live analytics on your PC: what each live earned, your best times and length, what battles are worth, follower growth and monthly goals.",
     "Live analytics a host can act on",
     "Each view answers one question in a sentence, then shows the numbers behind it: how the lives are going, when to go live, how long to stay, and what to repeat.",
     "dark_analytics_overview.png", "The Analytics overview: headline numbers, what stands out and every live in the period",
     [("Questions it answers", ["How did this month compare with last month?", "Which day, time and length earn most?",
                                "What are battles worth, and against whom?", "Do new followers come back? Who are my loyal viewers?",
                                "Am I on pace for my monthly diamond or follower goal?", "How do my accounts compare side by side?"]),
      ("Good to know", ["Pick any period, including your own dates, and compare it with the period before.",
                        "Every list sorts, exports to a spreadsheet file, and opens the detail behind a number.",
                        "The numbers cover lives the app was connected to. It does not read your TikTok Studio figures."])]),
    ("share-cards-and-clips.html", "Share cards and clips from your TikTok live, for editors",
     "Turn a saved TikTok live into thank-you cards for top gifters, battle results, recaps and highlight clips, sized for TikTok.",
     "Share cards and clips, ready to post",
     "After a live, make a top-gifters card with their profile pictures, a battle result, a recap or a highlight reel, already in TikTok's shape.",
     "card_gifters.png", "A top gifters thank-you card with profile pictures, in the 9:16 TikTok shape",
     [("What you get", ["Cards in 9:16, square or wide, kept clear of the parts of the screen TikTok covers.",
                        "Your own colours and name on every card, with a caption drafted for you.",
                        "Highlights found from the chat, gifts and viewer peaks, cut into clips or one reel.",
                        "Screenshot, screen recording with sound, and a phone-shaped presentation mode for filming the app itself."]),
      ("Good to know", ["Clips are cut from lives the app recorded. Cards only need the saved chat and gifts.",
                        "Nothing is posted for you: files are saved to your PC and you post them yourself."])]),
    ("obs-overlays.html", "Free OBS overlays for TikTok live: goal bar, gifter leaderboard, recent gifts",
     "Add a live goal bar, a top gifters leaderboard and a recent gifts feed to OBS as browser sources, driven by your TikTok live. Free, on your own PC.",
     "Overlays for OBS, fed by your live",
     "Three browser sources that update as your live goes on: a goal bar, the top gifters and the latest gifts, with a see-through background.",
     "overlays.png", "The goal bar, top gifters and latest gifts overlays over a stand-in for the live picture",
     [("How to use them", ["Switch overlays on in Settings (they are off until you do).",
                           "In OBS, add a Browser source and paste the address the app shows for the goal bar, leaderboard or recent gifts.",
                           "Go live. The overlay follows your live by itself.",
                           "Other tools can read the same numbers, and get a signal when a gift reaches a size you choose."]),
      ("Good to know", ["The overlays are served on your own PC only. Nothing outside it can reach them.",
                        "They use your brand colours from the app.",
                        "The picture above shows the three overlays with made-up names, over a plain colour where your live would be."])]),
]

HOME_CARDS = [(f[0], f[3], f[4]) for f in FEATURES]


def page(file: str, title: str, desc: str, body: str) -> str:
    e = html.escape
    nav = "".join(f'<a href="{e(h)}">{e(t)}</a>' for h, t in NAV)
    feat = "".join(f'<a href="{e(f[0])}">{e(f[3])}</a>' for f in FEATURES)
    canon = BASE + ("" if file == "index.html" else file)
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{e(canon)}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{NAME}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{e(canon)}">
<meta property="og:image" content="{BASE}img/preview.png">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="img/icon.png">
<link rel="stylesheet" href="style.css">
</head>
<body>
<header class="top"><div class="wrap">
<a class="brand" href="index.html"><img src="img/icon.png" alt="" width="34" height="34">{NAME}</a>
<nav>{nav}</nav>
</div></header>
<main class="wrap">
{body}
</main>
<footer><div class="wrap">
<div class="links">{feat}</div>
<div class="links"><a href="download.html">Download</a><a href="help.html">How do I…?</a><a href="privacy.html">Privacy</a><a href="{REPO}">Source code on GitHub</a><a href="{REPO}/issues">Report a problem</a></div>
<div>{NAME} is free and open source (MIT), made by KIT (@kit.surii). {NOT_AFFILIATED} TikTok is a trademark of its owner.</div>
</div></footer>
</body>
</html>
"""


def cta(extra: str = "") -> str:
    return (f'<div class="cta"><a class="btn" href="{SETUP}">Download for Windows</a>'
            f'<a class="btn ghost" href="download.html">Other ways to install</a></div>'
            f'<p class="small">Free. Windows 10 and 11. No TikTok login needed. {extra}</p>')


def shot(name: str, alt: str) -> str:
    w, h = SIZES[name]
    return f'<div class="shot"><img src="img/{name}" alt="{html.escape(alt)}" width="{w}" height="{h}" loading="lazy"></div>'


def ul(items: list[str], cls: str = "plain", tag: str = "ul") -> str:
    return f'<{tag} class="{cls}">' + "".join(f"<li>{html.escape(i)}</li>" for i in items) + f"</{tag}>"


def home() -> str:
    cards = "".join(f'<div class="card"><h3>{html.escape(h)}</h3><p>{html.escape(lead)}</p><a class="more" href="{f}">See how</a></div>'
                    for f, h, lead in HOME_CARDS)
    return (f'<h1>The live host\'s toolkit.<br><span class="grad">Record, replay and grow.</span></h1>'
            f'<p class="lead">{NAME} is a free Windows app for TikTok live hosts and their editors. It saves every live with its chat, gifts and battle '
            f'scores, replays them, and shows who gives, when to go live and what to repeat.</p>'
            + cta() + shot("dark_dashboard.webp", f"The {NAME} dashboard: who is live, follower growth and recent activity")
            + "<h2>Who it is for</h2>"
            + '<div class="grid"><div class="card"><h3>Hosts</h3><p>Never lose a live. Know your top gifters, your best times and whether you are on pace for the month.</p></div>'
              '<div class="card"><h3>Editors</h3><p>Get the recording, the moments worth clipping and ready-made share cards without asking the host for anything.</p></div>'
              '<div class="card"><h3>Moderators and managers</h3><p>Follow several accounts from one place, with a view that leaves the money out.</p></div></div>'
            + "<h2>What it does</h2>" + f'<div class="grid">{cards}</div>'
            + "<h2>Yours, on your PC</h2>"
            + ul(["Free, with the source code open for anyone to read.", "No account to create and no TikTok login needed.",
                  "Your recordings, chats and numbers are saved on your own PC and are not uploaded anywhere by the app.",
                  "No adverts, no tracking, no telemetry."])
            + '<p><a href="privacy.html">Read exactly what the app connects to</a>.</p>'
            + "<h2>Get it</h2>" + cta()
            + f'<div class="note">{NAME} was called TikTok Watch before version 2.0. If you have the old one, uninstall it and install {NAME}: '
              f'your recordings and data stay where they are.</div>')


def feature(f: tuple) -> str:
    _file, _t, _d, h1, lead, pic, alt, sections = f
    body = f"<h1>{html.escape(h1)}</h1><p class=\"lead\">{html.escape(lead)}</p>" + cta() + shot(pic.replace(".png", ".webp"), alt)
    for i, (head, items) in enumerate(sections):
        body += f"<h2>{html.escape(head)}</h2>" + ul(items, "steps" if head.startswith("How") else "plain", "ol" if head.startswith("How") else "ul")
    others = "".join(f'<div class="card"><h3>{html.escape(o[3])}</h3><a class="more" href="{o[0]}">See how</a></div>' for o in FEATURES if o[0] != f[0])
    return body + "<h2>Get it</h2>" + cta() + f'<h2>More in {NAME}</h2><div class="grid">{others}</div>'


def download() -> str:
    return (f"<h1>Download {NAME}</h1><p class=\"lead\">Two ways to install. Both end with the same app; pick the one you are comfortable with.</p>"
            "<h2>1. The installer (easiest)</h2>"
            f'<div class="cta"><a class="btn" href="{SETUP}">Download TTHostKit-Setup.exe</a></div>'
            + ul(["Open the file you downloaded and press Install.",
                  "It installs for you only, with no administrator rights, and adds Start menu and Desktop shortcuts.",
                  "The first install needs the internet and a few minutes: it fetches the parts the app runs on (Python packages, plus Python and ffmpeg if your PC has none).",
                  "To update later, run the newest installer again or use the update button inside the app. Your settings and data are kept.",
                  "To remove it, use Windows Settings, Apps, TT HostKit, Uninstall. Your recordings, data and settings are kept."], "steps", "ol")
            + "<h3>Windows will warn you. Here is why, and the two clicks</h3>"
            "<p>The installer is not signed with a paid certificate, so Windows shows a blue “Windows protected your PC” box the first time. "
            "That box appears for any new program from a small developer. Check the file against the checksum below if you want to be sure it is ours, then:</p>"
            '<div class="warn"><div class="dialog"><b>Windows protected your PC</b><span>Microsoft Defender SmartScreen prevented an unrecognised app from starting.</span>'
            '<u>More info</u><div class="row"><span class="k">Don\'t run</span></div></div>'
            '<div class="dialog"><b>Windows protected your PC</b><span>App: TTHostKit-Setup.exe<br>Publisher: Unknown publisher</span>'
            '<div class="row"><span class="k hit">Run anyway</span><span class="k">Don\'t run</span></div></div></div>'
            '<p class="small">A drawing of the two steps, not a screenshot: click <b>More info</b>, then <b>Run anyway</b>.</p>'
            "<h2>2. One line in PowerShell</h2>"
            "<p>Open PowerShell (press the Windows key, type PowerShell, press Enter), paste this line and press Enter:</p>"
            "<pre>irm https://raw.githubusercontent.com/tthostkit/tthostkit/main/get.ps1 | iex</pre>"
            "<p>It downloads the newest release and sets it up the same way as the installer. Run the same line again to update.</p>"
            "<h2>Check your download</h2>"
            f'<p>Every release lists a SHA-256 checksum for each file in <code>SHA256SUMS.txt</code> on the <a href="{REPO}/releases/latest">release page</a>. '
            "To check the installer, run this in PowerShell in the folder you saved it to and compare the result with that file:</p>"
            "<pre>Get-FileHash .\\TTHostKit-Setup.exe -Algorithm SHA256</pre>"
            "<h2>Coming from TikTok Watch?</h2>"
            f"<p>{NAME} is the new name of TikTok Watch, and the old versions have been withdrawn. Install {NAME}; the installer offers to remove the old program for you. "
            "Your recordings and data stay where they are, and your settings are carried over the first time the new app starts.</p>"
            "<h2>What you need</h2>" + ul(["Windows 10 or 11.", "An internet connection that can reach TikTok.", "About 1.5 GB of disk space for the app, plus room for your recordings."]))


def privacy() -> str:
    return (f"<h1>Privacy</h1><p class=\"lead\">{NAME} runs on your PC and keeps what it saves there. There is no {NAME} account, no server of ours, and nothing that reports back to us.</p>"
            "<h2>What stays on your PC</h2>"
            + ul(["Recordings, saved chats, gifts, follower history and every number in Analytics.", "Your settings and notes.",
                  "If you choose to sign in to TikTok inside the app's browser, that sign-in is kept on your PC like in any browser. The app never sees or stores your password. Signing in is optional."])
            + "<h2>What the app connects to</h2>"
            + ul(["TikTok, to check the accounts you added, play and record lives, and read live chat. This is the same public information a viewer sees.",
                  "A signing service (Euler Stream) used by the open-source TikTokLive library to open the live chat connection. It receives the username of the live being connected to.",
                  "GitHub, to see whether a newer version exists and to download it, and the Python package index when you update the download tools.",
                  "ntfy.sh, only if you switch on phone notifications. Alerts then pass through that free service to your phone. It is off unless you turn it on.",
                  "Your own PC only, for the OBS overlays, if you switch them on."])
            + "<h2>What it does not do</h2>"
            + ul(["No telemetry, analytics or crash reports are sent to anyone.", "No adverts.", "Nothing is posted to TikTok on your behalf.",
                  "This website has no trackers, cookies or scripts."])
            + f'<p>The app is open source, so every claim here can be checked in <a href="{REPO}">the code</a>.</p>'
            f"<h2>Use it fairly</h2><p>{NAME} is meant for your own lives and for people who work on them with you. Recordings of other people belong to them: "
            "respect creators' rights and privacy, and your local law.</p>")


# Where the help's links to other documents go on the site (the documents themselves live in the repo).
DOC_LINKS = {"getting-started.md": "download.html", "troubleshooting.md": "help.html#16-when-something-is-wrong", "updating.md": "help.html#15-updates",
             "user-guide.md": "index.html", "settings.md": REPO + "/blob/main/docs/settings.md", "../CHANGELOG.md": REPO + "/blob/main/CHANGELOG.md",
             "README.md": "help.html", "faq.md": "help.html"}


def slug(text: str) -> str:
    """The anchor GitHub gives a heading, so the help's own contents list keeps working."""
    return re.sub(r"[^a-z0-9 -]", "", text.lower().replace("`", "")).strip().replace(" ", "-")


def inline(text: str) -> str:
    t = html.escape(text, quote=False)
    t = re.sub(r"`([^`]+)`", r"<code>\1</code>", t)
    t = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", t)

    def link(m):
        href = m.group(2)
        base, _, frag = href.partition("#")
        if base in DOC_LINKS:
            href = DOC_LINKS[base] if not frag or "#" in DOC_LINKS[base] else DOC_LINKS[base] + "#" + frag
        return f'<a href="{html.escape(href)}">{m.group(1)}</a>'
    return re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", link, t)


def markdown(text: str) -> str:
    """The small part of Markdown the help uses: headings, paragraphs, lists, quotes, code blocks, bold, code and links."""
    out: list[str] = []
    para: list[str] = []
    kind = ""                                        # the list being written: "ol", "ul" or ""

    def flush() -> None:
        nonlocal kind
        if para:
            out.append("<p>" + inline(" ".join(para)) + "</p>")
            para.clear()
        if kind:
            out.append(f"</{kind}>")
            kind = ""
    lines = text.splitlines()
    i = 0
    while i < len(lines):
        ln = lines[i]
        if ln.startswith("```"):
            flush()
            j = i + 1
            while j < len(lines) and not lines[j].startswith("```"):
                j += 1
            out.append("<pre>" + html.escape(chr(10).join(lines[i + 1:j])) + "</pre>")
            i = j + 1
            continue
        m = re.match(r"(#{1,3}) (.+)", ln)
        item = re.match(r"(\d+\.|-) (.+)", ln)
        if m:
            flush()
            n, head = len(m.group(1)), m.group(2).strip()
            out.append(f"<h{n}>{inline(head)}</h{n}>" if n == 1 else f'<h{n} id="{slug(head)}">{inline(head)}</h{n}>')
        elif item:
            want = "ul" if item.group(1) == "-" else "ol"
            if para or kind != want:
                flush()
                out.append(f'<{want} class="{"plain" if want == "ul" else "steps"}">')
                kind = want
            out.append("<li>" + inline(item.group(2)) + "</li>")
        elif ln.startswith("> "):
            flush()
            out.append('<div class="note">' + inline(ln[2:]) + "</div>")
        elif not ln.strip():
            flush()
        elif ln.startswith(("|", "<", "![")):          # tables, raw HTML and pictures are not used by the help
            flush()
        else:
            if kind:
                flush()
            para.append(ln.strip())
        i += 1
    flush()
    return chr(10).join(out)


def help_page() -> str:
    body = markdown((ROOT / "docs" / "faq.md").read_text(encoding="utf-8"))
    body = body.replace("<h1>", '<h1 class="doc">', 1)
    return '<div class="doc">' + body + "</div>" + "<h2>Get it</h2>" + cta()


SIZES: dict[str, tuple[int, int]] = {}


def images() -> None:
    (OUT / "img").mkdir(parents=True, exist_ok=True)
    need = {"dark_dashboard.png"} | {f[5] for f in FEATURES}
    for n in sorted(need):
        im = Image.open(IMG / n).convert("RGB")
        if im.width > 1400:
            im = im.resize((1400, round(im.height * 1400 / im.width)), Image.LANCZOS)
        out = n.replace(".png", ".webp")
        im.save(OUT / "img" / out, "WEBP", quality=84, method=6)
        SIZES[out] = im.size
    icon = Image.open(ROOT / "assets" / "app_512.png").convert("RGBA").resize((128, 128), Image.LANCZOS)
    icon.save(OUT / "img" / "icon.png", optimize=True)
    ban = Image.open(ROOT / "docs" / "promo" / "tthostkit_banner.png").convert("RGB")   # 1600x640 -> the 1200x630 link-preview shape
    ban = ban.resize((round(ban.width * 630 / ban.height), 630), Image.LANCZOS).crop((0, 0, 1200, 630))
    ban.save(OUT / "img" / "preview.png", optimize=True)


def main() -> None:
    if OUT.exists():
        shutil.rmtree(OUT, ignore_errors=True)  # a synced folder can hold on to an emptied directory for a moment
    images()
    (OUT / "style.css").write_text(CSS.strip() + "\n", encoding="utf-8")
    pages = [("index.html", f"{NAME}: record, replay and analyse your TikTok lives (free, Windows)",
              f"{NAME} is a free Windows app for TikTok live hosts and editors: automatic recording, replay with chat and gifts, top gifters, analytics, "
              "share cards and OBS overlays.", home()),
             ("download.html", f"Download {NAME} for Windows", f"Download {NAME} free for Windows 10 and 11: a double-click installer or one line in PowerShell, with checksums.", download()),
             ("help.html", f"How do I…? Every {NAME} task, answered", f"Short answers for {NAME}: setting up, alerts, recording, replay, gifters, analytics, clips, storage and fixing problems.", help_page()),
             ("privacy.html", f"Privacy: what {NAME} keeps and what it connects to", f"{NAME} keeps your recordings and data on your own PC. No account, no telemetry. Exactly what it connects to.", privacy())]
    pages += [(f[0], f"{f[1]} | {NAME}", f[2], feature(f)) for f in FEATURES]
    for file, title, desc, body in pages:
        (OUT / file).write_text(page(file, title, desc, body), encoding="utf-8")
    day = time.strftime("%Y-%m-%d")
    urls = "".join(f"<url><loc>{BASE}{'' if f == 'index.html' else f}</loc><lastmod>{day}</lastmod></url>\n" for f, *_ in pages)
    (OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + urls + "</urlset>\n", encoding="utf-8")
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {BASE}sitemap.xml\n", encoding="utf-8")
    (OUT / ".nojekyll").write_text("", encoding="utf-8")
    total = sum(p.stat().st_size for p in OUT.rglob("*") if p.is_file())
    print(f"site/: {len(pages)} pages, {total / 1024:,.0f} KB in all")


if __name__ == "__main__":
    main()
