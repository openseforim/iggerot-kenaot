"""Score the test outputs in data/work/test/<model>/uNN.json against data/test/reference.md.

  py -3.13 -I scripts/score_tests.py   -> table on screen + data/test/scores.csv (utf-8-sig)"""
import csv
import json
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, str(Path(__file__).parent))
import or_translate as ot  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
TEST = ROOT / "data" / "work" / "test"
REF = (ROOT / "data" / "test" / "reference.md").read_text(encoding="utf-8")
ABBR = {"Jer": "Jeremiah", "Num": "Numbers", "Gen": "Genesis", "Ezek": "Ezekiel", "Eccl": "Ecclesiastes",
        "Zech": "Zechariah", "Prov": "Proverbs", "Esth": "Esther", "Isa": "Isaiah", "Lam": "Lamentations",
        "Deut": "Deuteronomy", "Ps": "Psalms", "Mal": "Malachi", "Dan": "Daniel", "Judg": "Judges",
        "1 Sam": "I Samuel", "2 Sam": "II Samuel", "2 Chr": "II Chronicles", "Exod": "Exodus", "Lev": "Leviticus",
        "Song": "Song of Songs", "Hab": "Habakkuk", "Joel": "Joel", "Job": "Job", "Ezra": "Ezra", "Jonah": "Jonah"}
SAME = {"Joshua 15:19": "Judges 1:15", "Esther 3:14": "Esther 8:13", "I Chronicles 1:19": "Genesis 10:25",
        "Psalms 125:5": "Psalms 128:6", "Exodus 28:18": "Exodus 28:17", "Ezra 4:7": "Ezra 7:11",
        "Deuteronomy 12:28": "Deuteronomy 6:18", "Proverbs 17:3": "Proverbs 27:21", "Deuteronomy 12:20": "II Samuel 3:21",
        "Deuteronomy 14:26": "II Samuel 3:21"}  # same phrase in another verse: counts as found
# per unit: section of reference.md, known letter errors (Hebrew word must be in a note), puns (regex on notes+en)
UNITS = {
    2: ("Test A", ["לסטן", "סלח", "החכתה"], {"Gen 16:2 pun": r"מלדת|bearing|16:2", "Peleg pun": r"Peleg"}),
    14: ("Test B", [], {"three craftsmen": r"חרש|craftsm|artisan"}),
    26: ("Test C", ["אחכנז", "טבטיי", "להסכילך", "שליט"],
         {"Forlì pun": r"49:13|ילין", "Lev 15:3 pun": r"15:3|זוב", "rav ha-hovel": r"Jonah 1:6|חובל",
          "Hillel ha-Hasser": r"החסר|Lacking|lacking"}),
}


def norm_ref(r):
    r = r.strip()
    for k, v in ABBR.items():
        if r.startswith(k + " ") and not r.startswith(v + " "):
            r = v + r[len(k):]
            break
    m = re.match(r"(.+?)\s+(\d+):(\d+)", r)
    if not m:
        return None
    r = f"{m.group(1)} {m.group(2)}:{m.group(3)}"
    return SAME.get(r, r)


def ref_set(section):
    body = REF.split("## " + section)[1].split("\n## ")[0]
    return {x for x in (norm_ref(c) for c in re.findall(r"\[cf\. ([^\]]+)\]", body)) if x}


def words(t):
    return len(re.sub(r"\[[^\]]*\]|⚠\d+", " ", t).split())


def ref_words(section):
    body = REF.split("## " + section)[1].split("\n## ")[0]
    paras = [b for b in body.split("\n\n") if b.startswith("**§")]
    return sum(words(re.sub(r"^\*\*§\d+\*\*", "", p)) for p in paras) or 1


def main():
    pieces, units = ot.load()
    rows_out = []
    for d in sorted(p for p in TEST.iterdir() if p.is_dir()):
        for f in sorted(d.glob("u*.json")):
            n = int(f.stem[1:])
            out = json.loads(f.read_text(encoding="utf-8"))
            probs, refs, nwarn = ot.check(units[n], out, pieces)
            got = {norm_ref(p) for i, p, st, s in refs if st in ("ok", "WEAK")}
            weak = [p for i, p, st, s in refs if st in ("WEAK", "MISSING")]
            row = {"Test: model": d.name, "Test: unit": n, "OpenRouter: cost $": out.get("cost"),
                   "OpenRouter: seconds": out.get("seconds"), "OpenRouter: output tokens": out["usage"].get("completion_tokens"),
                   "Check: problems": len(probs), "Check: rows": len(out["rows"]), "Check: ⚠ notes": nwarn,
                   "Check: refs given": len(refs), "Check: refs weak or missing": len(weak),
                   "Check: weak list": "; ".join(weak)}
            if n in UNITS:
                sec, errs, puns = UNITS[n]
                want = ref_set(sec)
                allnotes = " ".join(x["he"] + " " + x["note"] for r in out["rows"] for x in r["notes"])
                alltext = allnotes + " " + " ".join(r["en"] for r in out["rows"])
                refp = {2: range(5, 9), 14: range(37, 40), 26: range(65, 70)}[n]
                en_words = sum(words(r["en"]) for r in out["rows"] if r["piece"] in {str(i) for i in refp})
                row.update({"Score: allusions found": f"{len(want & got)}/{len(want)}",
                            "Score: allusions not in reference": len(got - want),
                            "Score: letter errors flagged": f"{sum(e in allnotes for e in errs)}/{len(errs)}",
                            "Score: puns caught": f"{sum(bool(re.search(p, alltext)) for p in puns.values())}/{len(puns)}",
                            "Score: missed puns": "; ".join(k for k, p in puns.items() if not re.search(p, alltext)),
                            "Score: English words vs reference": round(en_words / ref_words(sec), 2),
                            "Score: allusions missed": "; ".join(sorted(want - got)),
                            "Score: extra allusions": "; ".join(sorted(got - want))})
            row["Check: problem list"] = " | ".join(probs)
            rows_out.append(row)
    keys = []
    for r in rows_out:
        keys += [k for k in r if k not in keys]
    with open(ROOT / "data" / "test" / "scores.csv", "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=keys)
        w.writeheader()
        w.writerows(rows_out)
    for r in rows_out:
        print(f"{r['Test: model']:24} u{r['Test: unit']:02d} ${r['OpenRouter: cost $']:<6} {r['OpenRouter: seconds']:>4}s "
              f"prob {r['Check: problems']} rows {r['Check: rows']:3} ⚠{r['Check: ⚠ notes']:3} refs {r['Check: refs given']:3} "
              f"weak {r['Check: refs weak or missing']:2} | {r.get('Score: allusions found', ''):6} extra "
              f"{r.get('Score: allusions not in reference', '')} err {r.get('Score: letter errors flagged', '')} "
              f"puns {r.get('Score: puns caught', '')} len {r.get('Score: English words vs reference', '')}")


if __name__ == "__main__":
    main()
