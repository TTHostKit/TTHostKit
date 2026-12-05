"""Build the website into site/ (published at tthostkit.github.io by the workflow in the
tthostkit/tthostkit.github.io repository, which copies this folder).

Plain pages: no trackers, no cookies, no fonts or files from other sites. The only script is the search box
on the help pages (scripts/site_search.js), which runs in the browser and sends nothing. Every effect is CSS, and
it is switched off for people who ask their device for less motion. Every link inside the site is
relative, so it keeps working if a domain is added later; only the sitemap, the canonical address
and the link-preview image need the full address (BASE below). Pictures come from docs/images,
which are made from demo data (scripts/demo_seed.py).

    python scripts/build_site.py
"""
from __future__ import annotations

import html
import json
import posixpath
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
# The Microsoft Store listing, and Microsoft's own "Get it from Microsoft" badge (assets/ms-store-badge.svg, the
# unaltered file from get.microsoft.com, served from this site because the site loads no third-party files)
STORE = "https://apps.microsoft.com/detail/9NXSNT6DMB8S"
def store_badge() -> str:   # the badge's picture is a file at the top of the site, so its path depends on the page
    return (f'<a class="store-badge" href="{STORE}" rel="noopener">'
            f'<img src="{from_here("img/ms-store-badge.svg")}" alt="Get it from Microsoft" width="161" height="44"></a>')
NOT_AFFILIATED = "Not affiliated with, endorsed by or sponsored by TikTok."

# The languages of the site. English is the source: a text a language lacks is shown in English. Each other
# language has a folder (site/<code>/) holding only the pages translated so far (TRANSLATED below); every other
# link in it goes to the English page. The texts are scripts/site_i18n/<code>.json, see docs/translating.md.
LANGS = ["en", "ar", "bn", "de", "es", "fil", "fr", "gu", "hi", "id", "it", "ja", "ko", "ms", "ne", "nl", "pl", "pt",
         "ru", "th", "tr", "uk", "ur", "vi", "zh-hans", "zh-hant"]
RTL = {"ar", "ur"}                                    # written right to left
HREF = {"zh-hans": "zh-Hans", "zh-hant": "zh-Hant"}   # the language tags search engines and screen readers expect
I18N = ROOT / "scripts" / "site_i18n"
STR = {c: json.loads((I18N / f"{c}.json").read_text(encoding="utf-8")) for c in LANGS}
for c in LANGS:                                       # the front page texts: <code>.home.json (English: home-en.json)
    part = I18N / ("home-en.json" if c == "en" else f"{c}.home.json")
    if part.is_file():
        STR[c].update(json.loads(part.read_text(encoding="utf-8")))
KEY_ACCENT = ' style="color:#a35200"'                 # the accent of the recording section, darker on the cream
TRANSLATED = {c: {"index.html"} for c in LANGS if c != "en"}   # the pages each language has so far: the front page
HOME_PICS = ["dark_dashboard.png", "dark_live.png", "dark_replay.png", "dark_analytics_giving.png",
             "dark_analytics_overview.png"]  # the app screenshots a language is given (scripts/make_screenshots_i18n.py); the share card stays English
CUR = "en"                                            # the language of the page being built

# -- translated pages: the texts of the feature, privacy and download pages are a dictionary, English text -> translation,
# in scripts/site_i18n/pages/<code>.json (the English list is scripts/site_i18n/page-segments-en.json, written by every
# build). The documents are translated as whole files, scripts/site_docs/<code>/<name>.md, line for line like the English.
SEG: dict[str, dict[str, str]] = {}
for _c in LANGS[1:]:
    _p = I18N / "pages" / f"{_c}.json"
    if _p.is_file():
        SEG[_c] = json.loads(_p.read_text(encoding="utf-8"))
DOCS_DIR = ROOT / "scripts" / "site_docs"
DOC_OF = {"guide.html": "user-guide.md", "help.html": "faq.md", "phone.html": "phone.md", "troubleshooting.html": "troubleshooting.md",
          "settings.html": "settings.md", "code-signing-policy.html": "code-signing-policy.md"}   # the page -> the document it shows
SEG_FILE: dict[str, set[str]] = {}    # per page: the English texts it shows that a translation must supply (filled by main)
DOC_MD: dict[str, str] = {}           # per document page: the English Markdown it is made from
_DOC_OK: dict[tuple[str, str], bool] = {}

CSS = """
/* The look of leasha.co.uk: a dark indigo opening with an orange rule and accent line, then calm
   light and cream sections with flat white cards, an indigo band to close, and a dark footer.
   Blue is a fill (buttons, marks); words in blue use the darker text-safe blue. */
:root{--dark:#0c0429;--ink:#15084b;--blue:#0866bd;--bluefill:#0a79db;--bluelight:#3d93e6;--orange:#ff9933;--lime:#a1b002;
--chrome:#cdcbd8;--grey:#6c6685;--cream:#f2f5f7;--line:#dcdbe6;--text:#333333;--r:8px}
*{box-sizing:border-box}html{-webkit-text-size-adjust:100%;scroll-behavior:smooth;scroll-padding-top:84px}
body{margin:0;background:#fff;color:var(--text);font:17px/1.6 Aptos,"Segoe UI Variable Text","Segoe UI",system-ui,-apple-system,Roboto,"Helvetica Neue",Arial,"Nirmala UI","Leelawadee UI","Microsoft YaHei UI","Microsoft JhengHei UI","Yu Gothic UI","Malgun Gothic",sans-serif;
-webkit-font-smoothing:antialiased;overflow-x:hidden}
a{color:var(--blue);text-decoration:none}a:hover{text-decoration:underline}img{max-width:100%;height:auto;display:block}
.wrap{max-width:1200px;margin:0 auto;padding:0 24px}
h1,h2,h3{font-family:"Aptos Display",Aptos,"Segoe UI Variable Display","Segoe UI",system-ui,-apple-system,Roboto,Arial,"Nirmala UI","Leelawadee UI","Microsoft YaHei UI","Microsoft JhengHei UI","Yu Gothic UI","Malgun Gothic",sans-serif;font-weight:600;margin:0;color:var(--ink)}
h1{font-size:clamp(36px,5vw,57.6px);line-height:1.15;letter-spacing:-.01em}
h2{font-size:clamp(28px,3.4vw,40px);line-height:1.15}
h3{font-size:20px;line-height:1.2}
.grad{color:var(--orange)}
.lead{font-size:clamp(17px,1.6vw,18.9px);font-weight:300;line-height:1.6;color:#4a4660;max-width:700px;margin:18px 0 0}
.eyebrow{display:block;font-size:12.8px;font-weight:600;letter-spacing:.2em;text-transform:uppercase;color:var(--grey)}
.eyebrow::before{content:"";display:block;width:40px;height:4px;background:var(--orange);margin-bottom:16px}
.center{text-align:left}
section{padding:clamp(60px,8vw,96px) 0;position:relative}
section.cream,section.band.cream{background:var(--cream)}

/* dark parts: the opening, the method band, the closing band, the footer */
.hero,.page,section.dark,.final,footer,header.top{color:#fff}
.hero h1,.page h1,section.dark h2,section.dark h3,.final h2{color:#fff}
.hero .lead,.page .lead,section.dark .lead,.final .lead{color:var(--chrome)}
.hero .eyebrow,.page .eyebrow,section.dark .eyebrow{color:var(--chrome)}
section.dark{background:var(--dark)}

header.top{position:sticky;top:0;z-index:50;background:var(--dark);border-bottom:1px solid rgba(255,255,255,.08)}
header.top .wrap{display:flex;align-items:center;gap:18px;height:64px}
.brand{display:flex;align-items:center;gap:11px;font-weight:600;font-size:19px;color:#fff;white-space:nowrap}.brand:hover{text-decoration:none}
.brand img{width:34px;height:34px;border-radius:8px;flex:none}
nav{display:flex;gap:6px;margin-left:auto;align-items:center}
nav a{color:var(--chrome);font-size:15.5px;padding:8px 10px;white-space:nowrap}nav a:hover{color:#fff;text-decoration:none}
nav a.dl{color:#fff;background:var(--blue);font-weight:600;margin-left:10px;border-radius:100px;padding:8px 20px}nav a.dl:hover{background:#07589f}
nav a[aria-current="page"]:not(.dl){color:#fff;box-shadow:inset 0 -2px 0 var(--bluelight)}

.btn{display:inline-flex;align-items:center;gap:10px;background:var(--blue);color:#fff;font-weight:600;padding:14px 26px;border-radius:6px;font-size:16px;
border:1.6px solid transparent;transition:background .15s,border-color .15s,color .15s}
.btn:hover{background:#07589f;color:#fff;text-decoration:none}.btn svg{width:19px;height:19px;flex:none}
.btn.ghost{background:transparent;border-color:rgba(255,255,255,.75);color:#fff}.btn.ghost:hover{background:rgba(255,255,255,.1)}
section:not(.dark):not(.hero):not(.page):not(.final) .btn.ghost{border-color:var(--ink);color:var(--ink)}
section:not(.dark):not(.hero):not(.page):not(.final) .btn.ghost:hover{background:var(--ink);color:#fff}
.cta{display:flex;gap:12px;flex-wrap:wrap;align-items:center;margin:30px 0 16px}
.store-badge{display:inline-flex;line-height:0}.store-badge img{display:block;height:44px;width:auto}
.small{font-size:14px;color:var(--grey)}
.ticks{display:flex;gap:6px 22px;flex-wrap:wrap;font-size:14.5px;padding:0;margin:0;list-style:none;color:var(--grey)}
.hero .ticks,.page .ticks{color:var(--chrome)}
.ticks li{display:flex;align-items:center;gap:8px}.ticks li::before{content:"";width:9px;height:9px;background:var(--orange);flex:none}

/* the opening */
.hero,.page{background-color:var(--dark);
background-image:radial-gradient(rgba(61,147,230,.35) 1.2px,transparent 1.6px),linear-gradient(rgba(255,255,255,.035) 1px,transparent 1px),linear-gradient(90deg,rgba(255,255,255,.035) 1px,transparent 1px);
background-size:124px 124px,62px 62px,62px 62px;background-position:-1px -1px,0 0,0 0}
.hero{padding:clamp(64px,8vw,112px) 0 clamp(56px,7vw,96px);overflow:hidden}
.hero .grid{display:grid;grid-template-columns:1.02fr 1fr;gap:clamp(28px,4vw,64px);align-items:center}
.hero h1{margin-top:18px}
.window{border-radius:10px;border:1px solid rgba(255,255,255,.16);background:#0a0322;overflow:hidden;box-shadow:0 40px 80px -30px rgba(0,0,0,.8)}
.window .bar{height:30px;display:flex;align-items:center;gap:7px;padding:0 12px;background:#15084b;border-bottom:1px solid rgba(255,255,255,.1)}
.window .bar i{width:10px;height:10px;border-radius:50%;background:#3a2e78}.window .bar span{margin-left:8px;font-size:12px;color:var(--chrome)}
.page{padding:clamp(56px,7vw,96px) 0 clamp(48px,6vw,80px)}.page h1{margin-top:18px;max-width:900px}
.page .frame{margin-top:44px}

/* the numbers band */
.strip{background:var(--ink);color:#fff;padding:44px 0}
.nums{display:grid;grid-template-columns:repeat(4,1fr);gap:28px}
.nums b{display:block;font-family:"Aptos Display",Aptos,"Segoe UI",sans-serif;font-size:clamp(26px,3vw,38px);font-weight:600;color:var(--orange);line-height:1.1}
.nums b::after{content:"";display:block;width:34px;height:3px;background:var(--bluefill);margin:12px 0 12px}
.nums span{color:#fff;font-size:15.5px}

/* cards */
.bento{display:grid;grid-template-columns:repeat(3,1fr);gap:20px;margin-top:44px}
.tile,.card{background:#fff;border:1px solid var(--line);border-radius:var(--r);padding:30px;color:var(--text);display:block;min-width:0}
.tile{display:flex;flex-direction:column;justify-content:space-between;padding-bottom:0;overflow:hidden;transition:border-color .15s,box-shadow .15s,transform .15s}
.tile:hover,a.card:hover{border-color:var(--blue);box-shadow:0 18px 40px -26px rgba(21,8,75,.55);transform:translateY(-2px);text-decoration:none}
a.card{transition:border-color .15s,box-shadow .15s,transform .15s}
.tile p,.card p{color:#5a5670;margin:10px 0 0;font-size:16px}
.tile .go{margin-top:14px;font-size:15.5px;font-weight:600;color:var(--blue)}
.tile .pic{margin-top:24px;border:1px solid var(--line);border-bottom:0;border-radius:6px 6px 0 0;overflow:hidden}
.tile .pic img{width:100%;height:190px;object-fit:cover;object-position:0 0}
.tile .pic.portrait{max-width:210px;margin-left:auto;margin-right:auto}.tile .pic.portrait img{height:190px;object-position:50% 0}
.icon{display:block;margin-bottom:16px}.icon svg{width:30px;height:30px;stroke:var(--blue);fill:none;stroke-width:1.6;stroke-linecap:round;stroke-linejoin:round}

.row{display:grid;grid-template-columns:1fr 1.15fr;gap:clamp(28px,5vw,72px);align-items:center;margin-top:clamp(44px,6vw,80px)}
.row:first-child{margin-top:0}.row.flip .txt{order:2}
.row .txt p{color:#4a4660;margin:14px 0 0}
.row ul{padding:0;margin:18px 0 0;list-style:none}.row li{position:relative;padding-left:24px;margin:10px 0}
.row li::before{content:"";position:absolute;left:0;top:9px;width:9px;height:9px;background:var(--bluefill)}
.row a{font-weight:600}
.frame{border-radius:10px;border:1px solid var(--line);overflow:hidden;background:#0a0322;box-shadow:0 30px 60px -36px rgba(21,8,75,.6);margin:0}
.frame.narrow{max-width:340px;margin:0 auto}

.vids{display:grid;grid-template-columns:minmax(0,640px) minmax(0,300px);gap:28px;margin-top:36px;align-items:center}
.vids video{display:block;width:100%;height:auto;border-radius:10px;border:1px solid rgba(255,255,255,.18);background:#0c0429}
.vids figure{margin:0;min-width:0}
.vids .get{display:grid;grid-template-columns:104px 1fr;gap:18px;align-items:center}
.vids .get img{display:block;width:104px;height:auto;border-radius:8px;border:1px solid rgba(255,255,255,.18)}
.vids .get h3{margin:0 0 6px;font-size:18px}.vids .get p{margin:0 0 12px;font-size:15px;color:#cdcbd8}
.vids .get a{display:block;color:#fff;font-weight:650;font-size:15px;margin-top:8px}
@media (max-width:860px){.vids{grid-template-columns:1fr}}
.phones{display:grid;grid-template-columns:1fr 1fr;gap:18px;max-width:440px;margin:0 auto;width:100%}
.phones .frame{border-radius:22px}
.gallery img[src*="phone_"]{max-height:560px;width:auto;margin:0 auto}
@media (max-width:640px){table.fix,table.fix tbody,table.fix tr,table.fix td{display:block;width:auto}table.fix thead{display:none}
 table.fix tr{padding:14px 14px;border-bottom:1px solid var(--line)}table.fix td{border:0;padding:3px 0}
 table.fix td:nth-child(1){font-weight:700;font-size:16px}table.fix td:nth-child(2){color:var(--muted,#5b647b);font-size:14.5px}
 table.fix td:nth-child(2)::before{content:"Why: ";font-weight:650}table.fix td:nth-child(3)::before{content:"What to do: ";font-weight:700}}
.grid3{display:grid;grid-template-columns:repeat(3,1fr);gap:20px;margin-top:40px}
.shield{display:grid;grid-template-columns:repeat(4,1fr);gap:20px;margin-top:40px}
.cols{display:grid;grid-template-columns:repeat(2,1fr);gap:20px;margin-top:0}
.cols>*,.grid3>*,.shield>*,.bento>*,.row>*{min-width:0}
.step b{display:grid;place-items:center;width:44px;height:44px;border-radius:6px;background:var(--ink);color:#fff;font-weight:600;font-size:18px;margin-bottom:18px}
section.dark .card{background:rgba(255,255,255,.04);border-color:rgba(255,255,255,.14);color:#fff}
section.dark .card p{color:var(--chrome)}section.dark .step b{background:var(--blue)}
.final{background:var(--ink);padding:80px 0}.final .box{max-width:1200px;margin:0 auto;padding:0 24px}
.final .btn{background:#fff;color:var(--ink)}.final .btn:hover{background:var(--cream);color:var(--ink)}
.final .small{color:var(--chrome)}
.dl-line{margin-top:6px}
.final .btn.ghost{background:transparent;color:#fff;border-color:rgba(255,255,255,.75)}.final .btn.ghost:hover{background:rgba(255,255,255,.1);color:#fff}
.note{background:var(--cream);border-left:4px solid var(--orange);border-radius:0 6px 6px 0;padding:16px 20px;margin:24px 0;color:var(--text)}

ul.plain,ol.steps{padding-left:22px;color:var(--text)}ul.plain li,ol.steps li{margin:8px 0}
code,pre{font-family:"Cascadia Mono",Consolas,monospace;font-size:14px}
pre{background:var(--dark);border-radius:6px;padding:14px 16px;overflow-x:auto;color:#e8e6f2;max-width:100%}
.warn{display:grid;grid-template-columns:repeat(2,1fr);gap:14px;margin:18px 0}
.dialog{background:#1f6fd0;color:#fff;border-radius:6px;padding:18px 20px;font-size:14px;min-height:160px;display:flex;flex-direction:column}
.dialog b{font-size:18px;font-weight:600}.dialog u{margin-top:8px}.dialog .r{margin-top:auto;display:flex;gap:8px;justify-content:flex-end}
.dialog .k{border:2px solid #fff;padding:4px 14px}.dialog .hit{background:#fff;color:#1f6fd0;font-weight:700}

/* documents: help, guide, settings, policy */
.docsearch{position:sticky;top:8px;z-index:5;background:#fff;border:1px solid var(--line);border-radius:12px;padding:14px 16px;margin:0 0 22px;box-shadow:0 6px 22px rgba(21,8,75,.08)}
.docsearch[hidden]{display:none}
.docsearch label{display:block;font-size:12.8px;font-weight:600;letter-spacing:.12em;text-transform:uppercase;color:var(--grey);margin-bottom:8px}
.docsearch input{width:100%;font:inherit;font-size:17px;padding:11px 14px;border:1.5px solid var(--line);border-radius:8px;background:var(--cream);color:var(--text)}
.docsearch input:focus{outline:3px solid rgba(10,121,219,.25);border-color:var(--bluefill);background:#fff}
.docsearch .status{font-size:14.5px;color:var(--grey);margin-top:8px}.docsearch .status:empty{display:none}
.docsearch .others{display:grid;gap:2px;margin-top:8px;max-height:38vh;overflow:auto}.docsearch .others:empty{display:none}
.docsearch .oh{font-size:12.8px;font-weight:600;letter-spacing:.12em;text-transform:uppercase;color:var(--grey);margin:6px 0 2px}
.docsearch .others a{display:flex;justify-content:space-between;gap:14px;padding:7px 10px;border-radius:6px;text-decoration:none;color:var(--blue);font-weight:600}
.docsearch .others a:hover{background:var(--cream)}.docsearch .others a span{color:var(--grey);font-weight:400;white-space:nowrap}
.toc h2{border:0;padding:0;margin:0 0 14px;font-size:22px}
.toc h3{margin:18px 0 8px;font-size:16px}.toc h3 a{color:var(--ink);text-decoration:none}
.toc .tiles{display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:10px}
.toc .tiles a{display:flex;flex-direction:column;gap:2px;padding:12px 14px;border:1px solid var(--line);border-radius:10px;text-decoration:none;color:var(--ink);background:#fff}
.toc .tiles a:hover{border-color:var(--bluefill);background:var(--cream)}
.toc .tiles b{font-weight:600}.toc .tiles span{font-size:13.5px;color:var(--grey)}
.toc details{margin-top:14px}.toc summary{cursor:pointer;font-weight:600;color:var(--blue);padding:6px 0}
.toc .qs{columns:2;column-gap:36px;margin-top:8px}.toc .qs div{break-inside:avoid;margin-bottom:16px}
.toc .qs h4{margin:0 0 4px;font-size:15px}.toc .qs h4 a{color:var(--ink);text-decoration:none}
.toc .qs div>a{display:block;padding:2px 0;font-size:15px;text-decoration:none}.toc .qs div>a:hover{text-decoration:underline}
.doc h2,.doc h3{scroll-margin-top:130px}
.up{margin-top:40px}.up a{text-decoration:none;font-weight:600}
@media (max-width:700px){.toc .qs{columns:1}.docsearch{position:static}}
.doc{max-width:860px}.doc.wide{max-width:1040px}
.doc h2{font-size:clamp(22px,2.6vw,30px);border-top:1px solid var(--line);padding-top:30px;margin-top:44px}
.doc h3{font-size:18px;margin:26px 0 4px}.doc p{margin:6px 0 12px}
.doc code{background:var(--cream);border:1px solid var(--line);border-radius:4px;padding:1px 6px}
.doc h2#contents+ol.steps{columns:2;column-gap:36px}
.doc figure{margin:22px 0}.doc .gallery{display:grid;grid-template-columns:repeat(2,1fr);gap:14px;margin:22px 0}.doc .gallery figure{margin:0}
.tablewrap{overflow-x:auto;margin:14px 0 22px;border:1px solid var(--line);border-radius:var(--r);background:#fff}
table{border-collapse:collapse;width:100%;font-size:15px}th,td{text-align:left;padding:10px 14px;border-bottom:1px solid var(--line);vertical-align:top}
th{font-size:12.5px;letter-spacing:.08em;text-transform:uppercase;color:#fff;background:var(--ink);white-space:nowrap}
tbody tr:nth-child(even){background:#f7f7fb}tbody tr:last-child td{border-bottom:0}td:first-child{color:var(--ink);font-weight:600}

footer{background:var(--dark);padding:56px 0 44px;color:var(--chrome);font-size:15px}
.fcols{display:grid;grid-template-columns:1.4fr 1fr 1fr 1fr;gap:32px}footer h4{margin:0 0 14px;font-size:16px;font-weight:600;color:#fff}
footer a{display:block;color:var(--bluelight);padding:4px 0}footer a.brand{display:flex;color:#fff}
.legal{margin-top:36px;padding-top:22px;border-top:1px solid rgba(255,255,255,.12);font-size:13.5px}

@supports (animation-timeline:view()){.reveal{animation:appear linear both;animation-timeline:view();animation-range:entry 0% entry 30%}
@keyframes appear{from{opacity:0;transform:translateY(22px)}to{opacity:1;transform:none}}}

@media (max-width:960px){
 .hero .grid{grid-template-columns:1fr}.bento,.grid3{grid-template-columns:1fr 1fr}.shield{grid-template-columns:1fr 1fr}
 .row,.row.flip{grid-template-columns:1fr}.row.flip .txt{order:0}.fcols{grid-template-columns:1fr 1fr}.doc h2#contents+ol.steps{columns:1}.doc .gallery{grid-template-columns:1fr}
}
@media (max-width:620px){
 header.top .wrap{height:auto;flex-wrap:wrap;gap:6px;padding-top:8px}
 .brand{font-size:16px;gap:8px}.brand img{width:30px;height:30px}
 .lang{margin-left:0;margin-inline-start:auto;margin-top:0;align-self:auto}
 /* the links wrap onto a second line instead of scrolling sideways out of sight (Download was cut off at 375 px) */
 nav{order:3;width:100%;margin-left:0;gap:2px 2px;flex-wrap:wrap;padding-bottom:8px}
 nav a{flex:none;font-size:14.5px;padding:9px 10px}
 nav a.dl{padding:8px 14px;margin-left:6px;font-size:14.5px}
 .wrap{padding:0 18px}.final .box{padding:0 18px}
 .bento,.grid3,.shield,.cols,.warn{grid-template-columns:1fr}.nums{grid-template-columns:1fr 1fr;gap:26px 14px}
 .btn{width:100%;justify-content:center}.tile,.card{padding:22px}.tile{padding-bottom:0}.final{padding:56px 0}
 .fcols{grid-template-columns:1fr;gap:28px}footer{padding:44px 0 36px}footer a{padding:7px 0}.legal{margin-top:28px}
}
/* the language menu in the top bar: a native disclosure, so it works without a script */
.lang{position:relative;margin-left:6px;align-self:center}
.lang summary{list-style:none;cursor:pointer;display:flex;align-items:center;gap:8px;color:var(--chrome);font-size:14.5px;line-height:1;padding:9px 13px;border:1px solid rgba(255,255,255,.18);border-radius:100px;white-space:nowrap}
.lang summary::-webkit-details-marker{display:none}
.lang summary svg{width:16px;height:16px;flex:none;fill:none;stroke:currentColor;stroke-width:1.6;stroke-linecap:round}
.lang summary:hover,.lang[open] summary{color:#fff;border-color:rgba(255,255,255,.45)}
.lang summary:focus-visible{outline:3px solid var(--bluelight);outline-offset:2px}
.lang .menu{position:absolute;inset-inline-end:0;top:calc(100% + 10px);width:min(460px,calc(100vw - 32px));max-height:min(70vh,560px);overflow:auto;display:grid;grid-template-columns:1fr 1fr;gap:2px;padding:10px;background:#15084b;border:1px solid rgba(255,255,255,.14);border-radius:10px;box-shadow:0 24px 50px -20px rgba(0,0,0,.7);z-index:60}
.lang .menu a{display:block;color:var(--chrome);font-size:15px;line-height:1.3;padding:9px 12px;border-radius:6px;text-decoration:none}
.lang .menu a:hover{background:rgba(255,255,255,.08);color:#fff}
.lang .menu a[aria-current="true"]{background:var(--blue);color:#fff;font-weight:600}
.partial{background:var(--cream);border-bottom:1px solid var(--line);color:var(--grey);font-size:14.5px;padding:9px 0}
.partial .wrap{display:flex;gap:10px;align-items:center}
.partial .wrap::before{content:"";width:8px;height:8px;background:var(--orange);flex:none}
/* right to left (Arabic, Urdu): the sides that are fixed in the rules above are turned round */
html[dir=rtl] .row li{padding-left:0;padding-right:24px}
html[dir=rtl] .row li::before{left:auto;right:0}
html[dir=rtl] ul.plain,html[dir=rtl] ol.steps{padding-left:0;padding-right:22px}
html[dir=rtl] .note{border-left:0;border-right:4px solid var(--orange);border-radius:6px 0 0 6px}
html[dir=rtl] h1,html[dir=rtl] h2,html[dir=rtl] .eyebrow{letter-spacing:0;text-transform:none}
/* scripts without Latin capitals: no capitals, no tracking, and Korean keeps its words whole */
html:lang(ar) .eyebrow,html:lang(ur) .eyebrow,html:lang(ja) .eyebrow,html:lang(zh-hans) .eyebrow,html:lang(zh-hant) .eyebrow,
html:lang(ko) .eyebrow,html:lang(th) .eyebrow,html:lang(bn) .eyebrow,html:lang(gu) .eyebrow,html:lang(hi) .eyebrow,html:lang(ne) .eyebrow{letter-spacing:0;text-transform:none}
html:lang(ko) body{word-break:keep-all}
/* on a phone the globe sits at the right of the top bar and the menu opens as a panel across the screen under it:
   anchored to the button, it opened leftwards past the edge and hid half the languages (5 Dec 2026) */
@media (max-width:620px){.lang{margin-left:0;margin-inline-start:auto;position:static}.lang .lname{display:none}
 .lang .menu{position:fixed;left:12px;right:12px;top:62px;width:auto;max-height:calc(100vh - 78px);max-height:calc(100dvh - 78px)}}
@media (prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}html{scroll-behavior:auto}}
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

NAV = [("index.html#features", "nav_features", ""), ("guide.html", "nav_guide", ""), ("help.html", "nav_help", "keep"), ("privacy.html", "nav_privacy", ""), ("download.html", "nav_download", "dl")]  # (page, key of its text, class)

# One page per thing a host searches for:
# (file, title, description, h1, lead, picture, alt, sections, icon, short name, one line for the front page)
FEATURES = [
    ("record-tiktok-live-on-pc.html", "Record any TikTok live on your PC, without logging in",
     "Record any public TikTok live on a Windows PC, yours or anyone else's, automatically and without a TikTok login. The chat, gifts and battle scores are saved with it.",
     "Record any TikTok live, without logging in",
     "Add any public account, yours or someone else's. When they go live the recording starts by itself and stops when they end. No TikTok login, no account, nothing to press.",
     "dark_live.png", "The Live page with a live playing and its chat, gifts and viewers beside it",
     [("How it works", ["Install the app and add any @username: your own, a host you manage, or anyone whose lives are public. No TikTok login is needed.",
                        "Leave it running in the tray, by the clock. It checks each account for a live.",
                        "When one goes live it tells you, starts recording, and saves the chat, gifts, follows and battle scores next to the video.",
                        "When the live ends you get an MP4 on your own PC, ready to replay, clip or hand to an editor.",
                        "The Recordings page lists every recording from every account, says whether recording is armed, and lists any live that was not recorded, or only in part, with the reason."]),
      ("Good to know", ["Recording uses ffmpeg, a free tool the installer fetches for you.",
                        "The video is the public stream TikTok sends to viewers, at the quality TikTok offers.",
                        "The app checks on a timer, so a very short live can be missed and the first seconds may not be caught.",
                        "It cannot know what happened while it was closed or the PC was asleep: it lists those times as “may have been missed”.",
                        "Mark a recording Keep for ever and no clean-up removes it.",
                        "It records as many accounts at once as you add, and each can be switched on or off for recording.",
                        "Only public lives can be recorded: a private account's live is not available without being let in.",
                        "A recording of someone else's live is their work. Keep it to yourself or ask before you share it."])],
     "record", "Record any live, no login", "Add any public account, yours or anyone's. Their lives are recorded by themselves, with chat, gifts and battle scores, and no TikTok login."),
    ("tiktok-live-replay-with-chat.html", "TikTok live replay with chat, gifts and battle scores",
     "Watch a past TikTok live again on your PC with the chat, gifts and battle scores playing back in time with the video.",
     "Replay any saved live, with its chat",
     "A saved live plays back with everything that happened around it: the chat scrolls, gifts land and the battle bar moves, all in time with the video.",
     "dark_replay.png", "Replay of a saved live with chat, gifts and the battle bar in step with the video",
     [("What you can do", ["Jump to any moment by clicking a comment, a gift or a mark on the timeline. Point at a mark to read what it is.",
                           "See who gifted most across the whole live, not only what was on screen at the end.",
                           "Search every saved chat for a name or a word and open the live at that second.",
                           "Mark the moments worth clipping and export them for your editor.",
                           "Cut a vertical clip with that stretch's chat burned in as captions."]),
      ("Good to know", ["Replay needs the live to have been saved by the app while it was running. It cannot fetch lives from before you installed it.",
                        "Chat, gifts and scores are saved even when video recording is off.",
                        "Captions on a clip are the chat, not what was said: the app does not turn speech into text."])],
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
                         "A thank-you list after each live: top givers, first-time givers and people who came back, ready to paste.",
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
                                "Am I on pace for my monthly diamond or follower goal?", "How do my accounts compare side by side?",
                                "How did each post do against my usual, and when is the best time to post?", "What did each month bring in, as an estimate?",
                                "Which posts draw comments and shares, not only views?",
                                "Any question of your own: slice gifts, chat and follows by day, time, person, gift, battle or guest, and click any cell to see what is behind it."]),
      ("Good to know", ["Pick any period, including your own dates, and compare it with the period before.",
                        "Every list sorts, exports to a spreadsheet file, and opens the detail behind a number.",
                        "The numbers cover lives the app was connected to. Income by month is an estimate from the gifts it saw, not TikTok's payout.",
                        "It does not sign in to TikTok Studio. You can import a file you downloaded from there; check the preview, because TikTok's column names vary.",
                        "Post numbers come from the public view and like counts, noted about once an hour while the app runs.",
                        "From version 2.3.0 each post's comments and shares are noted with them.",
                        "Show one account on every page, or all of them, with the account switch at the top of the app."])],
     "chart", "Live analytics", "Best times and length, what battles are worth, how each post did, follower growth and your pace against the month's goal."),
    ("share-cards-and-clips.html", "Share cards and clips from your TikTok live, for editors",
     "Turn a saved TikTok live into thank-you cards for top gifters, battle results, recaps and highlight clips, sized for TikTok.",
     "Share cards and clips, ready to post",
     "After a live, make a top-gifters card with their profile pictures, a battle result, a recap or a highlight reel, already in TikTok's shape.",
     "card_gifters.png", "A top gifters thank-you card with profile pictures, in the 9:16 TikTok shape",
     [("What you get", ["Cards in 9:16, square or wide, kept clear of the parts of the screen TikTok covers.",
                        "Your own colours and name on every card, with a caption drafted for you.",
                        "Highlights found from the chat, gifts and viewer peaks, cut into clips or one reel.",
                        "A one-page report of a live to send to the host: the numbers, who to thank and what to repeat.",
                        "Screenshot, screen recording with sound, and a phone-shaped presentation mode for filming the app itself."]),
      ("Good to know", ["Clips are cut from lives the app recorded. Cards only need the saved chat and gifts.",
                        "Nothing is posted for you: files are saved to your PC and you post them yourself.",
                        "A report names viewers and what they gave. Send it only to people who should see that."])],
     "share", "Share cards and clips", "Thank-you cards with your gifters' pictures, battle results, recaps and highlight reels, sized for TikTok."),
    ("obs-overlays.html", "Free OBS overlays for TikTok live: goal bar, gifter leaderboard, recent gifts, poll and giveaway winner",
     "Add a live goal bar, a top gifters leaderboard, a recent gifts feed, a chat poll and a giveaway winner to OBS as browser sources, driven by your TikTok live. Free, on your own PC.",
     "Overlays for OBS, fed by your live",
     "Five browser sources with a see-through background: a goal bar, the top gifters and the latest gifts that update as your live goes on, and a poll and a giveaway winner that you show when you choose.",
     "overlays.png", "The goal bar, top gifters and latest gifts overlays over a stand-in for the live picture",
     [("How to use them", ["Switch overlays on in Settings (they are off until you do).",
                           "In OBS, add a Browser source and paste the address the app shows for the goal bar, leaderboard, recent gifts, poll or winner.",
                           "Go live. The goal bar, leaderboard and gifts follow your live by themselves.",
                           "Run a poll or a giveaway in the co-pilot and press Show on overlay when you want it on screen.",
                           "Other tools can read the same numbers, and get a signal when a gift reaches a size you choose."]),
      ("Good to know", ["The overlays are served on your own PC only. Nothing outside it can reach them.",
                        "They use your brand colours from the app.",
                        "The app only reads a live. It counts poll votes and giveaway entries from the chat; it cannot post in the chat.",
                        "The picture above shows three of the five overlays with made-up names, over a plain colour where your live would be."])],
     "layers", "Overlays for OBS", "A goal bar, a gifter leaderboard, a gift feed, a poll and a giveaway winner as browser sources for your live."),
]
EXTRA_IMAGES = ["phone_home.png", "phone_replay.png", "dark_dashboard.png", "dark_replay_whole.png", "dark_gifter_profile.png", "card_recap_square.png", "card_battle_wide.png", "dark_scorecard.png", "dark_dashboard_gujarati.png", "dark_dashboard_arabic.png"]


def svg(name: str) -> str:
    return f"<span class='icon'><svg viewBox='0 0 24 24'>{ICONS[name]}</svg></span>"


GLOBE = "<svg viewBox='0 0 24 24' aria-hidden='true'><circle cx='12' cy='12' r='9'/><path d='M3 12h18M12 3c2.5 2.7 3.8 5.7 3.8 9s-1.3 6.3-3.8 9c-2.5-2.7-3.8-5.7-3.8-9S9.5 5.7 12 3z'/></svg>"


def T(key: str) -> str:
    """The text of this key in the language of the page being built: English where that language lacks it."""
    return (STR[CUR].get(key) or STR["en"][key]).replace("{name}", NAME)


def Th(key: str, accent: str = "") -> str:
    """T() as HTML: escaped, a line break for each newline, and [[words]] set in the accent colour (accent: extra attributes)."""
    return re.sub(r"\[\[(.+?)\]\]", lambda m: f'<span class="grad"{accent}>{m.group(1)}</span>', html.escape(T(key))).replace("\n", "<br>")


def base_dir(lang: str) -> str:
    return "" if lang == "en" else lang


def from_here(path: str) -> str:
    """The path from the page being built to a file written from the top of the site (pictures, the style sheet)."""
    return posixpath.relpath(path, base_dir(CUR) or ".")


def page_href(target: str, lang: str | None = None) -> str:
    """A link from the page being built to a page of the site, in `lang`; English where that language lacks the page."""
    lang = lang or CUR
    path, hash_, frag = target.partition("#")
    if lang != "en" and path not in TRANSLATED[lang]:
        lang = "en"
    return from_here(posixpath.join(base_dir(lang), path)) + (hash_ + frag)


def lang_menu(file: str) -> str:
    """The language menu: each language opens this page in it, or that language's front page if it has no such page."""
    e = html.escape
    items = []
    for c in LANGS:
        target = file if (c == "en" or file in TRANSLATED[c]) else "index.html"
        tag = HREF.get(c, c)
        here = ' aria-current="true"' if c == CUR else ""
        items.append(f'<a href="{e(page_href(target, c))}" lang="{tag}" hreflang="{tag}"{here}>{e(STR[c]["language_name"])}</a>')
    return (f'<details class="lang"><summary aria-label="{e(T("language_label"))}">{GLOBE}'
            f'<span class="lname">{e(STR[CUR]["language_name"])}</span></summary><div class="menu">{"".join(items)}</div></details>')


def page(file: str, title: str, desc: str, body: str) -> str:
    e = html.escape
    lang = CUR
    nav = "".join(f'<a href="{e(page_href(h))}"' + (f' class="{c}"' if c else "")
                  + (' aria-current="page"' if "#" not in h and h == file else "") + f">{e(T(k))}</a>" for h, k, c in NAV)
    if lang == "en":
        feat = "".join(f'<a href="{e(page_href(f[0]))}">{e(f[9])}</a>' for f in FEATURES)
    else:
        feat = f'<a href="{e(page_href("index.html#features"))}">{e(T("nav_features"))}</a>'
    canon = BASE + (base_dir(lang) + "/" if lang != "en" else "") + ("" if file == "index.html" else file)
    alts = ""
    if file == "index.html":   # every language's front page, so a search engine shows the right one
        alts = "".join(f'<link rel="alternate" hreflang="{HREF.get(c, c)}" href="{BASE + (c + "/" if c != "en" else "")}">' for c in LANGS)
        alts += f'<link rel="alternate" hreflang="x-default" href="{BASE}">'
    return f"""<!doctype html>
<html lang="{HREF.get(lang, lang)}" dir="{'rtl' if lang in RTL else 'ltr'}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta name="theme-color" content="#0c0429">
<link rel="canonical" href="{e(canon)}">
{alts}
<meta property="og:type" content="website">
<meta property="og:site_name" content="{NAME}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{e(canon)}">
<meta property="og:image" content="{BASE}img/preview.png">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{e(from_here('img/icon.png'))}">
<link rel="stylesheet" href="{e(from_here('style.css'))}">
</head>
<body>
<header class="top"><div class="wrap">
<a class="brand" href="{e(page_href('index.html'))}"><img src="{e(from_here('img/icon.png'))}" alt="" width="34" height="34">{NAME}</a>
<nav>{nav}</nav>{lang_menu(file)}
</div></header>
<main>
{body}
</main>
<footer><div class="wrap">
<div class="fcols">
<div><a class="brand" href="{e(page_href('index.html'))}" style="margin-bottom:12px"><img src="{e(from_here('img/icon.png'))}" alt="" width="34" height="34">{NAME}</a>
<div>{e(T("footer_tagline"))}</div></div>
<div><h4>{e(T("footer_what"))}</h4>{feat}</div>
<div><h4>{e(T("footer_start"))}</h4><a href="{e(page_href('download.html'))}">{e(T("nav_download"))}</a><a href="{e(page_href('guide.html'))}">{e(T("footer_guide"))}</a><a href="{e(page_href('help.html'))}">{e(T("nav_help"))}</a><a href="{e(page_href('phone.html'))}">{e(T("footer_phone"))}</a><a href="{e(page_href('troubleshooting.html'))}">{e(T("footer_trouble"))}</a><a href="{e(page_href('settings.html'))}">{e(T("footer_settings"))}</a><a href="{e(page_href('privacy.html'))}">{e(T("nav_privacy"))}</a></div>
<div><h4>{e(T("footer_project"))}</h4><a href="{REPO}">{e(T("footer_source"))}</a><a href="{REPO}/releases/latest">{e(T("footer_release"))}</a><a href="{REPO}/issues">{e(T("footer_report"))}</a><a href="{e(page_href('code-signing-policy.html'))}">{e(T("footer_signing"))}</a></div>
</div>
<div class="legal">{e(T("legal"))}</div>
</div></footer>
</body>
</html>
"""


def cta(ticks: bool = True) -> str:
    t = ('<ul class="ticks">' + "".join(f"<li>{html.escape(T(f'tick_{i}'))}</li>" for i in range(1, 5)) + "</ul>") if ticks else ""
    return (f'<div class="cta"><a class="btn" href="{SETUP}">{DOWN}{html.escape(T("cta_download"))}</a>'
            f'<a class="btn ghost" href="{html.escape(page_href("download.html"))}">{html.escape(T("cta_other"))}</a>{store_badge()}</div>{t}')


def have(name: str) -> bool:
    """False for a picture a document names that is not in docs/images yet (see images())."""
    return name.replace(".png", ".webp") in SIZES


def pic(name: str, alt: str, lazy: bool = True) -> str:
    out = name.replace(".png", ".webp")
    key = f"{CUR}/{out}" if f"{CUR}/{out}" in SIZES else out   # the app's own screenshot in this language, if one was taken
    w, h = SIZES[key]
    return f'<img src="{html.escape(from_here("img/" + key))}" alt="{html.escape(alt)}" width="{w}" height="{h}"' + (' loading="lazy"' if lazy else "") + ">"


def ul(items: list[str], cls: str = "plain", tag: str = "ul") -> str:
    return f'<{tag} class="{cls}">' + "".join(f"<li>{html.escape(i)}</li>" for i in items) + f"</{tag}>"


DL: int | None = None   # installer downloads over every release (scripts/download_count.py); None: GitHub was not reached


def dl_line() -> str:
    """The public download count. The daily publish writes the newest number into the span; without a number
    at build time the line is left out rather than showing a wrong one."""
    if DL is None:
        return ""
    from download_count import shown
    return ('<div class="small dl-line">' + T("dl_line").replace("{n}", '<span class="dl-count">' + shown(DL) + '</span>') + '</div>')


def final() -> str:
    return (f'<section class="final"><div class="box"><h2>{html.escape(T("final_h2"))}</h2>'
            f'<p class="lead">{html.escape(T("final_lead"))}</p>'
            f'<div class="cta"><a class="btn" href="{SETUP}">{DOWN}{html.escape(T("cta_download"))}</a>'
            f'<a class="btn ghost" href="{html.escape(page_href("download.html"))}">{html.escape(T("cta_other"))}</a>'
            f'<a class="btn ghost" href="{html.escape(page_href("help.html"))}">{html.escape(T("nav_help"))}</a>' + store_badge() + '</div>'
            f'<div class="small">{html.escape(T("final_small"))}</div>' + dl_line() + '</div></section>')


def home() -> str:
    """The front page. Every text is a key (T / Th), so a language's file sets all of it."""
    f = {x[8]: x for x in FEATURES}
    e = html.escape

    def tile(key: str, cls: str, image: str, portrait: bool = False) -> str:
        return (f'<a class="tile {cls} reveal" href="{page_href(f[key][0])}"><div>{svg(key)}<h3>{e(T("h_tile_" + key + "_t"))}</h3>'
                f'<p>{e(T("h_tile_" + key + "_d"))}</p><div class="go">{e(T("h_see_how"))}</div></div>'
                f'<div class="pic{" portrait" if portrait else ""}" style="margin-top:22px">{pic(image, T("h_alt_" + key))}</div></a>')

    def row(key: str, image: str, flip: bool, glow: str, narrow: bool = False) -> str:
        points = "".join(f"<li>{e(T(f'h_row_{key}_{i}'))}</li>" for i in (1, 2, 3))
        return (f'<div class="row{" flip" if flip else ""} reveal"><div class="txt"><span class="eyebrow">{e(T("h_tile_" + key + "_t"))}</span>'
                f'<h2 style="margin-top:14px">{e(T("h_row_" + key + "_h2"))}</h2><p>{e(T("h_row_" + key + "_p"))}</p>'
                f'<ul>{points}</ul>'
                f'<p><a href="{page_href(f[key][0])}" style="font-weight:650">{e(T("h_more"))}</a></p></div>'
                f'<div class="frame {glow}{" narrow" if narrow else ""}">{pic(image, T("h_alt_row_" + key))}</div></div>')

    def card(icon: str, n: int, items: int) -> str:
        return (f'<div class="card reveal">{svg(icon)}<h3>{e(T(f"h_who_{n}_h3"))}</h3><p>{e(T(f"h_who_{n}_p"))}</p>'
                + ul([T(f"h_who_{n}_{i}") for i in range(1, items + 1)]) + '</div>')

    def shield(icon: str, n: int) -> str:
        return f'<div class="card reveal">{svg(icon)}<h3>{e(T(f"{n}_h3"))}</h3><p>{e(T(f"{n}_p"))}</p></div>'

    hero = ('<section class="hero"><div class="wrap"><div class="grid"><div>'
            f'<span class="eyebrow">{e(T("hero_eyebrow"))}</span>'
            f'<h1>{Th("hero_h1")}</h1>'
            f'<p class="lead"><b style="font-weight:600;color:#fff">{e(T("hero_lead_b"))}</b> {e(T("hero_lead"))}</p>'
            + cta()
            + '</div><div class="window"><div class="bar"><i></i><i></i><i></i><span>TT HostKit</span></div>'
            + pic("dark_dashboard.png", T("h_alt_hero"), lazy=False)
            + '</div></div></div></section>')
    strip = ('<div class="strip"><div class="wrap nums">'
             + "".join(f'<div><b>{e(T(f"strip_{i}"))}</b><span>{e(T(f"strip_{i}s"))}</span></div>' for i in range(1, 5))
             + '</div></div>')
    bento = ('<section id="features"><div class="wrap"><div class="center reveal">'
             f'<span class="eyebrow">{e(T("feat_eyebrow"))}</span>'
             f'<h2 style="margin-top:14px">{Th("feat_h2")}</h2>'
             f'<p class="lead">{e(T("feat_lead"))}</p></div><div class="bento">'
             + tile("record", "w4 tall", "dark_live.png")
             + tile("share", "", "card_gifters.png", portrait=True)
             + tile("replay", "w3", "dark_replay.png")
             + tile("gift", "w3", "dark_analytics_giving.png")
             + tile("chart", "w3", "dark_analytics_overview.png")
             + tile("layers", "w3", "overlays.png")
             + "</div></div></section>")
    rows = ('<section class="cream"><div class="wrap">'
            + row("replay", "dark_replay_whole.png", False, "")
            + row("gift", "dark_gifter_profile.png", True, "glow2")
            + row("chart", "dark_scorecard.png", False, "glow3")
            + row("share", "card_recap_square.png", True, "", narrow=True)
            + "</div></section>")
    rows = rows.replace('<section class="cream">', '<section>', 1)
    key = ('<section class="cream" id="record"><div class="wrap"><div class="row" style="margin-top:0"><div class="txt">'
           f'<span class="eyebrow">{e(T("h_key_eyebrow"))}</span>'
           f'<h2 style="margin-top:14px">{Th("h_key_h2", KEY_ACCENT)}</h2>'
           f'<p>{e(T("h_key_p"))}</p>'
           '<ul>' + "".join(f"<li>{e(T(f'h_key_li{i}'))}</li>" for i in range(1, 5)) + '</ul>'
           f'<p><a href="{page_href("record-tiktok-live-on-pc.html")}">{e(T("h_key_link"))}</a></p></div>'
           '<figure class="frame">' + pic("dark_live.png", T("h_alt_key")) + '</figure></div></div></section>')
    v = from_here("video/tthostkit_promo_")
    watch = ('<section class="dark" id="video"><div class="wrap">'
             f'<span class="eyebrow">{e(T("h_watch_eyebrow"))}</span>'
             f'<h2 style="margin-top:14px">{e(T("h_watch_h2"))}</h2>'
             '<div class="vids">'
             f'<figure><video controls playsinline preload="none" width="1920" height="1080" poster="{v}wide.jpg"><source src="{v}wide.mp4" type="video/mp4"></video></figure>'
             f'<div class="get"><a href="{v}tiktok.mp4" download style="margin:0"><img src="{v}tiktok.jpg" width="1080" height="1920" loading="lazy" alt="{e(T("h_watch_alt"))}"></a>'
             f'<div><h3>{e(T("h_watch_h3"))}</h3><p>{e(T("h_watch_p"))}</p>'
             f'<a href="{v}tiktok.mp4" download>{e(T("h_watch_dl_tall"))}</a><a href="{v}wide.mp4" download>{e(T("h_watch_dl_wide"))}</a></div></div>'
             '</div></div></section>')
    who = ('<section id="who"><div class="wrap"><div class="center reveal">'
           f'<span class="eyebrow">{e(T("h_who_eyebrow"))}</span><h2 style="margin-top:14px">{e(T("h_who_h2"))}</h2></div><div class="grid3">'
           + card("user", 1, 3) + card("share", 2, 4) + card("lock", 3, 3) + '</div></div></section>')
    tools = ('<section class="dark" id="tools"><div class="wrap"><div class="center reveal">'
             f'<span class="eyebrow">{e(T("h_tools_eyebrow"))}</span><h2 style="margin-top:14px">{e(T("h_tools_h2"))}</h2>'
             f'<p class="lead">{e(T("h_tools_lead"))}</p></div><div class="shield">'
             + shield("record", "h_tools_1") + shield("eye", "h_tools_2") + shield("chart", "h_tools_3") + shield("user", "h_tools_4")
             + '</div></div></section>')
    langs = ('<section id="languages"><div class="wrap"><div class="center reveal">'
             f'<span class="eyebrow">{e(T("h_langs_eyebrow"))}</span>'
             f'<h2 style="margin-top:14px">{Th("h_langs_h2")}</h2>'
             f'<p class="lead">{e(T("h_langs_lead").replace("{list}", ", ".join(STR[c]["language_name"] for c in LANGS)))}</p></div>'
             '<div class="cols" style="margin-top:28px">'
             f'<div class="frame reveal">{pic("dark_dashboard_gujarati.png", T("h_alt_gu"))}</div>'
             f'<div class="frame glow2 reveal">{pic("dark_dashboard_arabic.png", T("h_alt_ar"))}</div></div>'
             '<p class="center" style="margin-top:22px">'
             + (e(T("h_langs_machine")) + " " if CUR != "en" else "")
             + ("This website and the help pages are in English. " if CUR == "en" else "")
             + f'<a href="{page_href("guide.html#language")}">{e(T("h_langs_more"))}</a></p></div></section>')
    how = ('<section><div class="wrap"><div class="center reveal">'
           f'<span class="eyebrow">{e(T("h_how_eyebrow"))}</span><h2 style="margin-top:14px">{e(T("h_how_h2"))}</h2></div>'
           '<div class="grid3">'
           + "".join(f'<div class="card step reveal"><b>{i}</b><h3>{e(T(f"h_how_{i}_h3"))}</h3><p>{e(T(f"h_how_{i}_p"))}</p></div>' for i in (1, 2, 3))
           + '</div></div></section>')
    phone = ('<section id="phone"><div class="wrap"><div class="row" style="margin-top:0"><div class="txt">'
             f'<span class="eyebrow">{e(T("h_phone_eyebrow"))}</span>'
             f'<h2 style="margin-top:14px">{e(T("h_phone_h2"))}</h2>'
             f'<p>{e(T("h_phone_p"))}</p>'
             '<ul>' + "".join(f"<li>{e(T(f'h_phone_{i}'))}</li>" for i in range(1, 8)) + '</ul>'
             f'<p><a href="{page_href("phone.html")}">{e(T("h_phone_link1"))}</a> · '
             f'<a href="{page_href("phone.html#part-3-privacy-when-a-team-uses-it")}">{e(T("h_phone_link2"))}</a></p></div>'
             '<div class="phones"><figure class="frame">' + pic("phone_home.png", T("h_phone_alt1"))
             + '</figure><figure class="frame">' + pic("phone_replay.png", T("h_phone_alt2")) + '</figure></div></div></div></section>')
    priv = ('<section class="cream"><div class="wrap"><div class="center reveal">'
            f'<span class="eyebrow">{e(T("h_priv_eyebrow"))}</span><h2 style="margin-top:14px">{e(T("h_priv_h2"))}</h2>'
            f'<p class="lead">{e(T("h_priv_lead"))}</p></div><div class="shield">'
            + shield("lock", "h_priv_1") + shield("user", "h_priv_2") + shield("eye", "h_priv_3") + shield("code", "h_priv_4")
            + f'</div><p class="center" style="margin-top:26px"><a href="{page_href("privacy.html")}" style="font-weight:650">{e(T("h_priv_link"))}</a></p></div></section>')
    return hero + strip + key + watch + bento + rows + who + tools + langs + how + phone + priv + final()


def feature(f: tuple) -> str:
    _file, _t, _d, h1, lead, image, alt, sections, icon, short, _one = f
    width = "380px" if image.startswith("card_") else "1080px"
    body = ('<section class="page"><div class="wrap">'
            f'<span class="eyebrow">{html.escape(short)}</span><h1>{html.escape(h1)}</h1><p class="lead">{html.escape(lead)}</p>' + cta()
            + '</div></section>'
            f'<section style="padding-bottom:0"><div class="wrap"><figure class="frame" style="max-width:{width};margin:0 auto">{pic(image, alt, lazy=False)}</figure></div></section>')
    cards = "".join(f'<div class="card reveal">{svg(icon if i == 0 else "eye")}<h3>{html.escape(head)}</h3>'
                    + ul(items, "steps" if head.startswith("How") else "plain", "ol" if head.startswith("How") else "ul") + "</div>" for i, (head, items) in enumerate(sections))
    others = "".join(f'<a class="card reveal" href="{o[0]}">{svg(o[8])}<h3>{html.escape(o[9])}</h3><p>{html.escape(o[10])}</p></a>'
                     for o in FEATURES if o[0] != f[0])
    return (body + f'<section style="padding-bottom:0"><div class="wrap"><div class="cols">{cards}</div></div></section>'
            + f'<section class="cream" style="margin-top:clamp(60px,8vw,96px)"><div class="wrap"><span class="eyebrow">More in {NAME}</span>'
              f'<h2 style="margin-top:14px">Everything else it does</h2><div class="grid3">{others}</div></div></section>' + final())


def inner(eyebrow: str, h1: str, lead: str, body: str) -> str:
    return (f'<section class="page"><div class="wrap"><span class="eyebrow">{html.escape(eyebrow)}</span><h1>{h1}</h1>'
            f'<p class="lead">{lead}</p></div></section><section><div class="wrap">{body}</div></section>')


MAC_LINE = "curl -fsSL https://raw.githubusercontent.com/tthostkit/tthostkit/main/get.sh | sh"


def mac_section() -> str:
    """The Mac install, marked as the beta it is. The same facts are in the README."""
    asks = ["The first time you record the app, the Mac asks to let TT HostKit record the screen. Allow it in System Settings, Privacy and Security, "
            "Screen Recording, then start the recording again. After an update the Mac may ask again, because the app is not signed.",
            "The first alert may ask to allow notifications from “Script Editor”. Allow it to see alerts."]
    diffs = ["Alerts show a title, text and sound, but no buttons and no picture, and the Mac lists them under “Script Editor”.",
             "Recordings of the app carry the sound of the app’s own players (live, replay, posts) only, not alert sounds or the built-in browser, "
             "and sound and picture timing has not been measured on a Mac.",
             "The app lives in the menu bar at the top of the screen instead of the tray.",
             "ffmpeg is not installed for you. Recording needs it; with Homebrew it is: brew install ffmpeg",
             "There is no double-click installer yet. A disk image (.dmg) is built for the future, but it is not signed, so a Mac blocks it when it "
             "comes from a browser. Use the Terminal line.",
             "The build is for Intel Macs. An Apple-silicon Mac runs it through Rosetta, which Apple offers to install."]
    return ('<h2 style="margin-top:56px" id="mac">Mac (beta, untested on a real Mac)</h2>'
            '<p class="lead">The Mac version is built and tested on GitHub’s Mac machines, but no person has run it on a real Mac yet. '
            'Treat it as a beta and tell us what you find.</p>'
            '<div class="cols"><div class="card">' + svg("code") + '<h3>One line in Terminal</h3>'
            '<p>Open Terminal (press Command and Space, type Terminal, press Return), paste this line and press Return:</p>'
            f'<pre>{MAC_LINE}</pre>'
            '<p>It downloads the newest release for your Mac’s chip, checks it against the published checksum, and puts TT HostKit in the Applications '
            'folder of your own user, where Launchpad and Spotlight find it. It does not ask for your password and installs nothing else. '
            'Run the same line again to update. From version 2.2.0 the Mac checksum list is signed with the project’s key, like the Windows one; '
            'the line itself checks the checksum, not the signature.</p>'
            '<h3 style="margin-top:26px">To remove it</h3>'
            f'<pre>{MAC_LINE} -s -- --uninstall</pre>'
            '<p>Your recordings, data and settings are kept. Add <code>--remove-data</code> to the end to delete those too.</p>'
            '<h3 style="margin-top:26px">What you need</h3>'
            + ul(["macOS 12 or later. The build is for Intel Macs; an Apple-silicon Mac runs it through Rosetta, which Apple offers to install.", "An internet connection that can reach TikTok.",
                  "About 1.5 GB of disk space for the app, plus room for your recordings."])
            + '</div><div class="card">' + svg("eye") + '<h3>What your Mac will ask</h3>' + ul(asks)
            + '<h3 style="margin-top:26px">What differs from Windows</h3>' + ul(diffs) + '</div></div>')


def download() -> str:
    body = ('<div class="cols"><div class="card">' + svg("record") + '<h3>1. The installer (easiest)</h3>'
            f'<div class="cta" style="margin:18px 0 12px"><a class="btn" href="{SETUP}">{DOWN}Download TTHostKit-Setup.exe</a></div>' + dl_line()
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
            '<div class="card" id="store" style="margin-top:22px">' + svg("lock") + '<h3>Or get it from the Microsoft Store</h3>'
            f'<div class="cta" style="margin:18px 0 12px">{store_badge()}</div>'
            + ul(["The Store copy is signed by Microsoft, so Windows shows no warning when you install it.",
                  "It is the same app, and it shares your settings, recordings and statistics with a copy installed from this page.",
                  "Removing the Store copy keeps your settings, recordings and statistics. Start with Windows works in it too.",
                  "Updates come from the Store, not from the app's own update button.",
                  "Recording needs ffmpeg, a free program that is not part of the app. Install it once with: winget install Gyan.FFmpeg"])
            + "</div>"
            '<h2 style="margin-top:56px">Windows will warn you. Here is why, and the two clicks</h2>'
            '<p class="lead">The installer is not signed with a paid certificate, so Windows shows a blue “Windows protected your PC” box the first time. '
            "That box appears for any new program from a small developer.</p>"
            '<div class="warn"><div class="dialog"><b>Windows protected your PC</b><span>Microsoft Defender SmartScreen prevented an unrecognised app from starting.</span>'
            '<u>More info</u><div class="r"><span class="k">Don\'t run</span></div></div>'
            '<div class="dialog"><b>Windows protected your PC</b><span>App: TTHostKit-Setup.exe<br>Publisher: Unknown publisher</span>'
            '<div class="r"><span class="k hit">Run anyway</span><span class="k">Don\'t run</span></div></div></div>'
            '<p class="small">A drawing of the two steps, not a screenshot: click <b>More info</b>, then <b>Run anyway</b>.</p>'
            '<div class="note"><b>The app is in 26 languages.</b> It starts in the language of your PC if it has it, and you can change it at any time under '
            'Settings, General, Language, without a restart. The translations were made by machine and have not yet been read by native speakers. '
            'This website, the help pages and the installer are in English only. <a href="guide.html#language">More about languages →</a></div>'
            + mac_section() +
            '<div><div class="card">' + svg("lock") + "<h3>Check your download</h3>"
            f'<p>Every release lists a SHA-256 checksum for each file in <code>SHA256SUMS.txt</code> on the <a href="{REPO}/releases/latest">release page</a>. '
            "Run this in PowerShell in the folder you saved the installer to, and compare the result with that file:</p>"
            "<pre>Get-FileHash .\\TTHostKit-Setup.exe -Algorithm SHA256</pre>"
            "<p>From version 2.2.0 that list is signed with the project's own key, and the app checks the signature before it installs an update. "
            "The installer itself is not signed for Windows yet, which is why the blue box appears.</p>"
            '<p>How releases are built, and the plan to sign them, is in the <a href="code-signing-policy.html">code signing policy</a>.</p></div></div>')
    return inner("Free for Windows 10 and 11", f"Download {NAME}", "Two ways to install. Both end with the same app; pick the one you are comfortable with. On a Mac? <a href=\"#mac\">Go to the Mac beta</a>, installed with one line in Terminal.", body) + final()


def privacy() -> str:
    body = ('<div class="cols"><div class="card">' + svg("lock") + "<h3>What stays on your PC</h3>"
            + ul(["Recordings, saved chats, gifts, follower history and every number in Analytics.", "Your settings and notes.",
                  "Numbers you import from a TikTok Studio file. The file is read on your PC and sent nowhere.",
                  "If you choose to sign in to TikTok inside the app's browser, that sign-in is kept on your PC like in any browser. The app never sees or stores your password. Signing in is optional."])
            + '</div><div class="card">' + svg("eye") + "<h3>What it does not do</h3>"
            + ul(["No telemetry, analytics or crash reports are sent to anyone.", "No adverts.", "Nothing is posted to TikTok on your behalf.",
                  "This website has no trackers or cookies. Its only script is the search box on the help pages: it runs in your browser, loads nothing from other sites and sends nothing anywhere."]) + "</div></div>"
            '<div class="card" style="margin-top:16px">' + svg("layers") + "<h3>What the app connects to</h3>"
            + ul(["TikTok, to check the accounts you added, play and record lives, and read live chat. This is the same public information a viewer sees.",
                  "A signing service (Euler Stream) used by the open-source TikTokLive library to open the live chat connection. It receives the username of the live being connected to.",
                  "GitHub, to see whether a newer version exists and to download it. The Python package index (PyPI), when the app updates itself and once a day by default to keep the download tools current; both can be switched off in Settings. The Microsoft Store copy does neither: the Store updates it and its download tools.",
                  "ntfy.sh, only if you switch on phone notifications. Alerts then pass through that free service to your phone. It is off unless you turn it on.",
                  "Discord or Telegram, only if you set up alerts for a team with your own Discord webhook or Telegram bot. The text of each alert you ticked is sent "
                  "(the account, what happened and, for some alerts, a viewer's name or words from chat), with a link if the alert has one. No pictures and no files. "
                  "Everyone in that channel or chat can read it. It is off unless you set it up.",
                  "Your own PC only, for the OBS overlays, if you switch them on.",
                  "Your own network only, for the phone app, if you switch it on. Nothing in it goes to the internet."])
            + f'<p>The app is open source, so every claim here can be checked in <a href="{REPO}">the code</a>.</p></div>'
            '<div class="cols" style="margin-top:16px"><div class="card">' + svg("user") + "<h3>When other people help you</h3>"
            + ul(["The phone app is off until you switch it on, and answers only devices on your own network that hold a pairing key.",
                  "You can give each helper a link of their own, with full access or view only. View only limits what a person can change, not what they can see: "
                  "every paired person can read the saved lives, chat, gifts, supporters and analytics.",
                  "Handover notes on an account can be read by everyone paired. Notes about viewers stay on your PC unless you switch on sharing them; that is off by default. "
                  "A note shows the name of whoever wrote it.",
                  "You see each helper's name, when they last connected and the address on your network they used. Removing a person ends their link at once.",
                  "On your own network the phone app's connection is not encrypted, like a printer's. Use it on a network you trust."])
            + '<p><a href="phone.html#part-3-privacy-when-a-team-uses-it">Who can see what, and good practice for a team →</a></p>'
            + '</div><div class="card">' + svg("share") + "<h3>What leaves only when you send it</h3>"
            + ul(["A report of a live, a thank-you list or an exported list: files and text that name viewers and what they gave. The app sends them to nobody.",
                  "A recording sent to a paired phone on your network.",
                  "The file made by “Move to another PC”: an ordinary zip with no password, holding the database (other people's names, chat and gifts, your notes), "
                  "your settings and whatever you ticked. Your pairing key and the list of helpers are never in it, and alert keys only if you tick them. "
                  "Keep it private and delete it after the move."])
            + '</div></div>'
            '<div class="cols" style="margin-top:16px"><div class="card">' + svg("replay") + "<h3>When a viewer asks to be removed</h3>"
            + ul(["“Erase this person's data” deletes what the app saved about one person, for good: their chat lines and gifts, their place in guest lists and rankings, "
                  "their follower list entry, your note about them and their picture, from the database, its daily copies, the copies an import left behind and the chat logs.",
                  "It can keep them from being stored again. For that the app keeps a scrambled mark of their TikTok ID, not their name.",
                  "It does not change recordings, clips, screenshots or cards, files you exported, what other people typed about them, or anything already sent to someone else. "
                  "Delete those files yourself if they show the person."])
            + '</div><div class="card">' + svg("code") + "<h3>Updates are checked</h3>"
            + ul(["From version 2.2.0 each release's list of checksums is signed with the project's own key. The app refuses an update whose list is not signed with it, "
                  "then checks the download against the list.",
                  "The installer you download yourself is not signed for Windows yet. You can compare it with the published checksum by hand.",
                  "The checksum list of the Mac download is signed with the same key from 2.2.0. The Mac install line checks the checksum, not the signature."])
            + '<p><a href="code-signing-policy.html">How releases are built and signed →</a></p></div></div>'
            f'<div class="note"><b>Use it fairly.</b> {NAME} is meant for your own lives, for people who work on them with you, and for keeping the lives of people close to you. Recordings of other people belong to them, and so do their names and words in a saved chat: '
            "respect creators' rights and privacy, and your local law.</div>")
    return inner("Privacy", "Yours, on your PC", f"{NAME} runs on your PC and keeps what it saves there. There is no {NAME} account, no server of ours, and nothing that reports back to us.", body) + final()


# -- the help page, from docs/faq.md ----------------------------------------------------------
# Where the help's links to other documents go on the site (the documents themselves live in the repo).
DOC_LINKS = {"getting-started.md": "download.html", "troubleshooting.md": "troubleshooting.html", "phone.md": "phone.html", "updating.md": "help.html#15-updates",
             "user-guide.md": "guide.html", "settings.md": "settings.html", "../CHANGELOG.md": REPO + "/blob/main/CHANGELOG.md",
             "README.md": "help.html", "faq.md": "help.html", "code-signing-policy.md": "code-signing-policy.html",
             "translating.md": REPO + "/blob/main/docs/translating.md"}   # for translators: read on GitHub, not a page of the site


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
            target = DOC_LINKS[base]
            if frag and "#" not in target:
                target += "#" + frag
            href = target if target.startswith("http") else page_href(target)
        return f'<a href="{html.escape(href)}">{m.group(1)}</a>'
    return re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", link, t)


def markdown(text: str, ref: str = "") -> str:
    """The small part of Markdown the help uses: headings, paragraphs, lists, quotes, code blocks, bold, code and links.
    ref: the English text of a translated document, line for line; its headings give the anchors, so links to them still work."""
    ref_lines = ref.splitlines()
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
            anchor = slug(re.sub(r"^#{1,3} ", "", ref_lines[i]).strip()) if i < len(ref_lines) and re.match(r"#{1,3} ", ref_lines[i]) else slug(head)
            out.append(f"<h{n}>{inline(head)}</h{n}>" if n == 1 else f'<h{n} id="{anchor}">{inline(head)}</h{n}>')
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
        elif not ln.strip() or ln.strip() == "---":
            flush()
        elif ln.startswith("|"):                       # a table: a heading row, a ruler, then the rows
            flush()
            j = i
            while j < len(lines) and lines[j].startswith("|"):
                j += 1
            rows = [[c.strip() for c in r.strip().strip("|").split("|")] for r in lines[i:j]]
            body = rows[2:] if len(rows) > 1 and set("".join(rows[1])) <= set("-: ") else rows[1:]
            fix = ' class="fix"' if rows[0] and rows[0][0].strip() == "What you see" else ""   # problem, cause, fix: stacked on a phone
            out.append(f'<div class="tablewrap"><table{fix}><thead><tr>'  + "".join(f"<th>{inline(c)}</th>" for c in rows[0]) + "</tr></thead><tbody>"
                       + "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in body) + "</tbody></table></div>")
            i = j
            continue
        elif ln.startswith("!["):                      # a picture on its own line
            flush()
            m2 = re.match(r"!\[([^\]]*)\]\(images/([^)]+)\)", ln)
            if m2 and have(m2.group(2)):
                out.append(f'<figure class="frame">{pic(m2.group(2), m2.group(1))}</figure>')
        elif ln.startswith("<table"):                  # a block of pictures side by side
            flush()
            j = i
            while j < len(lines) and "</table>" not in lines[j]:
                j += 1
            found = re.findall(r'<img src="images/([^"]+)" alt="([^"]*)"', " ".join(lines[i:j + 1]))
            out.append('<div class="gallery">' + "".join(f'<figure class="frame">{pic(n, a)}</figure>' for n, a in found if have(n)) + "</div>")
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


INDEX: dict[str, list[dict]] = {}                # per language: what the search box can find on the other help pages
SEARCHED = {"faq.md", "user-guide.md", "settings.md", "phone.md", "troubleshooting.md"}


def text_of(fragment: str) -> str:
    return html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", fragment))).strip()


def contents(body: str) -> tuple[str, str]:
    """The page's own contents list, made from its headings: one tile per section, and under it every question.
    The list a document carries for GitHub's benefit is taken out, so the page does not show two."""
    body = re.sub(r'<h2 id="contents">.*?</h2>', "", body, count=1)
    body = re.sub(r'<(ol|ul) class="[a-z]+">\s*(?:<li><a href="#[^"]*">[^<]*</a></li>\s*)+</\1>', "", body)
    secs: list[tuple[str, str, list[tuple[str, str]]]] = []
    for n, anchor, inner_html in re.findall(r'<h([23]) id="([^"]*)">(.*?)</h\1>', body):
        title = text_of(inner_html)
        if n == "2":
            secs.append((anchor, title, []))
        elif secs:
            secs[-1][2].append((anchor, title))
    total = sum(len(qs) for _a, _t, qs in secs)
    if len(secs) + total < 3:
        return "", body
    e = html.escape
    if len(secs) < 3:
        # a page of a few long parts (the phone guide has two): a tile per part would say little, so the tiles are
        # the headings inside each part, under the part's own name
        groups = "".join(f'<h3><a href="#{e(a)}">{e(t)}</a></h3><div class="tiles">'
                         + "".join(f'<a href="#{e(qa)}"><b>{e(qt)}</b></a>' for qa, qt in qs) + "</div>" for a, t, qs in secs)
        return f'<div class="toc" id="top"><h2>On this page</h2>{groups}</div>', body
    tiles = "".join(f'<a href="#{e(a)}"><b>{e(re.sub(r"^[0-9]+[.] ", "", t))}</b>'
                    + (f'<span>{len(qs)} answer{"" if len(qs) == 1 else "s"}</span>' if len(qs) > 2 else "") + "</a>" for a, t, qs in secs)
    every = ""
    if total > 12:
        groups = "".join(f'<div><h4><a href="#{e(a)}">{e(t)}</a></h4>' + "".join(f'<a href="#{e(qa)}">{e(qt)}</a>' for qa, qt in qs) + "</div>"
                         for a, t, qs in secs if qs)
        every = f'<details><summary>Show all {total} questions</summary><div class="qs">{groups}</div></details>'
    return f'<div class="toc" id="top"><h2>On this page</h2><div class="tiles">{tiles}</div>{every}</div>', body


def index_page(file: str, label: str, body: str) -> None:
    """One entry per question, or per section that has none, for the search box on the other pages."""
    parts = re.split(r'(<h[23] id="[^"]*">.*?</h[23]>)', body)
    sec = ""
    for i in range(1, len(parts), 2):
        m = re.match(r'<h([23]) id="([^"]*)">(.*?)</h', parts[i])
        title, text = text_of(m.group(3)), text_of(parts[i + 1])
        if m.group(1) == "2":
            sec = title
            if not text:
                continue
        INDEX.setdefault(CUR, []).append({"p": file, "a": m.group(2), "t": title, "s": label, "x": f"{sec} {title} {text}".lower()})


def doc_page(name: str, eyebrow: str, heading: str, wide: bool = False, file: str = "") -> str:
    """One of the documents in docs/, as a page of the site."""
    en_md = (ROOT / "docs" / name).read_text(encoding="utf-8")
    DOC_MD[file] = en_md
    if CUR == "en":
        body = markdown(en_md)
    else:                                             # the translation, with the English headings' anchors
        body = markdown(doc_text(CUR, name), en_md)
    body = re.sub(r"<h1>.*?</h1>", "", body, count=1)
    body = body.replace("This page is generated from <code>tthostkit/settings_schema.py</code>.", "")
    search = ""
    if name in SEARCHED:
        toc, body = contents(body)
        index_page(file, heading, body)
        # hidden until the script shows it, so a browser without scripts sees no box that does nothing
        search = (f'<div class="docsearch" data-page="{html.escape(file)}" data-others="On other help pages" data-one="match on this page" '
                  'data-many="matches on this page" data-none="Nothing on this page for that. Try one plain word, such as record, phone or update." hidden>'
                  '<label for="q">Search the help</label>'
                  '<input id="q" type="search" placeholder="Type a word, such as record, phone or update" autocomplete="off" spellcheck="false">'
                  '<div class="status" aria-live="polite"></div><div class="others"></div></div>')
        up = '<p class="up"><a href="#top">↑ Back to the contents</a></p>' if toc else ""    # only where there is a list to go back to
        body = search + toc + body + up + '<script src="search.js" defer></script>'
    top = f'<section class="page"><div class="wrap"><span class="eyebrow">{html.escape(eyebrow)}</span><h1>{html.escape(heading)}</h1></div></section>'
    return top + f'<section><div class="wrap"><div class="doc{" wide" if wide else ""}">{body}</div></div></section>' + final()


def help_page() -> str:
    return doc_page("faq.md", "Help", "How do I…?", file="help.html")


DOCS = ["faq.md", "user-guide.md", "settings.md", "code-signing-policy.md", "phone.md", "troubleshooting.md"]
SIZES: dict[str, tuple[int, int]] = {}
MISSING: list[str] = []                           # pictures a document names that are not in docs/images yet: left out of the page


def images() -> None:
    (OUT / "img").mkdir(parents=True, exist_ok=True)
    own = set(EXTRA_IMAGES) | {f[5] for f in FEATURES}   # the pages written here: a missing one of these stops the build
    need = set(own)
    for doc in DOCS:                                 # every picture the documents show
        need |= set(re.findall(r"images/([a-z0-9_]+\.png)", (ROOT / "docs" / doc).read_text(encoding="utf-8")))
    MISSING.clear()
    for n in sorted(need):
        if n not in own and not (IMG / n).is_file():  # a document may name a screenshot before it is taken
            MISSING.append(n)
            print(f"WARNING: docs/images/{n} does not exist yet; the page is built without it")
            continue
        im = Image.open(IMG / n).convert("RGB")
        if im.width > 1500:
            im = im.resize((1500, round(im.height * 1500 / im.width)), Image.LANCZOS)
        out = n.replace(".png", ".webp")
        im.save(OUT / "img" / out, "WEBP", quality=84, method=6)
        SIZES[out] = im.size
    for code in LANGS[1:]:                            # the app's screenshots in each language, where scripts/make_screenshots_i18n.py took them
        for n in HOME_PICS:
            src = IMG / code / n
            if not src.is_file():
                continue
            (OUT / "img" / code).mkdir(parents=True, exist_ok=True)
            im = Image.open(src).convert("RGB")
            if im.width > 1500:
                im = im.resize((1500, round(im.height * 1500 / im.width)), Image.LANCZOS)
            out = n.replace(".png", ".webp")
            im.save(OUT / "img" / code / out, "WEBP", quality=84, method=6)
            SIZES[f"{code}/{out}"] = im.size
    icon = Image.open(ROOT / "assets" / "app_512.png").convert("RGBA").resize((128, 128), Image.LANCZOS)
    icon.save(OUT / "img" / "icon.png", optimize=True)
    ban = Image.open(ROOT / "docs" / "promo" / "tthostkit_banner.png").convert("RGB")   # 1600x640 -> the 1200x630 link-preview shape
    ban = ban.resize((round(ban.width * 630 / ban.height), 630), Image.LANCZOS).crop((0, 0, 1200, 630))
    ban.save(OUT / "img" / "preview.png", optimize=True)
    shutil.copy2(ROOT / "assets" / "ms-store-badge.svg", OUT / "img" / "ms-store-badge.svg")
    (OUT / "video").mkdir(exist_ok=True)                      # the promo film, made by scripts/make_video.py
    for f in sorted((ROOT / "docs" / "promo").glob("tthostkit_promo_*.*")):
        if f.suffix in (".mp4", ".jpg"):
            shutil.copy2(f, OUT / "video" / f.name)


# -- translations: the texts of a page, and the documents -------------------------------------------------------

_TEXT = re.compile(r">([^<>]+)<")                                                    # a text node
_ATTR = re.compile(r'( (?:alt|placeholder|data-others|data-one|data-many|data-none)=")([^"]*)(")')
_META = re.compile(r'(<meta (?:name|property)="(?:description|og:title|og:description)" content=")([^"]*)(")')


def _parts(markup: str) -> list[str]:
    """The markup in pieces: the code blocks (<pre>) are kept as they are, never translated; the rest is even-numbered."""
    return re.split(r"(<pre>.*?</pre>)", markup, flags=re.S)


def segments_of(markup: str) -> set[str]:
    """The English texts of a page that a translation has to supply: text nodes and the attributes a reader sees."""
    out: set[str] = set()
    for i, piece in enumerate(_parts(markup)):
        if i % 2:
            continue
        for m in _TEXT.finditer(piece):
            out.add(html.unescape(m.group(1)).strip())
        for m in list(_ATTR.finditer(piece)) + list(_META.finditer(piece)):
            out.add(html.unescape(m.group(2)).strip())
    return {t for t in out if re.search(r"[^\W\d_]", t)}


def translate_markup(markup: str) -> str:
    """The page with each English text replaced by the current language's translation, where it has one."""
    D = SEG.get(CUR)
    if not D:
        return markup

    def text(m: re.Match) -> str:
        raw = m.group(1)
        key = html.unescape(raw).strip()
        if key not in D:
            return m.group(0)
        lead, _, trail = re.match(r"(\s*)(.*?)(\s*)$", raw, re.S).groups()
        return ">" + lead + html.escape(D[key], quote=False) + trail + "<"

    def attr(m: re.Match) -> str:
        key = html.unescape(m.group(2)).strip()
        return m.group(1) + html.escape(D[key]) + m.group(3) if key in D else m.group(0)
    out = []
    for i, piece in enumerate(_parts(markup)):
        if i % 2:
            out.append(piece)
            continue
        piece = _TEXT.sub(text, piece)
        piece = _ATTR.sub(attr, piece)
        out.append(_META.sub(attr, piece))
    return "".join(out)


def page_segments(file: str, title: str, desc: str, html_text: str, md: str = "") -> set[str]:
    """The texts of one page that come from the page's own code, not from the shared chrome (menus, footer: STR) or
    from its Markdown (translated as a whole document)."""
    # the download-count sentence is built per language (dl_line), so its pieces are not the page's own text
    chrome = segments_of(page(file, "", "", "")) | segments_of(dl_line())
    from_md = segments_of(markdown(md)) if md else set()
    return segments_of(html_text) - chrome - from_md


def line_kind(ln: str) -> str:
    if not ln.strip():
        return "blank"
    if ln.startswith("```"):
        return "fence"
    m = re.match(r"(#{1,3}) ", ln)
    if m:
        return "h" + str(len(m.group(1)))
    if ln.startswith("- "):
        return "ul"
    if re.match(r"\d+\. ", ln):
        return "ol"
    if ln.startswith("> "):
        return "quote"
    if ln.startswith("|"):
        return "table"
    if ln.startswith("!["):
        return "img"
    if ln.startswith("<"):
        return "html"
    if ln.strip() == "---":
        return "rule"
    return "p"


_DOC_CHECKED: set[tuple[str, str]] = set()


def doc_ok(lang: str, name: str) -> bool:
    """True when the language's translation of a document exists and has the English one's structure, line for line
    (the same headings, lists, tables, pictures and code blocks in the same places), so its anchors can be taken from it."""
    path = DOCS_DIR / lang / name
    if not path.is_file():
        return False
    en_lines = (ROOT / "docs" / name).read_text(encoding="utf-8").splitlines()
    tr_lines = path.read_text(encoding="utf-8").splitlines()
    ok = len(en_lines) == len(tr_lines)
    in_code = False
    for a, b in zip(en_lines if ok else [], tr_lines):
        ka = "fence" if a.startswith("```") else ("code" if in_code else line_kind(a))
        kb = "fence" if b.startswith("```") else ("code" if in_code else line_kind(b))
        if ka != kb:
            ok = False
            break
        if a.startswith("```"):
            in_code = not in_code
    if not ok and (lang, name) not in _DOC_CHECKED:
        print(f"WARNING: {lang}/{name} does not match the English line for line; not used")
    _DOC_CHECKED.add((lang, name))
    return ok


def doc_text(lang: str, name: str) -> str:
    return (DOCS_DIR / lang / name).read_text(encoding="utf-8")


def page_specs() -> list[tuple[str, str, str, object]]:
    """The pages of the language being built (CUR): file, title, description and a function that makes the body."""
    if CUR == "en":
        idx_t = f"{NAME}: record any TikTok live without logging in, replay and analyse it (free, Windows)"
        idx_d = (f"{NAME} is a free Windows app that records any public TikTok live without logging in, replays it with chat and gifts, and gives hosts "
                 "top gifters, analytics, share cards and OBS overlays.")
    else:
        idx_t, idx_d = STR[CUR]["meta_title"], STR[CUR]["meta_desc"]
    specs = [("index.html", idx_t, idx_d, home),
             ("download.html", f"Download {NAME} for Windows", f"Download {NAME} free for Windows 10 and 11: a double-click installer or one line in PowerShell, with checksums.", download),
             ("help.html", f"How do I…? Every {NAME} task, answered", f"Short answers for {NAME}: setting up, alerts, recording, replay, gifters, analytics, clips, storage and fixing problems.", help_page),
             ("guide.html", f"{NAME} user guide: every page of the app", f"A tour of {NAME}: dashboard, live viewer, replay, accounts, analytics, search, capture and share, settings and clean-up.",
              lambda: doc_page("user-guide.md", "User guide", "Every page of the app", wide=True, file="guide.html")),
             ("phone.html", f"{NAME} on your phone: alerts and the phone app, with pairing and fixes",
              f"Get {NAME} alerts on your phone and open the app in your phone's browser: pairing step by step, what each can do, and what to do when it does not work.",
              lambda: doc_page("phone.md", "On your phone", "Phone alerts and the phone app", wide=True, file="phone.html")),
             ("troubleshooting.html", f"{NAME} troubleshooting: what you see, why, and what to do",
              f"Fixes for {NAME}, grouped by where the problem is: installing, TikTok, alerts, phone, recording, replay, storage, updating and Mac.",
              lambda: doc_page("troubleshooting.md", "Help", "Troubleshooting", wide=True, file="troubleshooting.html")),
             ("settings.html", f"Every {NAME} setting, explained", f"The full list of {NAME} settings with their defaults and what each one does.",
              lambda: doc_page("settings.md", "Reference", "Every setting, explained", wide=True, file="settings.html")),
             ("code-signing-policy.html", f"Code signing policy | {NAME}", f"How {NAME} releases are built and signed, who approves them, and the privacy policy.",
              lambda: doc_page("code-signing-policy.md", "Trust", "Code signing policy", file="code-signing-policy.html")),
             ("privacy.html", f"Privacy: what {NAME} keeps and what it connects to", f"{NAME} keeps your recordings and data on your own PC. No account, no telemetry. Exactly what it connects to.", privacy)]
    specs += [(f[0], f"{f[1]} | {NAME}", f[2], (lambda f=f: feature(f))) for f in FEATURES]
    return specs


def main() -> None:
    global DL, CUR
    import sys
    sys.path.insert(0, str(ROOT / "scripts"))
    from download_count import downloads
    DL = downloads()
    if OUT.exists():
        shutil.rmtree(OUT, ignore_errors=True)  # a synced folder can hold on to an emptied directory for a moment
    images()
    (OUT / "style.css").write_text(CSS.strip() + "\n", encoding="utf-8")
    # 1. English: every page, and the texts the other languages have to translate
    CUR = "en"
    en_pages: list[tuple[str, str, str]] = []
    for file, title, desc, body in page_specs():
        html_en = page(file, title, desc, body())
        (OUT / file).write_text(html_en, encoding="utf-8")
        en_pages.append((file, title, desc))
        if file != "index.html":
            SEG_FILE[file] = page_segments(file, title, desc, html_en, DOC_MD.get(file, ""))
    texts = sorted(set().union(*SEG_FILE.values()))
    (I18N / "page-segments-en.json").write_text(json.dumps(texts, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    # 2. the pages each language has: the front page always; the others once every text on them is translated
    for lang in LANGS[1:]:
        TRANSLATED[lang] = {"index.html"} | {f for f, segs in SEG_FILE.items()
                                            if lang in SEG and segs <= set(SEG[lang]) and (f not in DOC_OF or doc_ok(lang, DOC_OF[f]))}
    # 3. the other languages
    written = len(en_pages)
    for lang in LANGS[1:]:
        CUR = lang
        (OUT / lang).mkdir(exist_ok=True)
        for file, title, desc, body in page_specs():
            if file not in TRANSLATED[lang]:
                continue
            (OUT / lang / file).write_text(translate_markup(page(file, title, desc, body())), encoding="utf-8")
            written += 1
    CUR = "en"
    day = time.strftime("%Y-%m-%d")
    alts = "".join(f'<xhtml:link rel="alternate" hreflang="{HREF.get(c, c)}" href="{BASE + (c + "/" if c != "en" else "")}"/>' for c in LANGS)
    alts += f'<xhtml:link rel="alternate" hreflang="x-default" href="{BASE}"/>'
    urls = "".join(f"<url><loc>{BASE}{'' if f == 'index.html' else f}</loc><lastmod>{day}</lastmod>{alts if f == 'index.html' else ''}</url>\n"
                   for f, *_ in en_pages)
    urls += "".join(f"<url><loc>{BASE}{c}/</loc><lastmod>{day}</lastmod>{alts}</url>\n" for c in LANGS[1:])
    urls += "".join(f"<url><loc>{BASE}{c}/{f}</loc><lastmod>{day}</lastmod></url>\n"
                    for c in LANGS[1:] for f in sorted(TRANSLATED[c]) if f != "index.html")
    if MISSING:
        print(f"WARNING: {len(MISSING)} picture(s) named in the documents are missing: " + ", ".join(MISSING))
    (OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' + urls + "</urlset>\n", encoding="utf-8")
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {BASE}sitemap.xml\n", encoding="utf-8")
    (OUT / ".nojekyll").write_text("", encoding="utf-8")
    # the search box of the help pages: one script of our own, and the list of answers it looks through, per language
    shutil.copy2(ROOT / "scripts" / "site_search.js", OUT / "search.js")
    for lang in LANGS:
        if INDEX.get(lang):
            folder = OUT / ("" if lang == "en" else lang)
            (folder / "search.json").write_text(json.dumps(INDEX[lang], ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
            if folder != OUT:   # the language's pages load search.js from their own folder
                shutil.copy2(ROOT / "scripts" / "site_search.js", folder / "search.js")
    # Google Search Console checks this file to confirm who owns the site; it must stay at the top level
    (OUT / GOOGLE_VERIFY).write_text(f"google-site-verification: {GOOGLE_VERIFY}", encoding="utf-8")
    total = sum(p.stat().st_size for p in OUT.rglob("*") if p.is_file())
    print(f"site/: {written} pages in {len(LANGS)} languages, {total / 1024:,.0f} KB in all")


if __name__ == "__main__":
    main()
