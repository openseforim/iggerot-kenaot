"""Check the sources cited in GPT's first answer (02-Dec-2026) against the texts on disk."""
import json
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, str(Path(__file__).parent))
import tanakh  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
CORP = Path(r"C:\Users\ezrab\Ezra Brandt\Claude\judaica\corpora\sefaria")
P = {p["id"]: p["he"] for p in json.loads((ROOT / "data" / "he" / "pieces.json").read_text(encoding="utf-8"))}


def strip(s):
    return re.sub(r"<[^>]+>", "", re.sub(r"[\u0591-\u05C7]", "", s))


def bavli(tr, daf, words):
    d = json.loads((CORP / "Bavli" / f"{tr}.json").read_text(encoding="utf-8"))
    n = int(daf[:-1])
    side = 2 * n - 2 + (daf[-1] == "b")
    seg = " ".join(strip(x) for x in d["text"][side])
    for w in words:
        i = seg.find(w)
        print(f"  {tr} {daf}: '{w}':", "FOUND …" + seg[max(0, i - 120):i + 120] + "…" if i >= 0 else "not found")


print("L17-8: Ps 75:6 =", tanakh.verse("Psalms", 75, 6), "| Job 15:26 =", tanakh.verse("Job", 15, 26))
print("L10-11: letter 9 text with 'שלמה':")
for pid in [str(i) for i in range(26, 37)]:
    for m in re.finditer(r".{0,60}שלמה.{0,40}", P.get(pid, "")):
        print("  §" + pid, m.group(0))
print("L21-28: row text with דריפתקא:")
for pid, t in P.items():
    if "ריפתקא" in t or "רופתק" in t:
        i = t.find("ריפתק")
        print("  §" + pid, t[max(0, i - 80):i + 40])
bavli("Sanhedrin", "99b", ["דרופתקי", "רופתק"])
print("L10-2: §38 has:", re.search(r"אצילי ונבוני.{0,40}", P["38"]).group(0))
print("L17-21: §71 'אותם החכמים':", [m.group(0) for m in re.finditer(r".{0,50}אותם החכמים.{0,30}", P["71"])])
print("L18-52: Hos 13:15 =", tanakh.verse("Hosea", 13, 15))
bavli("Eruvin", "54a", ["כל גיא ינשא", "גיא ינשא"])
print("L16-39: Gen 19:4 =", tanakh.verse("Genesis", 19, 4), "| I Kings 12:31 =", tanakh.verse("I Kings", 12, 31))
print("  §63 context:", re.search(r".{0,150}העם מקצה.{0,20}", P["63"]).group(0))
