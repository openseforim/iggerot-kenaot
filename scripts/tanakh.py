"""Tanakh lookup on the Sefaria export on disk (no network).

  py -3.13 -I scripts/tanakh.py find "phrase one" "phrase two" ...   -> best verses for each phrase
  import tanakh; tanakh.verse("Isaiah", 51, 1); tanakh.find("שמעו אלי רודפי צדק")

Matching: vowels, accents, tags and maqaf removed, final letters folded, יהוה/ה'/יי' folded to ה.
A phrase is scored by the longest run of its words found in order in one verse, then by shared words."""
import json
import re
import sys
from functools import lru_cache
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
DIR = Path(r"C:\Users\ezrab\Ezra Brandt\Claude\judaica\corpora\sefaria\Tanakh")
FIN = str.maketrans("ךםןףץ", "כמנפצ")
# Sefaria English book names, used in [cf. Book N:N]
ALIASES = {"Song": "Song of Songs", "Canticles": "Song of Songs", "Psalm": "Psalms", "Ps": "Psalms", "Prov": "Proverbs",
           "Deut": "Deuteronomy", "Gen": "Genesis", "Exod": "Exodus", "Lev": "Leviticus", "Num": "Numbers",
           "Isa": "Isaiah", "Jer": "Jeremiah", "Ezek": "Ezekiel", "Eccl": "Ecclesiastes", "Qohelet": "Ecclesiastes",
           "Lam": "Lamentations", "Dan": "Daniel", "Hab": "Habakkuk", "Mal": "Malachi", "Zech": "Zechariah",
           "Josh": "Joshua", "Judg": "Judges", "1 Sam": "I Samuel", "2 Sam": "II Samuel", "1 Kgs": "I Kings",
           "2 Kgs": "II Kings", "1 Chr": "I Chronicles", "2 Chr": "II Chronicles", "1 Samuel": "I Samuel",
           "2 Samuel": "II Samuel", "1 Kings": "I Kings", "2 Kings": "II Kings", "1 Chronicles": "I Chronicles",
           "2 Chronicles": "II Chronicles", "Song of Solomon": "Song of Songs", "Obad": "Obadiah", "Mic": "Micah"}


def norm(s):
    s = re.sub(r"<[^>]+>", " ", s)
    s = re.sub(r"&[a-z]+;", " ", s)
    s = re.sub(r"[\u0591-\u05C7]", lambda m: " " if m.group() == "\u05BE" else "", s)
    s = s.translate(FIN)
    s = re.sub(r"[^\u05D0-\u05EA ]", " ", s)
    ws = []
    for w in s.split():
        if w in ("יהוה", "יי", "ה", "השמ", "יהו"):
            w = "ה"
        ws.append(w)
    return ws


@lru_cache(None)
def books():
    out = {}
    for f in sorted(DIR.glob("*.json")):
        d = json.loads(f.read_text(encoding="utf-8"))
        out[d["title"]] = d["text"]
    return out


@lru_cache(None)
def index():
    rows = []
    for b, chs in books().items():
        for c, vs in enumerate(chs, 1):
            for v, t in enumerate(vs, 1):
                rows.append((b, c, v, norm(t)))
    return rows


def book_name(b):
    b = b.strip()
    b = ALIASES.get(b, b)
    if b not in books():
        raise KeyError(b)
    return b


def verse(b, c, v):
    return " ".join(norm(books()[book_name(b)][c - 1][v - 1]))


def strip_prefix(w):
    return re.sub(r"^[והבכלמש]{1,2}(?=...)", "", w)


def score(phrase_ws, verse_ws):
    pw = [strip_prefix(w) for w in phrase_ws]
    vw = [strip_prefix(w) for w in verse_ws]
    best = 0
    for i in range(len(pw)):
        for j in range(len(vw)):
            k = 0
            while i + k < len(pw) and j + k < len(vw) and pw[i + k] == vw[j + k]:
                k += 1
            best = max(best, k)
    shared = len(set(pw) & set(vw))
    return best, shared


def find(phrase, n=3):
    pw = norm(phrase)
    res = []
    for b, c, v, ws in index():
        if not set(map(strip_prefix, pw)) & set(map(strip_prefix, ws)):
            continue
        run, shared = score(pw, ws)
        res.append((run, shared, b, c, v))
    res.sort(reverse=True)
    return res[:n]


STOP = set("ה את על אל כי אשר לא כל הוא היא הם המ אני אנכי אתה זה זאת גמ אמ או עד מנ עמ כנ לו לי להמ בו בה ".split())


def check(ref, he):
    """Score a cited verse against the Hebrew it is said to echo: (run, shared, verse text).
    run = longest run of verse words in order in the row; shared = distinctive verse words (3+ letters, not common)
    whose first three letters (after a prefix) occur in a row word: catches changed order and inflection."""
    m = re.match(r"\s*(.+?)\s+(\d+):(\d+)", ref)
    b, c, v = m.group(1), int(m.group(2)), int(m.group(3))
    vt = verse(b, c, v).split()
    hw = norm(he)
    run, _ = score(vt, hw)

    def skel(w):  # prefix off, then ו and י off (plene / defective spelling), first three letters
        w = strip_prefix(w)
        return re.sub("[וי]", "", w)[:3] if len(w) >= 3 and w not in STOP else None

    stems = {s for s in map(skel, hw) if s and len(s) >= 2}
    shared = len({s for s in map(skel, vt) if s and len(s) >= 2 and s in stems})
    return run, shared, " ".join(vt)


if __name__ == "__main__":
    if sys.argv[1] == "find":
        for p in sys.argv[2:]:
            print(f"== {p}")
            for run, shared, b, c, v in find(p):
                print(f"   {run} {shared}  {b} {c}:{v}  {verse(b, c, v)[:110]}")
