"""Reading a file of analytics that the account's owner downloaded from TikTok Studio. No Qt here.

The app never signs in to TikTok. The owner downloads their own numbers there (a CSV or XLSX file),
picks the file here, checks a preview of what was recognised, and only then is anything stored.

No sample of TikTok's files was available when this was written, so nothing here assumes one exact
layout. The reader looks for a row of column names, finds the date column and the columns it knows by
comparing names with the ALIASES table below (plain data: add a name there to teach it a new one), and
hands everything it did not recognise back to the person to map by hand or leave out.

The file is treated as untrusted:
  * nothing over MAX_BYTES is opened, and no more than MAX_ROWS rows or MAX_COLS columns are read;
  * a formula is never worked out: a cell is text, and text that is not a plain number is not a number;
  * an XLSX file is a zip of XML: it may hold at most MAX_ENTRIES files that unpack to at most
    MAX_UNZIPPED bytes, nothing is unpacked to disk, and each part is read with a hard stop;
  * the XML is read with expat with every DTD, entity declaration and external entity refused.
"""
from __future__ import annotations

import csv
import datetime as dt
import io
import re
import time
import unicodedata
import zipfile
from dataclasses import dataclass, field
from pathlib import Path
from xml.parsers import expat

from .views import Chart, Tile, View
from . import i18n
from .i18n import tr, ntr, N_

MAX_BYTES = 20 * 1024 * 1024        # the biggest file that is opened
MAX_ROWS = 20000                    # rows read from it
MAX_COLS = 200                      # columns read from each row
MAX_CELL = 400                      # characters kept of one cell
MAX_ENTRIES = 2000                  # files inside an XLSX
MAX_UNZIPPED = 120 * 1024 * 1024    # what an XLSX may say it unpacks to, in all
MAX_PART = 60 * 1024 * 1024         # what is read of one part of it, whatever it says
MAX_STRINGS = 400000                # shared strings of an XLSX
HEADER_SEARCH = 40                  # the row of column names is looked for in this many first rows
FIRST_YEAR = 2016                   # a date before this is not believed

# -- what the app knows by name (data: extend freely) ---------------------------------------------------
# metric key -> (label shown, [names a column may have]). Names are compared without case, accents or
# punctuation. English first; the other languages are best guesses and were not checked against real files.
ALIASES: dict[str, tuple[str, list[str]]] = {
    "video_views": (N_("Video views"), ["video views", "views", "post views", "total views", "total video views",
                                    "visualizaciones de videos", "visualizaciones de video", "visualizacoes de video", "vues de videos",
                                    "vues des videos", "videoaufrufe", "tayangan video", "visualizzazioni video", "video goruntulemeleri"]),
    "profile_views": (N_("Profile views"), ["profile views", "visualizaciones del perfil", "visualizacoes do perfil", "vues du profil",
                                        "profilaufrufe", "tayangan profil", "visualizzazioni del profilo", "profil goruntulemeleri"]),
    "likes": (N_("Likes"), ["likes", "total likes", "me gusta", "curtidas", "j aime", "gefallt mir", "suka", "mi piace", "begeniler"]),
    "comments": (N_("Comments"), ["comments", "total comments", "comentarios", "commentaires", "kommentare", "komentar", "commenti", "yorumlar"]),
    "shares": (N_("Shares"), ["shares", "total shares", "compartidos", "veces compartido", "compartilhamentos", "partages", "geteilt",
                          "dibagikan", "condivisioni", "paylasimlar"]),
    "followers": (N_("Followers (total)"), ["followers", "total followers", "follower count", "seguidores", "total de seguidores", "abonnes",
                                        "follower", "pengikut", "takipciler"]),
    "net_followers": (N_("Followers, change in the day"), ["net followers", "net new followers", "follower change", "followers change",
                                                       "difference in followers from previous day", "net follower growth"]),
    "new_followers": (N_("New followers"), ["new followers", "followers gained", "nuevos seguidores", "novos seguidores", "nouveaux abonnes",
                                        "neue follower", "pengikut baru", "nuovi follower", "yeni takipciler"]),
    "lost_followers": (N_("Lost followers"), ["lost followers", "unfollows", "followers lost"]),
    "reached": (N_("Reached audience"), ["reached audience", "reach", "unique viewers", "viewers", "total viewers", "audiencia alcanzada",
                                     "publico alcancado", "audience touchee", "erreichtes publikum"]),
    "engaged": (N_("Engaged audience"), ["engaged audience", "engagement"]),
    "live_views": (N_("LIVE views"), ["live views", "live video views", "views live", "live viewers"]),
    "live_diamonds": (N_("Diamonds (LIVE)"), ["diamonds", "live diamonds", "diamonds earned", "diamantes", "diamants", "diamanten", "berlian"]),
    "live_duration": (N_("Time LIVE"), ["live duration", "duration", "total live duration", "time live", "live time", "duracion live"]),
    "live_new_followers": (N_("New followers from LIVE"), ["live new followers", "new followers live", "new followers from live"]),
    "live_gifters": (N_("Gifters (LIVE)"), ["gifters", "live gifters", "gift givers"]),
    "rewards": (N_("Estimated rewards"), ["estimated rewards", "rewards", "estimated earnings", "earnings"]),
}
DATE_ALIASES = ["date", "day", "time", "fecha", "data", "datum", "tanggal", "tarih", "giorno", "jour", "dia", "日期", "日付", "날짜"]
MONTHS = {  # month names and their usual short forms, without accents
    1: "january jan enero ene janeiro janvier janv januar januari gennaio gen ocak oca",
    2: "february feb febrero fevereiro fev fevrier fevr februar februari febbraio subat sub",
    3: "march mar marzo marco mars marz maerz maret mart",
    4: "april apr abril abr avril avr aprile nisan nis",
    5: "may mayo maio mai mei maggio mag mayis",
    6: "june jun junio junho juin juni giugno giu haziran haz",
    7: "july jul julio julho juillet juil juli luglio lug temmuz tem",
    8: "august aug agosto ago aout agustus agu agustos",
    9: "september sep sept septiembre setiembre setembro set septembre settembre eylul eyl",
    10: "october oct octubre outubro out octobre oktober okt ottobre ott ekim eki",
    11: "november nov noviembre novembro novembre kasim kas",
    12: "december dec diciembre dic dezembro dez decembre dezember desember des dicembre aralik ara",
}
_MONTH_OF = {w: m for m, words in MONTHS.items() for w in words.split()}
SKIP, DATE = "", "date"


class StudioError(Exception):
    """The file cannot be read, said in words for the person who picked it."""


def norm(s) -> str:
    """A column name as it is compared: no case, no accents, no punctuation, single spaces."""
    s = unicodedata.normalize("NFKD", str(s or "")).casefold()
    s = "".join(ch for ch in s if not unicodedata.combining(ch))
    return " ".join(re.sub(r"[^\w]+|_", " ", s, flags=re.UNICODE).split())


_BY_NAME: dict[str, str] = {}


def role_of(header: str) -> str:
    """'date', a key of ALIASES, or '' for a column name the app does not know."""
    if not _BY_NAME:
        for key, (_label, names) in ALIASES.items():
            for n in names:
                _BY_NAME.setdefault(norm(n), key)
        for n in DATE_ALIASES:
            _BY_NAME.setdefault(norm(n), DATE)
    return _BY_NAME.get(norm(header), SKIP)


def label_of(role: str) -> str:
    if role == DATE:
        return tr("Date")
    if role.startswith("x:"):
        return role[2:]
    return tr(ALIASES[role][0]) if role in ALIASES else ""


def custom_role(header: str) -> str:
    """The role that keeps a column under its own name."""
    name = " ".join(str(header or "").split())[:60]
    return "x:" + name if name else SKIP


# -- cells ----------------------------------------------------------------------------------------------
_NUM = re.compile(r"^[+-]?(\d+([.,]\d+)*|[.,]\d+)$")
_CLOCK = re.compile(r"^(\d{1,4}):([0-5]?\d)(?::([0-5]?\d))?$")
_SUFFIX = {"k": 1e3, "m": 1e6, "b": 1e9}


def parse_number(text, dots_group: bool = False) -> float | None:
    """A cell as a number, or None when it is not plainly one. Reads 1,234 and 1.234,5 and 12.5K and 45%
    and 1:02:03 (as seconds). Never works anything out: '=1+1' is not a number.
    dots_group: read 1.200 as one thousand two hundred (see dots_group), not as one and a fifth."""
    s = str(text if text is not None else "").replace(" ", " ").replace(" ", " ").strip()
    if not s or s in ("-", "–", "—", "--", "n/a", "N/A", "NA", "null", "None"):
        return None
    m = _CLOCK.match(s)
    if m:
        a, b, c = int(m.group(1)), int(m.group(2)), m.group(3)
        return float(a * 3600 + b * 60 + int(c)) if c is not None else float(a * 60 + b)
    s = s.replace(" ", "").replace("'", "")
    if s.endswith("%"):
        s = s[:-1]
    mult = 1.0
    if s[-1:].lower() in _SUFFIX and len(s) > 1:
        mult, s = _SUFFIX[s[-1].lower()], s[:-1]
    if not _NUM.match(s):
        return None
    if "," in s and "." in s:
        dec = "," if s.rfind(",") > s.rfind(".") else "."
        s = s.replace("." if dec == "," else ",", "").replace(dec, ".")
    elif "," in s:
        s = s.replace(",", "") if re.match(r"^[+-]?\d{1,3}(,\d{3})+$", s) else s.replace(",", ".")
    elif re.match(r"^[+-]?\d{1,3}(\.\d{3}){2,}$", s) or (dots_group and _GROUPED.match(s)):
        s = s.replace(".", "")
    try:
        v = float(s) * mult
    except ValueError:
        return None
    return v if abs(v) < 1e15 else None


_GROUPED = re.compile(r"^[+-]?[1-9]\d{0,2}(\.\d{3})+$")


def dots_group(cells: list[str]) -> bool:
    """Whether the dots in a column of numbers separate thousands (1.200 = 1200), as many countries write them.
    Yes when every cell that has a dot is written that way and none has a comma before a dot; a column with a
    cell like 3.5 or 0.125 is read with the dot as the decimal point."""
    dotted = [c.strip() for c in cells if "." in str(c)]
    return bool(dotted) and all(_GROUPED.match(c.replace(" ", "")) for c in dotted)


def _ymd(y: int, m: int, d: int, today: dt.date) -> str | None:
    try:
        day = dt.date(y, m, d)
    except ValueError:
        return None
    return day.isoformat() if FIRST_YEAR <= y and day <= today + dt.timedelta(days=2) else None


def _no_year(m: int, d: int, today: dt.date) -> str | None:
    """A date written without its year: the latest such day that is not in the future."""
    for y in (today.year, today.year - 1, today.year - 2, today.year - 3, today.year - 4):
        got = _ymd(y, m, d, today)
        if got:
            return got
    return None


_ISO = re.compile(r"^(\d{4})[-/.](\d{1,2})[-/.](\d{1,2})(?:\D.*)?$")
_TWO = re.compile(r"^(\d{1,2})[-/.](\d{1,2})[-/.](\d{4}|\d{2})(?:\D.*)?$")
_CJK = re.compile(r"^(?:(\d{4})\s*年\s*)?(\d{1,2})\s*月\s*(\d{1,2})\s*日?")


def parse_day(text, order: str = "dmy", today: dt.date | None = None) -> str | None:
    """A cell as a day, 'YYYY-MM-DD', or None. order: how 03/04/2026 is read, 'dmy' or 'mdy'.
    Reads 2026-11-03, 03/11/2026, 20261103, 'Nov 3, 2026', '3 November 2026', 'November 3' (no year: the latest
    such day not in the future), 2026年11月3日, and the day number a spreadsheet keeps for a date."""
    today = today or dt.date.today()
    s = " ".join(str(text if text is not None else "").replace(" ", " ").split())
    if not s:
        return None
    m = _ISO.match(s)
    if m:
        return _ymd(int(m.group(1)), int(m.group(2)), int(m.group(3)), today)
    m = _TWO.match(s)
    if m:
        a, b, y = int(m.group(1)), int(m.group(2)), int(m.group(3))
        y += 2000 if y < 100 else 0
        return _ymd(y, a, b, today) if order == "mdy" else _ymd(y, b, a, today)
    m = _CJK.match(s)
    if m:
        mo, d = int(m.group(2)), int(m.group(3))
        return _ymd(int(m.group(1)), mo, d, today) if m.group(1) else _no_year(mo, d, today)
    if re.fullmatch(r"\d{8}", s):
        return _ymd(int(s[:4]), int(s[4:6]), int(s[6:]), today)
    if re.fullmatch(r"\d{5}(\.\d+)?", s):  # a spreadsheet's day number (1 = 1 January 1900)
        n = int(float(s))
        if 30000 <= n <= 80000:
            day = dt.date(1899, 12, 30) + dt.timedelta(days=n)
            return _ymd(day.year, day.month, day.day, today)
        return None
    month = next((_MONTH_OF[w] for w in norm(s).split() if w in _MONTH_OF), None)
    if month is None:
        return None
    nums = [int(x) for x in re.findall(r"\d+", s)]
    year = next((n for n in nums if 1900 < n < 2200), None)
    day = next((n for n in nums if 1 <= n <= 31 and n != year), None)
    if day is None:
        return None
    return _ymd(year, month, day, today) if year else _no_year(month, day, today)


def guess_order(cells: list[str]) -> tuple[str, bool]:
    """(how dates like 03/04/2026 in this column are written, whether that is certain).
    A first number over 12 means day first, a second over 12 month first. When neither shows, the order that
    makes more rows follow each other by one day is taken; when that does not settle it either, the answer is
    day first and not certain, and the person is asked."""
    pairs = [(int(m.group(1)), int(m.group(2)), int(m.group(3))) for m in (_TWO.match(" ".join(str(c).split())) for c in cells) if m]
    if not pairs:
        return "dmy", True
    if any(a > 12 for a, _b, _y in pairs):
        return "dmy", True
    if any(b > 12 for _a, b, _y in pairs):
        return "mdy", True

    def steps(order: str) -> int:
        days = []
        for a, b, y in pairs:
            y += 2000 if y < 100 else 0
            try:
                days.append(dt.date(y, a, b) if order == "mdy" else dt.date(y, b, a))
            except ValueError:
                days.append(None)
        return sum(1 for x, z in zip(days, days[1:]) if x and z and abs((z - x).days) == 1)

    d, m = steps("dmy"), steps("mdy")
    if d != m:
        return ("dmy" if d > m else "mdy"), True
    return "dmy", False


# -- reading the file into rows of text -------------------------------------------------------------------
def kind_of(head: bytes) -> str:
    """'xlsx', 'xls' (the old Excel format, not read) or 'csv', from the first bytes of the file."""
    if head[:4] == b"PK\x03\x04":
        return "xlsx"
    if head[:8] == b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1":
        return "xls"
    return "csv"


def _decode(data: bytes) -> tuple[str, str]:
    if data[:3] == b"\xef\xbb\xbf":
        return data[3:].decode("utf-8", "replace"), "UTF-8"
    if data[:2] in (b"\xff\xfe", b"\xfe\xff"):
        return data.decode("utf-16", "replace"), "UTF-16"
    sample = data[:4000]
    if sample and sample.count(b"\x00") > len(sample) // 4:   # every other byte is nothing: UTF-16 without its mark
        enc = "utf-16-le" if sample[1:2] == b"\x00" else "utf-16-be"
        return data.decode(enc, "replace"), "UTF-16"
    try:
        return data.decode("utf-8"), "UTF-8"
    except UnicodeDecodeError:
        return data.decode("cp1252", "replace"), "Windows-1252"


def _delimiter(text: str) -> str:
    lines = [ln for ln in text.splitlines()[:60] if ln.strip()]
    best, score = ",", (0, 0)
    for d in (",", ";", "\t", "|"):
        try:
            widths = [len(r) for r in csv.reader(lines, delimiter=d)]
        except csv.Error:
            continue
        many = [w for w in widths if w > 1]
        if not many:
            continue
        usual = max(set(many), key=many.count)
        s = (many.count(usual), usual)   # the most rows of one same width, then the wider
        if s > score:
            best, score = d, s
    return best


def _trim(rows: list[list[str]]) -> list[list[str]]:
    out = [[" ".join(str(c).split())[:MAX_CELL] for c in r[:MAX_COLS]] for r in rows]
    for r in out:
        while r and not r[-1]:
            r.pop()
    return [r for r in out if r]


def read_csv(data: bytes) -> tuple[list[list[str]], str, bool]:
    """(rows of text, how the file was read, whether rows were left out because there were too many)."""
    text, enc = _decode(data)
    text = text.replace("\x00", "")
    first = text.split("\n", 1)[0].strip()
    delim = ""
    if first.lower().startswith("sep=") and len(first) == 5:   # the line Excel writes to name the separator
        delim, text = first[4], text.split("\n", 1)[1] if "\n" in text else ""
    delim = delim or _delimiter(text)
    old = csv.field_size_limit()
    csv.field_size_limit(1024 * 1024)
    rows: list[list[str]] = []
    cut = False
    try:
        for r in csv.reader(io.StringIO(text, newline=""), delimiter=delim):
            if len(rows) >= MAX_ROWS:
                cut = True
                break
            rows.append(r)
    except csv.Error as e:
        if not rows:
            raise StudioError(tr("This file could not be read as a table ({error}).", error=str(e))) from e
        cut = True
    finally:
        csv.field_size_limit(old)
    names = {",": "commas", ";": "semicolons", "\t": "tabs", "|": "bars"}
    return _trim(rows), f"CSV, {enc}, separated by {names.get(delim, delim)}", cut


class _Refused(Exception):
    pass


class _Enough(Exception):
    pass


def _refuse(*_a) -> None:
    raise _Refused()


def _parser(start, end, chars):
    """An expat parser that refuses every DTD and entity: an XLSX never needs one, and they are how a hostile
    XML file reads other files or grows without end."""
    p = expat.ParserCreate(namespace_separator=" ")
    p.buffer_text = True
    p.StartDoctypeDeclHandler = _refuse
    p.EntityDeclHandler = _refuse
    p.UnparsedEntityDeclHandler = _refuse
    p.ExternalEntityRefHandler = _refuse
    p.SetParamEntityParsing(expat.XML_PARAM_ENTITY_PARSING_NEVER)
    p.StartElementHandler, p.EndElementHandler, p.CharacterDataHandler = start, end, chars
    return p


def _feed(z: zipfile.ZipFile, name: str, start, end, chars) -> None:
    p = _parser(start, end, chars)
    read = 0
    try:
        with z.open(name) as f:
            while True:
                chunk = f.read(65536)
                if not chunk:
                    break
                read += len(chunk)
                if read > MAX_PART:
                    raise StudioError(tr("This file unpacks to far more than a spreadsheet of daily numbers would. It was not read."))
                p.Parse(chunk, False)
        p.Parse(b"", True)
    except _Enough:
        return
    except _Refused:
        raise StudioError(tr("This file holds instructions that a spreadsheet of numbers has no need for. It was not read.")) from None
    except expat.ExpatError as e:
        raise StudioError(tr("This spreadsheet is damaged and could not be read ({error}).", error=str(e))) from e
    except (zipfile.BadZipFile, OSError, RuntimeError, NotImplementedError, EOFError, ValueError) as e:
        raise StudioError(tr("This spreadsheet could not be unpacked ({error}).", error=type(e).__name__)) from e


def _local(name: str) -> str:
    return name.rsplit(" ", 1)[-1]


def _col(ref: str) -> int:
    n = 0
    for ch in ref:
        if "A" <= ch <= "Z":
            n = n * 26 + ord(ch) - 64
        elif "a" <= ch <= "z":
            n = n * 26 + ord(ch) - 96
        else:
            break
    return n - 1


def _first_sheet(z: zipfile.ZipFile, names: set[str]) -> tuple[str, str]:
    """(path inside the zip of the first sheet, its name)."""
    found: list[tuple[str, str]] = []
    rels: dict[str, str] = {}

    def wb_start(name, attrs):
        if _local(name) == "sheet":
            rid = next((v for k, v in attrs.items() if _local(k) == "id" and " " in k), "")
            found.append((rid, str(attrs.get("name") or "")))

    def rel_start(name, attrs):
        if _local(name) == "Relationship":
            rels[str(attrs.get("Id") or "")] = str(attrs.get("Target") or "")

    if "xl/workbook.xml" in names:
        _feed(z, "xl/workbook.xml", wb_start, lambda _n: None, lambda _t: None)
    if found and "xl/_rels/workbook.xml.rels" in names:
        _feed(z, "xl/_rels/workbook.xml.rels", rel_start, lambda _n: None, lambda _t: None)
        target = rels.get(found[0][0], "")
        path = target.lstrip("/") if target.startswith("/") else "xl/" + target
        if target and path in names:
            return path, found[0][1]
    sheets = sorted(n for n in names if re.fullmatch(r"xl/worksheets/[^/]+\.xml", n))
    if "xl/worksheets/sheet1.xml" in sheets:
        return "xl/worksheets/sheet1.xml", found[0][1] if found else ""
    if sheets:
        return sheets[0], ""
    raise StudioError(tr("This file is not a spreadsheet the app can read: no sheet was found in it."))


def read_xlsx(path: str | Path) -> tuple[list[list[str]], str, bool]:
    """(rows of text of the first sheet, how the file was read, whether rows were left out)."""
    try:
        z = zipfile.ZipFile(path)
    except (zipfile.BadZipFile, OSError) as e:
        raise StudioError(tr("This file says it is a spreadsheet but could not be opened as one.")) from e
    with z:
        infos = z.infolist()
        if len(infos) > MAX_ENTRIES or sum(i.file_size for i in infos) > MAX_UNZIPPED:
            raise StudioError(tr("This file unpacks to far more than a spreadsheet of daily numbers would. It was not read."))
        if any(i.flag_bits & 1 for i in infos):
            raise StudioError(tr("This spreadsheet is protected with a password. Save a copy without one and pick that."))
        names = {i.filename for i in infos}
        strings: list[str] = []
        st = {"in": False, "t": False, "skip": 0, "buf": []}

        def s_start(name, _attrs):
            n = _local(name)
            if n == "si":
                st["in"], st["buf"] = True, []
            elif n == "rPh":
                st["skip"] += 1
            elif n == "t" and st["in"] and not st["skip"]:
                st["t"] = True

        def s_end(name):
            n = _local(name)
            if n == "si":
                strings.append("".join(st["buf"])[:MAX_CELL * 4])
                st["in"] = False
                if len(strings) > MAX_STRINGS:
                    raise StudioError(tr("This spreadsheet holds far more text than daily numbers would. It was not read."))
            elif n == "rPh":
                st["skip"] -= 1
            elif n == "t":
                st["t"] = False

        def s_chars(text):
            if st["t"] and sum(map(len, st["buf"])) < MAX_CELL * 4:
                st["buf"].append(text)

        if "xl/sharedStrings.xml" in names:
            _feed(z, "xl/sharedStrings.xml", s_start, s_end, s_chars)
        sheet, title = _first_sheet(z, names)
        rows: list[list[str]] = []
        cur = {"row": None, "col": -1, "type": "", "take": False, "buf": [], "cut": False}

        def start(name, attrs):
            n = _local(name)
            if n == "row":
                if len(rows) >= MAX_ROWS:
                    cur["cut"] = True
                    raise _Enough()
                cur["row"], cur["col"] = [], -1
            elif n == "c" and cur["row"] is not None:
                ref = str(attrs.get("r") or "")
                cur["col"] = _col(ref) if ref else cur["col"] + 1
                cur["type"], cur["buf"] = str(attrs.get("t") or ""), []
            elif n in ("v", "t") and cur["row"] is not None:   # never "f": a formula is not read, let alone worked out
                cur["take"] = True

        def end(name):
            n = _local(name)
            if n in ("v", "t"):
                cur["take"] = False
            elif n == "c" and cur["row"] is not None:
                raw = "".join(cur["buf"])
                if cur["type"] == "s":
                    try:
                        raw = strings[int(raw)]
                    except (ValueError, IndexError):
                        raw = ""
                elif cur["type"] == "e":
                    raw = ""
                i = cur["col"]
                if 0 <= i < MAX_COLS:
                    row = cur["row"]
                    row.extend([""] * (i + 1 - len(row)))
                    row[i] = raw
            elif n == "row" and cur["row"] is not None:
                rows.append(cur["row"])
                cur["row"] = None

        def chars(text):
            if cur["take"] and sum(map(len, cur["buf"])) < MAX_CELL * 4:
                cur["buf"].append(text)

        _feed(z, sheet, start, end, chars)
    return _trim(rows), "XLSX" + (f", sheet “{title[:40]}”" if title else ", first sheet"), bool(cur["cut"])


def read_table(path: str | Path) -> tuple[list[list[str]], str, bool]:
    """The file as rows of text: (rows, how it was read, whether rows were left out). Raises StudioError."""
    p = Path(path)
    try:
        size = p.stat().st_size
    except OSError as e:
        raise StudioError(tr("This file could not be opened.")) from e
    if size > MAX_BYTES:
        raise StudioError(tr("This file is {size} MB. Files over {limit} MB are not opened: "
                             "an export of daily numbers is far smaller.", size=f"{size / 1e6:.0f}", limit=MAX_BYTES // (1024 * 1024)))
    if size == 0:
        raise StudioError(tr("This file is empty."))
    try:
        with open(p, "rb") as f:
            data = f.read(MAX_BYTES + 1)
    except OSError as e:
        raise StudioError(tr("This file could not be opened.")) from e
    kind = kind_of(data[:8])
    if kind == "xls":
        raise StudioError(tr("This is the old Excel format (.xls), which the app does not read. Download the file as CSV or XLSX, "
                             "or open it and save a copy as CSV."))
    return read_xlsx(p) if kind == "xlsx" else read_csv(data)


# -- the preview ----------------------------------------------------------------------------------------
@dataclass
class Column:
    index: int
    header: str
    role: str                    # 'date', a key of ALIASES, 'x:<own name>', or '' (left out)
    known: bool                  # the app recognised the name itself
    samples: list[str] = field(default_factory=list)

    @property
    def label(self) -> str:
        return label_of(self.role)


@dataclass
class Preview:
    name: str                                   # the file's name, without its folder
    how: str                                    # "CSV, UTF-8, separated by commas"
    columns: list[Column] = field(default_factory=list)
    days: list[tuple[str, dict[str, float]]] = field(default_factory=list)   # (day, {role: value}), oldest first
    order: str = "dmy"                          # how 03/04/2026 was read
    order_certain: bool = True
    problems: list[str] = field(default_factory=list)    # things the person should know before importing

    @property
    def date_column(self) -> Column | None:
        return next((c for c in self.columns if c.role == DATE), None)

    @property
    def recognised(self) -> list[Column]:
        return [c for c in self.columns if c.known and c.role]

    @property
    def unrecognised(self) -> list[Column]:
        return [c for c in self.columns if not c.known]

    @property
    def values(self) -> int:
        return sum(len(v) for _d, v in self.days)

    @property
    def ok(self) -> bool:
        return bool(self.days) and self.values > 0


def _header_row(rows: list[list[str]]) -> int:
    best, score = -1, 0
    for i, r in enumerate(rows[:HEADER_SEARCH]):
        roles = [role_of(c) for c in r]
        s = sum(2 if x == DATE else 1 for x in roles if x)
        if s > score:
            best, score = i, s
    if best >= 0:
        return best
    return next((i for i, r in enumerate(rows[:HEADER_SEARCH]) if sum(1 for c in r if c) >= 2), 0)


def preview(path: str | Path, mapping: dict[int, str] | None = None, order: str = "", today: dt.date | None = None) -> Preview:
    """Read the file and say what would be stored, storing nothing.
    mapping: column index -> role, for the columns the person set by hand ('date', a key of ALIASES,
    custom_role(header) to keep a column under its own name, or '' to leave it out).
    order: 'dmy' or 'mdy' to say how dates like 03/04/2026 are written; '' to work it out."""
    rows, how, cut = read_table(path)
    pv = Preview(Path(path).name, how)
    if not rows:
        pv.problems.append(tr("The file has no rows."))
        return pv
    h = _header_row(rows)
    head, body = rows[h], rows[h + 1:]
    width = min(MAX_COLS, max(len(r) for r in rows[h:]))
    today = today or dt.date.today()
    taken: set[str] = set()
    for i in range(width):
        text = head[i] if i < len(head) else ""
        role = role_of(text)
        known = bool(role)
        if mapping and i in mapping:
            want = str(mapping[i] or "")
            role = want if want in (SKIP, DATE) or want in ALIASES or want.startswith("x:") else SKIP
        if role and role in taken:   # two columns cannot both be the same thing: the first keeps it
            pv.problems.append(tr("Two columns are both set to “{label}”. The first one is used; “{column}” is left out.",
                                  label=label_of(role), column=text or tr("Column {n}", n=i + 1)))
            role = SKIP
        if role:
            taken.add(role)
        samples = [r[i] for r in body[:200] if i < len(r) and r[i]][:3]
        pv.columns.append(Column(i, text or tr("Column {n}", n=i + 1), role, known, samples))
    if pv.date_column is None and not (mapping and DATE in mapping.values()):
        # no column is named like a date: take the first whose cells mostly read as days
        for c in pv.columns:
            cells = [r[c.index] for r in body[:60] if c.index < len(r) and r[c.index]]
            if len(cells) >= 2 and sum(1 for x in cells if parse_day(x, "dmy", today) or parse_day(x, "mdy", today)) >= 0.8 * len(cells):
                if c.role:
                    taken.discard(c.role)
                c.role, c.known = DATE, True
                pv.problems.append(tr("No column is named as the date. “{column}” holds dates, so it is used: check that it is the right one.", column=c.header))
                break
    dc = pv.date_column
    if dc is None:
        pv.problems.append(tr("No column of dates was found. Choose which column holds the date, or pick a file that has one row per day."))
        return pv
    cells = [r[dc.index] if dc.index < len(r) else "" for r in body]
    guessed, certain = guess_order(cells)
    pv.order, pv.order_certain = (order, True) if order in ("dmy", "mdy") else (guessed, certain)
    metrics = [c for c in pv.columns if c.role and c.role != DATE]
    by_day: dict[str, dict[str, float]] = {}
    no_date = bad_cells = repeats = 0
    grouped = {c.index: dots_group([r[c.index] for r in body if c.index < len(r)]) for c in metrics}
    for c in metrics:
        if grouped[c.index]:
            pv.problems.append(tr("In “{column}”, a dot is read as separating thousands: 1.200 is one thousand two hundred.", column=c.header))
    for r, raw in zip(body, cells):
        day = parse_day(raw, pv.order, today)
        if day is None:
            no_date += bool(any(r))
            continue
        vals = by_day.get(day)
        if vals is None:
            vals = by_day[day] = {}
        else:
            repeats += 1
        for c in metrics:
            cell = r[c.index] if c.index < len(r) else ""
            v = parse_number(cell, grouped[c.index])
            if v is None:
                bad_cells += bool(cell) and cell not in ("-", "–", "—", "--")
                continue
            vals[c.role] = vals.get(c.role, 0.0) + v if c.role in vals else v
    pv.days = sorted(by_day.items())
    if cut:
        pv.problems.append(tr("The file is very long: only its first {rows} rows were read.", rows=i18n.fmt_int(MAX_ROWS)))
    if not pv.order_certain:
        pv.problems.append(tr("The dates could be day/month or month/day: nothing in the file settles it. Choose which, below."))
    if no_date:
        pv.problems.append(ntr("{n} row has no date the app could read and is left out (a totals row is one of these).",
                               "{n} rows have no date the app could read and are left out (a totals row is one of these).", no_date))
    if repeats:
        pv.problems.append(ntr("{n} row shares a date with another row, and their numbers are added "
                               "together. If this file lists posts and not days, the sums may not mean what the column says.",
                               "{n} rows share a date with another row, and their numbers are added "
                               "together. If this file lists posts and not days, the sums may not mean what the column says.", repeats))
    if bad_cells:
        pv.problems.append(ntr("{n} cell is not a plain number and is left out.", "{n} cells are not a plain number and are left out.", bad_cells))
    if not metrics:
        pv.problems.append(tr("No column of numbers was recognised. Set what each column is, below, or leave the file out."))
    elif pv.days and not pv.values:
        pv.problems.append(tr("Dates were found but no numbers beside them."))
    if not pv.days and not no_date:
        pv.problems.append(tr("There are no rows under the column names."))
    return pv


# -- storing ----------------------------------------------------------------------------------------------
TABLE = ("CREATE TABLE IF NOT EXISTS studio_metrics(account_id INTEGER NOT NULL, day TEXT NOT NULL, metric TEXT NOT NULL, "
         "value REAL, source_file TEXT, imported_ts REAL, PRIMARY KEY(account_id, day, metric))")


def store(db, account_id: int, pv: Preview, now: float | None = None) -> dict:
    """Put a preview's numbers in the database. A day and metric that is already there is replaced, so the
    same file imported twice changes nothing. Returns {days, values, new, replaced, metrics, first, last}."""
    now = time.time() if now is None else now
    rows = [(int(account_id), day, role, float(v), pv.name[:200], now) for day, vals in pv.days for role, v in vals.items()]

    def work(c):
        c.execute(TABLE)
        before = c.execute("SELECT COUNT(*) FROM studio_metrics WHERE account_id=?", (int(account_id),)).fetchone()[0]
        c.executemany("INSERT INTO studio_metrics(account_id, day, metric, value, source_file, imported_ts) VALUES(?,?,?,?,?,?) "
                      "ON CONFLICT(account_id, day, metric) DO UPDATE SET value=excluded.value, source_file=excluded.source_file, "
                      "imported_ts=excluded.imported_ts", rows)
        after = c.execute("SELECT COUNT(*) FROM studio_metrics WHERE account_id=?", (int(account_id),)).fetchone()[0]
        return after - before

    new = db.write(work) if rows else 0
    days = [d for d, vals in pv.days if vals]
    return {"days": len(days), "values": len(rows), "new": new, "replaced": len(rows) - new,
            "metrics": sorted({r[2] for r in rows}), "first": days[0] if days else "", "last": days[-1] if days else ""}


def import_file(db, account_id: int, path: str | Path, mapping: dict[int, str] | None = None, order: str = "") -> dict:
    """preview() then store(), for a caller that needs no screen in between. Raises StudioError when there is nothing to store."""
    pv = preview(path, mapping, order)
    if not pv.ok:
        raise StudioError(pv.problems[0] if pv.problems else tr("Nothing in this file could be stored."))
    return store(db, account_id, pv)


def stored(db, account_id: int) -> dict[str, list[tuple[str, float]]]:
    """metric -> [(day, value)], oldest first: everything imported for one account."""
    out: dict[str, list[tuple[str, float]]] = {}
    try:
        rows = db.q("SELECT day, metric, value FROM studio_metrics WHERE account_id=? ORDER BY day", (int(account_id),))
    except Exception:  # noqa: BLE001 - a database from before the table existed has nothing imported
        return out
    for r in rows:
        if r["value"] is not None:
            out.setdefault(r["metric"], []).append((r["day"], float(r["value"])))
    return out


def sources(db, account_id: int) -> list[dict]:
    """The files the stored numbers came from, newest import first: {file, when, values}."""
    try:
        return [{"file": r["source_file"] or "", "when": r["t"] or 0, "values": r["n"]} for r in db.q(
            "SELECT source_file, MAX(imported_ts) t, COUNT(*) n FROM studio_metrics WHERE account_id=? GROUP BY source_file ORDER BY t DESC",
            (int(account_id),))]
    except Exception:  # noqa: BLE001
        return []


def clear(db, account_id: int) -> int:
    """Remove every imported number of one account. Returns how many were removed. Nothing else is touched."""
    def work(c):
        c.execute(TABLE)
        return c.execute("DELETE FROM studio_metrics WHERE account_id=?", (int(account_id),)).rowcount
    return int(db.write(work) or 0)


# -- what the app measured itself, for the same days ------------------------------------------------------
MEASURED = {"followers": N_("Followers, as the app read them"), "net_followers": N_("Change in followers, as the app read it"),
            "live_diamonds": N_("Diamonds the app saw in lives"), "live_duration": N_("Minutes of lives the app saved")}


def _iso(ts: float) -> str:
    return time.strftime("%Y-%m-%d", time.localtime(ts))


def measured(db, account_id: int, first: str, last: str) -> dict[str, dict[str, float]]:
    """metric (a key of MEASURED) -> {day: value}, from what the app saved itself between two days (inclusive).
    Followers are the last count read on each day; their change is against the last count read before it."""
    from . import hostdata
    try:
        t0 = time.mktime(time.strptime(first, "%Y-%m-%d"))
        t1 = time.mktime(time.strptime(last, "%Y-%m-%d")) + 86400
    except ValueError:
        return {}
    out: dict[str, dict[str, float]] = {k: {} for k in MEASURED}
    base = db.history_before(account_id, t0)
    prev = base["followers"] if base is not None else None
    for r in db.history(account_id, t0):
        if r["ts"] >= t1:
            break
        if r["followers"]:
            out["followers"][_iso(r["ts"])] = float(r["followers"])
    for day in sorted(out["followers"]):
        if prev:
            out["net_followers"][day] = out["followers"][day] - prev
        prev = out["followers"][day]
    for b in hostdata.grouped(db, account_id):
        end = time.time() if b["open"] else b["end"]
        if b["start"] >= t1 or end < t0:
            continue
        a = hostdata.load_analysis(b)
        step = int(a.get("bin") or 60)
        for s in a.get("series") or []:
            if t0 <= s["t"] < t1:
                day = _iso(s["t"])
                if s.get("diamonds"):
                    out["live_diamonds"][day] = out["live_diamonds"].get(day, 0.0) + s["diamonds"]
                if s["t"] < end:
                    out["live_duration"][day] = out["live_duration"].get(day, 0.0) + step / 60.0
    return {k: v for k, v in out.items() if v}


def _num(v: float | None) -> str:
    if v is None:
        return "–"
    return i18n.fmt_num(v, 0) if float(v).is_integer() or abs(v) >= 100 else i18n.fmt_num(v, 2)


def view(db, acc: dict, start: float = 0.0, end: float | None = None) -> View:
    """The imported numbers over time, beside what the app measured itself on the same days."""
    from .drill import Section
    aid = acc["id"]
    v = View("studio", tr("What do the numbers I imported from TikTok show?"))
    load = {"label": tr("Import from TikTok Studio…"), "run": "studio_import", "account_id": aid,
            "tip": tr("Pick a CSV or XLSX file you downloaded from TikTok Studio. You see what was recognised before anything is stored.")}
    got = stored(db, aid)
    if not got:
        v.answer = [tr("Nothing has been imported for @{handle} yet.", handle=acc['handle']),
                    tr("The account's owner can download its analytics from TikTok Studio as a CSV or XLSX file. Pick that file here and the "
                    "app shows what it recognised before it stores anything. The app does not sign in to TikTok for this."),
                    tr("Once imported, each number appears here day by day, beside what the app measured itself.")]
        v.actions = [load]
        return v
    lo = _iso(start) if start else ""
    hi = _iso((end or time.time()) - 1)
    shown = {m: [(d, x) for d, x in pts if (not lo or d >= lo) and d <= hi] for m, pts in got.items()}
    shown = {m: pts for m, pts in shown.items() if pts}
    v.actions = [load, {"label": tr("Remove imported numbers…"), "run": "studio_clear", "account_id": aid, "handle": acc["handle"],
                        "tip": tr("Remove the numbers imported from TikTok for this account. Asks first.")}]
    all_days = sorted({d for pts in got.values() for d, _x in pts})
    files = sources(db, aid)
    v.answer = [ntr("These are numbers you imported from TikTok for @{handle}: {n} kind of number over {days} days, {first} to {last}.",
                    "These are numbers you imported from TikTok for @{handle}: {n} kinds of number over {days} days, {first} to {last}.",
                    len(got), handle=acc['handle'], days=i18n.fmt_int(len(all_days)), first=all_days[0], last=all_days[-1])]
    if files:
        v.answer.append(tr("Last import: {file}, on {date} at {time}.", file=files[0]['file'], date=i18n.strftime('%d %b %Y', files[0]['when']),
                           time=time.strftime('%H:%M', time.localtime(files[0]['when']))))
    if not shown:
        v.answer.append(tr("None of the imported days fall in the period on the bar. Choose a longer period, or All time."))
        return v
    days = sorted({d for pts in shown.values() for d, _x in pts})
    own = measured(db, aid, days[0], days[-1])
    order = sorted(shown, key=lambda m: (m not in ALIASES, list(ALIASES).index(m) if m in ALIASES else 0, m))
    for m in order[:4]:
        pts = shown[m]
        total = sum(x for _d, x in pts)
        level = m in ("followers",)   # a count at the end of each day, not something to add up
        v.tiles.append(Tile(label_of(m), _num(pts[-1][1] if level else total), tr("on {day}, from TikTok", day=pts[-1][0]) if level else
                            tr("over {count} days, from TikTok", count=i18n.fmt_int(len(pts))), "chart", "info"))
    charts = [Chart("line" if len(shown[m]) > 1 else "bars",
                    [(time.mktime(time.strptime(d, "%Y-%m-%d")) + 43200, x) for d, x in shown[m]] if len(shown[m]) > 1 else [(shown[m][0][0], shown[m][0][1])],
                    tr("{label}, imported from TikTok", label=label_of(m))) for m in order[:5]]
    v.chart, v.more = charts[0], charts[1:]
    pairs = [m for m in order if m in own]
    t = Section(tr("Day by day, imported from TikTok"), [tr("Day")] + [label_of(m) for m in order])
    by = {m: dict(shown[m]) for m in order}
    for d in reversed(days):
        t.rows.append([d] + [_num(by[m].get(d)) for m in order])
        t.people.append(None)
        t.when.append(None)
    v.tables.append(t)
    if pairs:
        c = Section(tr("Beside what the app measured"), [tr("Day")] + [x for m in pairs for x in (tr("{label} (TikTok)", label=label_of(m)), tr(MEASURED[m]))])
        for d in reversed(days):
            if any(d in by[m] or d in own[m] for m in pairs):
                c.rows.append([d] + [x for m in pairs for x in (_num(by[m].get(d)), _num(own[m].get(d)))])
                c.people.append(None)
                c.when.append(None)
        v.tables.append(c)
        for m in pairs:
            both = [(by[m][d], own[m][d]) for d in days if d in by[m] and d in own[m]]
            if both and m in ("live_diamonds", "net_followers"):
                a_, b_ = sum(x for x, _y in both), sum(y for _x, y in both)
                v.answer.append(tr("{label}: TikTok's file says {theirs} over the {count} days both have; the app saw {ours}.", label=label_of(m), theirs=_num(a_),
                                   count=i18n.fmt_int(len(both)), ours=_num(b_)))
    else:
        v.answer.append(tr("The app measures none of the imported kinds of number itself on these days, so there is nothing to set beside them."))
    v.note = (tr("The columns marked TikTok are numbers you imported from a file; the app did not measure them and cannot check them. "
              "The app's own columns cover only what it saw: follower counts as it read the public profile, and gifts and minutes of the "
              "lives it was connected to. A difference between the two is expected. Days are as written in the file; the app's own days "
              "are this computer's time zone, which may not be the time zone TikTok used."))
    return v
