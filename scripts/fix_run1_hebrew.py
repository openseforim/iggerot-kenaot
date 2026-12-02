"""One-off fix after the full run of 02-Dec-2026: the model changed one letter of the copied Hebrew in two rows.
Restore the source Hebrew and add a ⚠ note with the reading the English follows."""
import json
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
WORK = Path(__file__).resolve().parents[1] / "data" / "work"
FIX = [  # unit, piece, model text, source text, note
    (23, "61b", "השליט היה לך", "השליט היה לו", "The print has היה לו (\"he should have\"); the translation follows היה לך (\"you should have\"), as in the row before."),
    (36, "98", "בחרבו הקשה והגדולה", "בחרבו הקשה הגדולה", "The print has הקשה הגדולה (Isaiah 27:1: הקשה והגדולה)."),
]
for u, pid, bad, good, note in FIX:
    f = WORK / f"u{u:02d}.json"
    o = json.loads(f.read_text(encoding="utf-8"))
    for r in o["rows"]:
        if r["piece"] == pid and bad in r["he"]:
            r["he"] = r["he"].replace(bad, good)
            n = str(len(r["notes"]) + 1)
            r["notes"].append({"n": n, "he": good, "note": note})
            r["en"] = r["en"].rstrip() + f"⚠{n}"
            print(u, pid, "fixed; note", n, "|", r["en"][-120:])
            break
    else:
        print(u, pid, "NOT FOUND")
    f.write_text(json.dumps(o, ensure_ascii=False, indent=1), encoding="utf-8")
