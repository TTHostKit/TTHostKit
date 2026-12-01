"""Build the website into site/ (published at tthostkit.github.io by the workflow in the
tthostkit/tthostkit.github.io repository, which copies this folder).

Plain pages: no scripts, no trackers, no fonts or files from other sites; every effect is CSS, and
it is switched off for people who ask their device for less motion. Every link inside the site is
relative, so it keeps working if a domain is added later; only the sitemap, the canonical address
and the link-preview image need the full address (BASE below). Pictures come from docs/images,
which are made from demo data (scripts/demo_seed.py).

    python scripts/build_site.py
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
GOOGLE_VERIFY = "googlee1df1271748dc164.html"  # Google Search Console ownership file (not a secret)
REPO = "https://github.com/tthostkit/tthostkit"
SETUP = REPO + "/releases/latest/download/TTHostKit-Setup.exe"  # always the newest release
NAME = "TT HostKit"
NOT_AFFILIATED = "Not affiliated with, endorsed by or sponsored by TikTok."

CSS = """
/* Leasha's look: the dark ground and indigo from the logo, blue as a fill only (buttons, marks), orange for
   accent words on the dark ground, lime for small highlights; words in blue use the lighter text-safe tint. */
:root{--bg:#0c0429;--bg2:#100636;--card:#130743;--card2:#1a0b57;--line:rgba(205,203,216,.13);--line2:rgba(205,203,216,.26);
--text:#ffffff;--muted:#b5b2c6;--soft:#cdcbd8;--accent:#0a79db;--accentdk:#0866bd;--link:#3d93e6;--accent2:#ff9933;--lime:#a1b002;--ok:#a1b002;--r:18px}
*{box-sizing:border-box}html{-webkit-text-size-adjust:100%;scroll-behavior:smooth;scroll-padding-top:84px}
body{margin:0;background:var(--bg);color:var(--text);font:16px/1.6 Aptos,"Segoe UI Variable Text","Segoe UI",system-ui,-apple-system,Roboto,"Helvetica Neue",Arial,sans-serif;
-webkit-font-smoothing:antialiased;overflow-x:hidden}
a{color:var(--link);text-decoration:none}a:hover{color:#fff}img{max-width:100%;height:auto;display:block}
.wrap{max-width:1180px;margin:0 auto;padding:0 22px}
h1,h2,h3{font-family:"Aptos Display",Aptos,"Segoe UI Variable Display","Segoe UI",system-ui,-apple-system,Roboto,Arial,sans-serif;letter-spacing:-.02em;margin:0}
h1{font-size:clamp(38px,6.6vw,76px);line-height:1.03;font-weight:800}
h2{font-size:clamp(28px,4vw,46px);line-height:1.1;font-weight:750}
h3{font-size:20px;line-height:1.25;font-weight:650}
.grad{color:var(--accent2)}
.lead{font-size:clamp(17px,2vw,21px);color:var(--soft);max-width:680px;margin:20px 0 0}
.eyebrow{display:inline-flex;align-items:center;gap:10px;font-size:13px;font-weight:650;letter-spacing:.12em;text-transform:uppercase;color:var(--soft)}
.eyebrow::before{content:"";width:26px;height:2px;background:var(--accent2);flex:none}
.center{text-align:center}.center .lead{margin-left:auto;margin-right:auto}
section{padding:clamp(56px,9vw,112px) 0;position:relative}

header.top{position:sticky;top:0;z-index:50;background:rgba(12,4,41,.78);backdrop-filter:saturate(160%) blur(16px);-webkit-backdrop-filter:saturate(160%) blur(16px);border-bottom:1px solid var(--line)}
header.top .wrap{display:flex;align-items:center;gap:18px;height:64px}
.brand{display:flex;align-items:center;gap:11px;font-weight:750;font-size:19px;color:var(--text);letter-spacing:-.01em}
.brand img{width:34px;height:34px;border-radius:10px;box-shadow:0 0 0 1px var(--line2);flex:none}.brand,nav a{white-space:nowrap}
.cols>*,.grid3>*,.shield>*,.bento>*,.row>*{min-width:0}pre{max-width:100%}
nav{display:flex;gap:4px;margin-left:auto;align-items:center}
nav a{color:var(--muted);font-size:15px;padding:8px 12px;border-radius:10px}nav a:hover{color:#fff;background:rgba(255,255,255,.06)}
nav a.dl{color:#fff;background:var(--accent);font-weight:650;margin-left:8px;box-shadow:0 6px 22px -8px var(--accent)}nav a.dl:hover{background:var(--accentdk)}

.btn{display:inline-flex;align-items:center;gap:10px;background:var(--accent);color:#fff;font-weight:700;padding:15px 26px;border-radius:14px;font-size:19px;
box-shadow:0 14px 40px -12px rgba(10,121,219,.9),inset 0 1px 0 rgba(255,255,255,.25);transition:transform .18s,box-shadow .18s,background .18s}
.btn:hover{transform:translateY(-2px);background:var(--accentdk);color:#fff;box-shadow:0 20px 50px -12px rgba(10,121,219,1),inset 0 1px 0 rgba(255,255,255,.3)}
.btn svg{width:20px;height:20px;flex:none}
.btn.ghost{background:rgba(255,255,255,.05);border:1px solid var(--line2);box-shadow:none;font-weight:600}.btn.ghost:hover{background:rgba(255,255,255,.1)}
.cta{display:flex;gap:12px;flex-wrap:wrap;align-items:center;margin:30px 0 14px}.center .cta{justify-content:center}
.small{font-size:14px;color:var(--muted)}
.ticks{display:flex;gap:8px 20px;flex-wrap:wrap;font-size:14.5px;color:var(--soft);padding:0;margin:0;list-style:none}.center .ticks{justify-content:center}
.ticks li{display:flex;align-items:center;gap:7px}.ticks li::before{content:"";width:16px;height:16px;border-radius:50%;background:var(--ok) url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 16 16'%3E%3Cpath d='M4.2 8.3l2.4 2.4 5-5.2' fill='none' stroke='%230c0429' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'/%3E%3C/svg%3E") center/16px no-repeat;flex:none}

.hero{padding:clamp(48px,7vw,92px) 0 0;overflow:hidden}
.aurora{position:absolute;inset:-20% -10% auto -10%;height:900px;pointer-events:none;z-index:0;filter:blur(70px);opacity:.75}
.aurora i{position:absolute;border-radius:50%;animation:drift 18s ease-in-out infinite alternate}
.aurora i:nth-child(1){width:560px;height:560px;left:6%;top:4%;background:#0a79db}
.aurora i:nth-child(2){width:460px;height:460px;right:6%;top:0;background:#3b1fb8;animation-duration:22s;animation-delay:-6s;opacity:.85}
.aurora i:nth-child(3){width:420px;height:420px;left:40%;top:36%;background:#ff9933;animation-duration:26s;animation-delay:-11s;opacity:.16}
@keyframes drift{0%{transform:translate(0,0) scale(1)}100%{transform:translate(60px,40px) scale(1.18)}}
.hero .wrap{position:relative;z-index:1}
.pill{display:inline-flex;align-items:center;gap:9px;padding:7px 14px 7px 9px;border-radius:999px;border:1px solid var(--line2);background:rgba(255,255,255,.05);font-size:14px;color:var(--soft);margin-bottom:24px}
.pill b{background:var(--accent2);color:#0c0429;border-radius:999px;padding:2px 9px;font-size:12px;letter-spacing:.04em}
.stage{position:relative;margin:clamp(40px,6vw,72px) auto 0;max-width:1120px;perspective:1800px}
.window{border-radius:16px 16px 0 0;border:1px solid var(--line2);border-bottom:0;background:#0a0322;overflow:hidden;
box-shadow:0 -30px 120px -20px rgba(10,121,219,.55),0 0 0 1px rgba(255,255,255,.04);transform:rotateX(9deg);transform-origin:50% 100%;animation:rise 1.1s cubic-bezier(.2,.8,.2,1) both}
@keyframes rise{from{opacity:0;transform:rotateX(22deg) translateY(60px)}to{opacity:1;transform:rotateX(9deg)}}
.window .bar{height:34px;display:flex;align-items:center;gap:7px;padding:0 14px;background:#130743;border-bottom:1px solid var(--line)}
.window .bar i{width:11px;height:11px;border-radius:50%;background:#33276e}.window .bar span{margin-left:10px;font-size:12.5px;color:var(--muted)}
.float{position:absolute;border-radius:16px;overflow:hidden;border:1px solid var(--line2);box-shadow:0 30px 70px -18px rgba(0,0,0,.85);animation:bob 7s ease-in-out infinite}
.float.a{width:19%;right:-2.5%;bottom:9%;animation-delay:-2s}.float.b{width:27%;left:-3%;bottom:16%}
@keyframes bob{0%,100%{transform:translateY(0)}50%{transform:translateY(-14px)}}
.fade{position:absolute;left:0;right:0;bottom:0;height:120px;background:linear-gradient(transparent,var(--bg));z-index:2;pointer-events:none}

.strip{border-top:1px solid var(--line);border-bottom:1px solid var(--line);background:var(--bg2);padding:26px 0}
.nums{display:grid;grid-template-columns:repeat(4,1fr);gap:18px;text-align:center}
.nums b{display:block;font-size:clamp(24px,3.2vw,38px);font-weight:800;letter-spacing:-.02em;color:var(--lime)}
.nums span{color:var(--muted);font-size:14.5px}

.bento{display:grid;grid-template-columns:repeat(6,1fr);gap:16px;margin-top:44px}
.tile{position:relative;grid-column:span 2;background:linear-gradient(180deg,var(--card2),var(--card));border:1px solid var(--line);border-radius:var(--r);padding:24px 24px 0;overflow:hidden;
display:flex;flex-direction:column;color:var(--text);transition:transform .25s,border-color .25s,box-shadow .25s;min-height:330px}
.tile.w3{grid-column:span 3}.tile.w4{grid-column:span 4}
.tile:hover{transform:translateY(-4px);border-color:rgba(10,121,219,.55);box-shadow:0 26px 60px -24px rgba(10,121,219,.55);color:var(--text)}
.tile::before{content:"";position:absolute;inset:0;background:radial-gradient(600px circle at 20% -10%,rgba(10,121,219,.16),transparent 55%);pointer-events:none}
.tile p{color:var(--muted);margin:8px 0 0;font-size:15.5px;max-width:460px}
.tile .go{margin-top:12px;font-size:15px;font-weight:600;color:var(--link)}.tile:hover .go{color:#fff}
.tile .pic{border-radius:12px 12px 0 0;border:1px solid var(--line2);border-bottom:0;overflow:hidden;margin-top:auto;box-shadow:0 -18px 50px -20px rgba(0,0,0,.8);transform:translateY(8px);transition:transform .35s}
.tile .go+.pic{margin-top:22px}.tile{justify-content:space-between}
.tile:hover .pic{transform:translateY(0)}.tile .pic img{width:100%;height:210px;object-fit:cover;object-position:0 0}
.tile.tall .pic img{height:250px}.tile .pic.portrait{max-width:230px;margin-left:auto;margin-right:auto}.tile .pic.portrait img{height:250px;object-position:50% 0}
.icon{width:44px;height:44px;border-radius:12px;display:grid;place-items:center;background:rgba(10,121,219,.16);border:1px solid rgba(10,121,219,.35);margin-bottom:16px}
.icon svg{width:22px;height:22px;stroke:#cdcbd8;fill:none;stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round}

.row{display:grid;grid-template-columns:1fr 1.15fr;gap:clamp(28px,5vw,72px);align-items:center;margin-top:clamp(48px,7vw,96px)}
.row.flip .txt{order:2}
.row .txt p{color:var(--soft);font-size:17px;margin:14px 0 0}
.row ul{padding:0;margin:18px 0 0;list-style:none}.row li{position:relative;padding-left:28px;margin:10px 0;color:var(--soft)}
.row li::before{content:"";position:absolute;left:2px;top:8px;width:11px;height:11px;border-radius:2px;background:var(--accent)}
.frame{border-radius:16px;border:1px solid var(--line2);overflow:hidden;background:#0a0322;box-shadow:0 40px 90px -30px rgba(10,121,219,.5),0 0 0 1px rgba(255,255,255,.03)}
.frame.glow2{box-shadow:0 40px 90px -30px rgba(161,176,2,.30)}.frame.glow3{box-shadow:0 40px 90px -30px rgba(255,153,51,.30)}
.frame.narrow{max-width:340px;margin:0 auto}

.grid3{display:grid;grid-template-columns:repeat(3,1fr);gap:16px;margin-top:40px}
.card{background:linear-gradient(180deg,var(--card2),var(--card));border:1px solid var(--line);border-radius:var(--r);padding:24px;display:block}
.card p{margin:8px 0 0;color:var(--muted);font-size:15.5px}
a.card{transition:transform .2s,border-color .2s}a.card:hover{transform:translateY(-3px);border-color:rgba(10,121,219,.55)}
.step b{display:grid;place-items:center;width:40px;height:40px;border-radius:8px;background:var(--accent);color:#fff;font-weight:800;margin-bottom:16px}
.band{background:radial-gradient(900px 420px at 50% 0,rgba(10,121,219,.22),transparent 70%),var(--bg2);border-top:1px solid var(--line);border-bottom:1px solid var(--line)}
.shield{display:grid;grid-template-columns:repeat(4,1fr);gap:16px;margin-top:40px}
.final{margin:0 22px}.final .box{max-width:1136px;margin:0 auto;border-radius:28px;padding:clamp(40px,6vw,76px) 24px;text-align:center;position:relative;overflow:hidden;
background:linear-gradient(120deg,#15084b,#0b3f8f 70%,#0a79db);border:1px solid var(--line2)}
.final .box::before{content:"";position:absolute;inset:-40%;background:conic-gradient(from 0deg,transparent,rgba(255,255,255,.14),transparent 30%);animation:spin 14s linear infinite}
@keyframes spin{to{transform:rotate(360deg)}}.final .box>*{position:relative}
.final .btn{background:#fff;color:#15084b;box-shadow:0 18px 50px -14px rgba(0,0,0,.6)}.final .btn:hover{background:#f2f5f7;color:#15084b}
.note{background:var(--card);border:1px solid var(--line);border-left:3px solid var(--accent2);border-radius:12px;padding:14px 18px;margin:22px 0;color:var(--soft)}

.page{padding-top:clamp(40px,6vw,76px)}.page h1{font-size:clamp(34px,5.4vw,60px)}
.cols{display:grid;grid-template-columns:repeat(2,1fr);gap:16px;margin-top:36px}
ul.plain,ol.steps{padding-left:22px;color:var(--soft)}ul.plain li,ol.steps li{margin:8px 0}
code,pre{font-family:"Cascadia Mono",Consolas,monospace;font-size:14px}pre{background:#07021c;border:1px solid var(--line2);border-radius:12px;padding:14px 16px;overflow-x:auto;color:#d9dcf0}
.warn{display:grid;grid-template-columns:repeat(2,1fr);gap:14px;margin:18px 0}
.dialog{background:#1f6fd0;color:#fff;border-radius:8px;padding:18px 20px;font-size:14px;min-height:160px;display:flex;flex-direction:column}
.dialog b{font-size:18px;font-weight:600}.dialog u{margin-top:8px}.dialog .r{margin-top:auto;display:flex;gap:8px;justify-content:flex-end}
.dialog .k{border:2px solid #fff;padding:4px 14px}.dialog .hit{background:#fff;color:#1f6fd0;font-weight:700}
.doc{max-width:860px}.doc h1{font-size:clamp(32px,5vw,52px)}.doc h2{font-size:clamp(22px,3vw,30px);border-top:1px solid var(--line);padding-top:30px;margin-top:44px}
.doc h3{font-size:17.5px;margin:24px 0 4px;color:#fff}.doc p{margin:6px 0 10px;color:var(--soft)}
.doc code{background:#07021c;border:1px solid var(--line);border-radius:6px;padding:1px 6px}
.doc h2#contents+ol.steps{columns:2;column-gap:36px}.doc h1+p{font-size:19px}
.doc.wide{max-width:1040px}.doc figure{margin:22px 0}.doc .gallery{display:grid;grid-template-columns:repeat(2,1fr);gap:14px;margin:22px 0}.doc .gallery figure{margin:0}
.tablewrap{overflow-x:auto;margin:14px 0 22px;border:1px solid var(--line);border-radius:14px;background:var(--card)}
table{border-collapse:collapse;width:100%;font-size:14.5px}th,td{text-align:left;padding:10px 14px;border-bottom:1px solid var(--line);vertical-align:top}
th{font-size:12.5px;letter-spacing:.08em;text-transform:uppercase;color:var(--muted);background:rgba(255,255,255,.03);white-space:nowrap}tbody tr:last-child td{border-bottom:0}td:first-child{color:#fff;font-weight:600}td{color:var(--soft)}

footer{border-top:1px solid var(--line);margin-top:clamp(56px,8vw,96px);padding:44px 0 46px;color:var(--muted);font-size:14.5px;background:var(--bg2)}
.fcols{display:grid;grid-template-columns:1.4fr 1fr 1fr 1fr;gap:28px}footer h4{margin:0 0 12px;font-size:13px;letter-spacing:.1em;text-transform:uppercase;color:var(--soft)}
footer a{display:block;color:var(--muted);padding:4px 0}footer a:hover{color:#fff}footer a.brand{display:flex}.legal{margin-top:30px;padding-top:20px;border-top:1px solid var(--line);font-size:13.5px}

@supports (animation-timeline:view()){.reveal{animation:appear linear both;animation-timeline:view();animation-range:entry 0% entry 38%}
@keyframes appear{from{opacity:0;transform:translateY(34px) scale(.985)}to{opacity:1;transform:none}}}

@media (max-width:900px){
 .bento{grid-template-columns:1fr 1fr}.tile,.tile.w3,.tile.w4{grid-column:span 1;min-height:0}.tile.w4{grid-column:span 2}
 .row,.row.flip{grid-template-columns:1fr}.row.flip .txt{order:0}.grid3,.shield{grid-template-columns:1fr 1fr}.fcols{grid-template-columns:1fr 1fr}
 .float.b{display:none}.float.a{width:26%;right:1%}.doc h2#contents+ol.steps{columns:1}.doc .gallery{grid-template-columns:1fr}
}
@media (max-width:620px){
 header.top .wrap{height:58px;gap:8px}nav a{display:none}nav a.dl,nav a.keep{display:inline-block}nav a.keep{padding:8px 8px}.brand{font-size:17px}
 .bento,.grid3,.shield,.cols,.warn{grid-template-columns:1fr}.tile.w4{grid-column:span 1}.nums{grid-template-columns:1fr 1fr;gap:22px 10px}
 .btn{width:100%;justify-content:center}.cta{gap:10px}.window{transform:none;animation:none;border-radius:12px 12px 0 0}.window .bar{height:26px}
 .float{display:none}.fade{height:60px}.tile .pic img{height:180px}.final{margin:0 14px}
}
@media (prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}html{scroll-behavior:auto}.window{transform:none}}
"""

ICONS = {  # simple line drawings, one per feature
    "record": "<circle cx='12' cy='12' r='8'/><circle cx='12' cy='12' r='3' fill='currentColor' stroke='none'/>",
    "replay": "<path d='M4 12a8 8 0 1 0 2.6-5.9'/><path d='M4 4v4h4'/><path d='M10.5 9.2v5.6l4.6-2.8z'/>",
    "gift": "<rect x='4' y='10' width='16' height='10' rx='2'/><path d='M3 7h18v3H3zM12 7v13'/><path d='M12 7C10.800 3.600 6.800 3.800 7.400 6.400 7.800 8 12 7 12 7zM12 7c1.200-3.400 5.200-3.200 4.600-.6C16.200 8 12 7 12 7z'/>",
    "chart": "<path d='M4 20V5M4 20h16'/><path d='M8 16v-4M12 16V8M16 16v-6'/>",
    "share": "<rect x='5' y='3' width='14' height='18' rx='3'/><path d='M9 9h6M9 13h6M9 17h3'/>",
    "layers": "<path d='M12 3l9 5-9 5-9-5z'/><path d='M3 13l9 5 9-5'/>",
    "lock": "<rect x='5' y='11' width='14' height='9' rx='2'/><path d='M8 11V8a4 4 0 0 1 8 0v3'/>",
    "user": "<circle cx='12' cy='8' r='4'/><path d='M4 20c1.500-4 4.500-5 8-5s6.500 1 8 5'/>",
    "eye": "<path d='M2 12s3.500-7 10-7 10 7 10 7-3.500 7-10 7S2 12 2 12z'/><circle cx='12' cy='12' r='3'/>",
    "code": "<path d='M8 8l-4 4 4 4M16 8l4 4-4 4M13.500 5l-3 14'/>",
}
DOWN = "<svg viewBox='0 0 24 24' fill='none' stroke='currentColor' stroke-width='2.200' stroke-linecap='round' stroke-linejoin='round'><path d='M12 4v11M7 11l5 5 5-5M5 20h14'/></svg>"

NAV = [("index.html#features", "Features", ""), ("guide.html", "Guide", ""), ("help.html", "How do I…?", "keep"), ("privacy.html", "Privacy", ""), ("download.html", "Download", "dl")]

# One page per thing a host searches for:
# (file, title, description, h1, lead, picture, alt, sections, icon, short name, one line for the front page)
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
                        "It is made for your own lives and the ones you work on as an editor or moderator. Respect other creators' rights."])],
     "record", "Automatic recording", "Go live and it records by itself, with the chat, gifts and battle scores saved beside the video."),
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
                        "Chat, gifts and scores are saved even when video recording is off."])],
     "replay", "Replay with chat", "Watch any saved live again with its chat, gifts and battle bar moving in step with the video."),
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
                        "The money figure is an estimate: what TikTok pays varies by region and programme."])],
     "gift", "Top gifters", "Who gives most, who is new, who is fading and who to win back, over any period you pick."),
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
                        "The numbers cover lives the app was connected to. It does not read your TikTok Studio figures."])],
     "chart", "Live analytics", "Best times and length, what battles are worth, follower growth and your pace against the month's goal."),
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
                        "Nothing is posted for you: files are saved to your PC and you post them yourself."])],
     "share", "Share cards and clips", "Thank-you cards with your gifters' pictures, battle results, recaps and highlight reels, sized for TikTok."),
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
                        "The picture above shows the three overlays with made-up names, over a plain colour where your live would be."])],
     "layers", "Overlays for OBS", "A goal bar, a gifter leaderboard and a gift feed as browser sources that follow your live."),
]
EXTRA_IMAGES = ["dark_dashboard.png", "dark_replay_whole.png", "dark_gifter_profile.png", "card_recap_square.png", "card_battle_wide.png", "dark_scorecard.png"]


def svg(name: str) -> str:
    return f"<span class='icon'><svg viewBox='0 0 24 24'>{ICONS[name]}</svg></span>"


def page(file: str, title: str, desc: str, body: str) -> str:
    e = html.escape
    nav = "".join(f'<a href="{e(h)}"' + (f' class="{c}"' if c else "") + f">{e(t)}</a>" for h, t, c in NAV)
    feat = "".join(f'<a href="{e(f[0])}">{e(f[9])}</a>' for f in FEATURES)
    canon = BASE + ("" if file == "index.html" else file)
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta name="theme-color" content="#0c0429">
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
<main>
{body}
</main>
<footer><div class="wrap">
<div class="fcols">
<div><a class="brand" href="index.html" style="margin-bottom:12px"><img src="img/icon.png" alt="" width="34" height="34">{NAME}</a>
<div>The live host's toolkit: record, replay and grow. Free for Windows 10 and 11.</div></div>
<div><h4>What it does</h4>{feat}</div>
<div><h4>Get started</h4><a href="download.html">Download</a><a href="guide.html">User guide</a><a href="help.html">How do I…?</a><a href="settings.html">Every setting</a><a href="privacy.html">Privacy</a></div>
<div><h4>Project</h4><a href="{REPO}">Source code</a><a href="{REPO}/releases/latest">Latest release</a><a href="{REPO}/issues">Report a problem</a><a href="code-signing-policy.html">Code signing policy</a></div>
</div>
<div class="legal">{NAME} is free and open source (MIT), made by KIT (@kit.surii). {NOT_AFFILIATED} TikTok is a trademark of its owner.</div>
</div></footer>
</body>
</html>
"""


def cta(ticks: bool = True) -> str:
    t = ('<ul class="ticks"><li>Free, no account</li><li>Windows 10 and 11</li><li>No TikTok login needed</li><li>Stays on your PC</li></ul>' if ticks else "")
    return (f'<div class="cta"><a class="btn" href="{SETUP}">{DOWN}Download for Windows</a>'
            f'<a class="btn ghost" href="download.html">Other ways to install</a></div>{t}')


def pic(name: str, alt: str, lazy: bool = True) -> str:
    out = name.replace(".png", ".webp")
    w, h = SIZES[out]
    return f'<img src="img/{out}" alt="{html.escape(alt)}" width="{w}" height="{h}"' + (' loading="lazy"' if lazy else "") + ">"


def ul(items: list[str], cls: str = "plain", tag: str = "ul") -> str:
    return f'<{tag} class="{cls}">' + "".join(f"<li>{html.escape(i)}</li>" for i in items) + f"</{tag}>"


def final() -> str:
    return ('<section class="final reveal" style="padding-bottom:0"><div class="box"><h2>Your next live, saved and understood.</h2>'
            '<p class="lead" style="margin:16px auto 0;color:#ffffff">Install it once. It does the rest from the tray.</p>'
            f'<div class="cta" style="justify-content:center"><a class="btn" href="{SETUP}">{DOWN}Download for Windows</a></div>'
            '<div class="small" style="color:#cdcbd8">Free and open source. What it saves stays on your PC.</div></div></section>')


def home() -> str:
    f = {x[8]: x for x in FEATURES}

    def tile(key: str, cls: str, image: str, alt: str, portrait: bool = False) -> str:
        x = f[key]
        return (f'<a class="tile {cls} reveal" href="{x[0]}"><div>{svg(key)}<h3>{html.escape(x[9])}</h3><p>{html.escape(x[10])}</p>'
                f'<div class="go">See how →</div></div><div class="pic{" portrait" if portrait else ""}" style="margin-top:22px">{pic(image, alt)}</div></a>')

    def row(key: str, image: str, alt: str, points: list[str], flip: bool, glow: str, narrow: bool = False) -> str:
        x = f[key]
        return (f'<div class="row{" flip" if flip else ""} reveal"><div class="txt"><span class="eyebrow">{html.escape(x[9])}</span>'
                f'<h2 style="margin-top:10px">{html.escape(x[3])}</h2><p>{html.escape(x[4])}</p>' + "<ul>" + "".join(f"<li>{html.escape(p)}</li>" for p in points) + "</ul>"
                f'<p><a href="{x[0]}" style="font-weight:650">More about this →</a></p></div>'
                f'<div class="frame {glow}{" narrow" if narrow else ""}">{pic(image, alt)}</div></div>')

    hero = ('<section class="hero"><div class="aurora"><i></i><i></i><i></i></div><div class="wrap center">'
            '<div class="pill"><b>FREE</b> For TikTok live hosts and editors, on Windows</div>'
            '<h1>The live host\'s toolkit.<br><span class="grad">Record, replay and grow.</span></h1>'
            f'<p class="lead">{NAME} saves every live with its chat, gifts and battle scores, plays it back, and shows who gives, when to go live and what to repeat.</p>'
            + cta()
            + '<div class="stage"><div class="window"><div class="bar"><i></i><i></i><i></i><span>TT HostKit</span></div>'
            + pic("dark_dashboard.png", f"The {NAME} dashboard: who is live, follower growth and recent activity", lazy=False)
            + '</div><div class="float b">' + pic("card_battle_wide.png", "A battle result share card", lazy=False) + '</div>'
              '<div class="float a">' + pic("card_gifters.png", "A top gifters share card", lazy=False) + '</div><div class="fade"></div></div></div></section>')
    strip = ('<div class="strip"><div class="wrap nums"><div><b>Every live</b><span>recorded by itself</span></div><div><b>Every gift</b><span>counted and credited</span></div>'
             '<div><b>No account</b><span>nothing to sign up for</span></div><div><b>All yours</b><span>saved on your own PC</span></div></div></div>')
    bento = ('<section id="features"><div class="wrap"><div class="center reveal"><span class="eyebrow">Everything in one app</span>'
             '<h2 style="margin-top:12px">Built for the way hosts <span class="grad">actually work</span></h2>'
             '<p class="lead">From the moment you go live to the clip you post the next morning.</p></div><div class="bento">'
             + tile("record", "w4 tall", "dark_live.png", "A live playing with its chat beside it")
             + tile("share", "", "card_gifters.png", "A top gifters card", portrait=True)
             + tile("replay", "w3", "dark_replay.png", "Replay with chat")
             + tile("gift", "w3", "dark_analytics_giving.png", "Gifting over time")
             + tile("chart", "w3", "dark_analytics_overview.png", "Analytics overview")
             + tile("layers", "w3", "overlays.png", "OBS overlays")
             + "</div></div></section>")
    rows = ('<section style="padding-top:0"><div class="wrap">'
            + row("replay", "dark_replay_whole.png", "The whole-live summary in Replay", ["Click a comment, a gift or a peak to jump there.",
                                                                                         "Who gave most across the whole live.", "Search every saved chat for a name or a word."], False, "")
            + row("gift", "dark_gifter_profile.png", "A gifter's profile", ["A profile for every gifter, with their usual hours.",
                                                                           "A win-back list of regulars gone quiet.", "Diamonds as money, at your own rate."], True, "glow2")
            + row("chart", "dark_scorecard.png", "The host scorecard", ["One sentence first, numbers behind it.", "Compare any period with the one before.",
                                                                       "Monthly diamond and follower goals with your pace."], False, "glow3")
            + row("share", "card_recap_square.png", "A live recap card", ["9:16, square or wide, clear of TikTok's buttons.", "Your colours, your name, a drafted caption.",
                                                                         "Highlights cut into clips or one reel."], True, "", narrow=True)
            + "</div></section>")
    how = ('<section class="band"><div class="wrap"><div class="center reveal"><span class="eyebrow">Three steps</span><h2 style="margin-top:12px">Set it up once</h2></div>'
           '<div class="grid3">'
           '<div class="card step reveal"><b>1</b><h3>Install</h3><p>Download the installer and press Install. No administrator rights, no account.</p></div>'
           '<div class="card step reveal"><b>2</b><h3>Add your @username</h3><p>No TikTok login is needed. Add the accounts you host, edit or moderate.</p></div>'
           '<div class="card step reveal"><b>3</b><h3>Go live</h3><p>It tells you, records, and saves the chat, gifts and battles. Open it afterwards to see it all.</p></div>'
           '</div></div></section>')
    who = ('<section><div class="wrap"><div class="center reveal"><span class="eyebrow">Who it is for</span><h2 style="margin-top:12px">One app for the whole team</h2></div><div class="grid3">'
           f'<div class="card reveal">{svg("user")}<h3>Hosts</h3><p>Never lose a live. Know your top gifters, your best times and whether you are on pace for the month.</p></div>'
           f'<div class="card reveal">{svg("share")}<h3>Editors</h3><p>Get the recording, the moments worth clipping and ready-made share cards without asking the host for anything.</p></div>'
           f'<div class="card reveal">{svg("eye")}<h3>Moderators and managers</h3><p>Follow several accounts from one place, with a view that leaves the money out.</p></div>'
           '</div></div></section>')
    priv = ('<section class="band"><div class="wrap"><div class="center reveal"><span class="eyebrow">Yours, on your PC</span>'
            '<h2 style="margin-top:12px">Private by design</h2><p class="lead">There is no TT HostKit account and no server of ours. What the app saves stays with you.</p></div>'
            '<div class="shield">'
            f'<div class="card reveal">{svg("lock")}<h3>Stays on your PC</h3><p>Recordings, chats and numbers are not uploaded anywhere by the app.</p></div>'
            f'<div class="card reveal">{svg("user")}<h3>No account</h3><p>Nothing to sign up for, and no TikTok login needed.</p></div>'
            f'<div class="card reveal">{svg("eye")}<h3>No tracking</h3><p>No adverts, no telemetry, no crash reports sent to anyone.</p></div>'
            f'<div class="card reveal">{svg("code")}<h3>Open source</h3><p>Free under the MIT licence, with the code open for anyone to read.</p></div>'
            '</div><p class="center" style="margin-top:26px"><a href="privacy.html" style="font-weight:650">Read exactly what the app connects to →</a></p></div></section>')
    note = (f'<div class="wrap"><div class="note" style="margin-top:44px">{NAME} was called TikTok Watch before version 2.0. If you have the old one, install {NAME}: '
            'the installer removes the old program, and your recordings and data stay where they are.</div></div>')
    return hero + strip + bento + rows + how + who + priv + note + final()


def feature(f: tuple) -> str:
    _file, _t, _d, h1, lead, image, alt, sections, icon, short, _one = f
    width = "380px" if image.startswith("card_") else "1080px"
    body = ('<section class="page" style="padding-bottom:0;overflow:hidden"><div class="aurora" style="opacity:.4"><i></i><i></i><i></i></div>'
            '<div class="wrap center" style="position:relative;z-index:1">'
            f'<span class="eyebrow">{html.escape(short)}</span><h1 style="margin-top:14px">{html.escape(h1)}</h1><p class="lead">{html.escape(lead)}</p>' + cta()
            + f'<div class="frame" style="margin:44px auto 0;max-width:{width}">{pic(image, alt, lazy=False)}</div></div></section>')
    cards = "".join(f'<div class="card reveal">{svg(icon if i == 0 else "eye")}<h3>{html.escape(head)}</h3>'
                    + ul(items, "steps" if head.startswith("How") else "plain", "ol" if head.startswith("How") else "ul") + "</div>" for i, (head, items) in enumerate(sections))
    others = "".join(f'<a class="card reveal" href="{o[0]}" style="color:var(--text)">{svg(o[8])}<h3>{html.escape(o[9])}</h3><p>{html.escape(o[10])}</p></a>'
                     for o in FEATURES if o[0] != f[0])
    return (body + f'<section style="padding-bottom:0"><div class="wrap"><div class="cols">{cards}</div></div></section>'
            + f'<section><div class="wrap"><div class="center reveal"><h2>More in {NAME}</h2></div><div class="grid3">{others}</div></div></section>' + final())


def inner(eyebrow: str, h1: str, lead: str, body: str) -> str:
    return (f'<section class="page"><div class="wrap"><span class="eyebrow">{html.escape(eyebrow)}</span><h1 style="margin-top:14px">{h1}</h1>'
            f'<p class="lead">{lead}</p>{body}</div></section>')


def download() -> str:
    body = ('<div class="cols"><div class="card">' + svg("record") + '<h3>1. The installer (easiest)</h3>'
            f'<div class="cta" style="margin:18px 0 12px"><a class="btn" href="{SETUP}">{DOWN}Download TTHostKit-Setup.exe</a></div>'
            + ul(["Open the file you downloaded and press Install.",
                  "It installs for you only, with no administrator rights, and adds Start menu and Desktop shortcuts.",
                  "The first install needs the internet and a few minutes: it fetches the parts the app runs on (Python packages, plus Python and ffmpeg if your PC has none).",
                  "To update later, run the newest installer again or use the update button inside the app. Your settings and data are kept.",
                  "To remove it, use Windows Settings, Apps, TT HostKit, Uninstall. Your recordings, data and settings are kept."], "steps", "ol")
            + '</div><div class="card">' + svg("code") + '<h3>2. One line in PowerShell</h3>'
              "<p>Open PowerShell (press the Windows key, type PowerShell, press Enter), paste this line and press Enter:</p>"
              "<pre>irm https://raw.githubusercontent.com/tthostkit/tthostkit/main/get.ps1 | iex</pre>"
              "<p>It downloads the newest release and sets it up the same way as the installer. Run the same line again to update.</p>"
              "<h3 style='margin-top:26px'>What you need</h3>"
            + ul(["Windows 10 or 11.", "An internet connection that can reach TikTok.", "About 1.5 GB of disk space for the app, plus room for your recordings."])
            + "</div></div>"
            '<h2 style="margin-top:64px;font-size:clamp(24px,3vw,34px)">Windows will warn you. Here is why, and the two clicks</h2>'
            '<p class="lead">The installer is not signed with a paid certificate, so Windows shows a blue “Windows protected your PC” box the first time. '
            "That box appears for any new program from a small developer.</p>"
            '<div class="warn"><div class="dialog"><b>Windows protected your PC</b><span>Microsoft Defender SmartScreen prevented an unrecognised app from starting.</span>'
            '<u>More info</u><div class="r"><span class="k">Don\'t run</span></div></div>'
            '<div class="dialog"><b>Windows protected your PC</b><span>App: TTHostKit-Setup.exe<br>Publisher: Unknown publisher</span>'
            '<div class="r"><span class="k hit">Run anyway</span><span class="k">Don\'t run</span></div></div></div>'
            '<p class="small">A drawing of the two steps, not a screenshot: click <b>More info</b>, then <b>Run anyway</b>.</p>'
            '<div class="cols"><div class="card">' + svg("lock") + "<h3>Check your download</h3>"
            f'<p>Every release lists a SHA-256 checksum for each file in <code>SHA256SUMS.txt</code> on the <a href="{REPO}/releases/latest">release page</a>. '
            "Run this in PowerShell in the folder you saved the installer to, and compare the result with that file:</p>"
            "<pre>Get-FileHash .\\TTHostKit-Setup.exe -Algorithm SHA256</pre>"
            '<p>How releases are built, and the plan to sign them, is in the <a href="code-signing-policy.html">code signing policy</a>.</p></div>'
            '<div class="card">' + svg("replay") + "<h3>Coming from TikTok Watch?</h3>"
            f"<p>{NAME} is the new name of TikTok Watch, and the old versions have been withdrawn. Install {NAME}; the installer offers to remove the old program for you. "
            "Your recordings and data stay where they are, and your settings are carried over the first time the new app starts.</p></div></div>")
    return inner("Free for Windows 10 and 11", f"Download {NAME}", "Two ways to install. Both end with the same app; pick the one you are comfortable with.", body) + final()


def privacy() -> str:
    body = ('<div class="cols"><div class="card">' + svg("lock") + "<h3>What stays on your PC</h3>"
            + ul(["Recordings, saved chats, gifts, follower history and every number in Analytics.", "Your settings and notes.",
                  "If you choose to sign in to TikTok inside the app's browser, that sign-in is kept on your PC like in any browser. The app never sees or stores your password. Signing in is optional."])
            + '</div><div class="card">' + svg("eye") + "<h3>What it does not do</h3>"
            + ul(["No telemetry, analytics or crash reports are sent to anyone.", "No adverts.", "Nothing is posted to TikTok on your behalf.",
                  "This website has no trackers, cookies or scripts."]) + "</div></div>"
            '<div class="card" style="margin-top:16px">' + svg("layers") + "<h3>What the app connects to</h3>"
            + ul(["TikTok, to check the accounts you added, play and record lives, and read live chat. This is the same public information a viewer sees.",
                  "A signing service (Euler Stream) used by the open-source TikTokLive library to open the live chat connection. It receives the username of the live being connected to.",
                  "GitHub, to see whether a newer version exists and to download it, and the Python package index when you update the download tools.",
                  "ntfy.sh, only if you switch on phone notifications. Alerts then pass through that free service to your phone. It is off unless you turn it on.",
                  "Your own PC only, for the OBS overlays, if you switch them on."])
            + f'<p>The app is open source, so every claim here can be checked in <a href="{REPO}">the code</a>.</p></div>'
            f'<div class="note"><b>Use it fairly.</b> {NAME} is meant for your own lives and for people who work on them with you. Recordings of other people belong to them: '
            "respect creators' rights and privacy, and your local law.</div>")
    return inner("Privacy", "Yours, on your PC", f"{NAME} runs on your PC and keeps what it saves there. There is no {NAME} account, no server of ours, and nothing that reports back to us.", body) + final()


# -- the help page, from docs/faq.md ----------------------------------------------------------
# Where the help's links to other documents go on the site (the documents themselves live in the repo).
DOC_LINKS = {"getting-started.md": "download.html", "troubleshooting.md": "help.html#16-when-something-is-wrong", "updating.md": "help.html#15-updates",
             "user-guide.md": "guide.html", "settings.md": "settings.html", "../CHANGELOG.md": REPO + "/blob/main/CHANGELOG.md",
             "README.md": "help.html", "faq.md": "help.html", "code-signing-policy.md": "code-signing-policy.html"}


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
        elif ln.startswith("|"):                       # a table: a heading row, a ruler, then the rows
            flush()
            j = i
            while j < len(lines) and lines[j].startswith("|"):
                j += 1
            rows = [[c.strip() for c in r.strip().strip("|").split("|")] for r in lines[i:j]]
            body = rows[2:] if len(rows) > 1 and set("".join(rows[1])) <= set("-: ") else rows[1:]
            out.append('<div class="tablewrap"><table><thead><tr>' + "".join(f"<th>{inline(c)}</th>" for c in rows[0]) + "</tr></thead><tbody>"
                       + "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in body) + "</tbody></table></div>")
            i = j
            continue
        elif ln.startswith("!["):                      # a picture on its own line
            flush()
            m2 = re.match(r"!\[([^\]]*)\]\(images/([^)]+)\)", ln)
            if m2:
                out.append(f'<figure class="frame">{pic(m2.group(2), m2.group(1))}</figure>')
        elif ln.startswith("<table"):                  # a block of pictures side by side
            flush()
            j = i
            while j < len(lines) and "</table>" not in lines[j]:
                j += 1
            found = re.findall(r'<img src="images/([^"]+)" alt="([^"]*)"', " ".join(lines[i:j + 1]))
            out.append('<div class="gallery">' + "".join(f'<figure class="frame">{pic(n, a)}</figure>' for n, a in found) + "</div>")
            i = j + 1
            continue
        elif ln.startswith("<"):
            flush()
        else:
            if kind:
                flush()
            para.append(ln.strip())
        i += 1
    flush()
    return chr(10).join(out)


def doc_page(name: str, eyebrow: str, heading: str, wide: bool = False) -> str:
    """One of the documents in docs/, as a page of the site."""
    body = markdown((ROOT / "docs" / name).read_text(encoding="utf-8"))
    body = re.sub(r"<h1>.*?</h1>", f'<span class="eyebrow">{html.escape(eyebrow)}</span><h1 style="margin-top:14px">{html.escape(heading)}</h1>', body, count=1)
    body = body.replace("This page is generated from <code>tthostkit/settings_schema.py</code>.", "")
    return f'<section class="page"><div class="wrap"><div class="doc{" wide" if wide else ""}">{body}</div></div></section>' + final()


def help_page() -> str:
    return doc_page("faq.md", "Help", "How do I…?")


DOCS = ["faq.md", "user-guide.md", "settings.md", "code-signing-policy.md"]
SIZES: dict[str, tuple[int, int]] = {}


def images() -> None:
    (OUT / "img").mkdir(parents=True, exist_ok=True)
    need = set(EXTRA_IMAGES) | {f[5] for f in FEATURES}
    for doc in DOCS:                                 # every picture the documents show
        need |= set(re.findall(r"images/([a-z0-9_]+\.png)", (ROOT / "docs" / doc).read_text(encoding="utf-8")))
    for n in sorted(need):
        im = Image.open(IMG / n).convert("RGB")
        if im.width > 1500:
            im = im.resize((1500, round(im.height * 1500 / im.width)), Image.LANCZOS)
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
             ("guide.html", f"{NAME} user guide: every page of the app", f"A tour of {NAME}: dashboard, live viewer, replay, accounts, analytics, search, capture and share, settings and clean-up.",
              doc_page("user-guide.md", "User guide", "Every page of the app", wide=True)),
             ("settings.html", f"Every {NAME} setting, explained", f"The full list of {NAME} settings with their defaults and what each one does.",
              doc_page("settings.md", "Reference", "Every setting, explained", wide=True)),
             ("code-signing-policy.html", f"Code signing policy | {NAME}", f"How {NAME} releases are built and signed, who approves them, and the privacy policy.",
              doc_page("code-signing-policy.md", "Trust", "Code signing policy")),
             ("privacy.html", f"Privacy: what {NAME} keeps and what it connects to", f"{NAME} keeps your recordings and data on your own PC. No account, no telemetry. Exactly what it connects to.", privacy())]
    pages += [(f[0], f"{f[1]} | {NAME}", f[2], feature(f)) for f in FEATURES]
    for file, title, desc, body in pages:
        (OUT / file).write_text(page(file, title, desc, body), encoding="utf-8")
    day = time.strftime("%Y-%m-%d")
    urls = "".join(f"<url><loc>{BASE}{'' if f == 'index.html' else f}</loc><lastmod>{day}</lastmod></url>\n" for f, *_ in pages)
    (OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + urls + "</urlset>\n", encoding="utf-8")
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {BASE}sitemap.xml\n", encoding="utf-8")
    (OUT / ".nojekyll").write_text("", encoding="utf-8")
    # Google Search Console checks this file to confirm who owns the site; it must stay at the top level
    (OUT / GOOGLE_VERIFY).write_text(f"google-site-verification: {GOOGLE_VERIFY}", encoding="utf-8")
    total =sum(p.stat().st_size for p in OUT.rglob("*") if p.is_file())
    print(f"site/: {len(pages)} pages, {total / 1024:,.0f} KB in all")


if __name__ == "__main__":
    main()
