"""Apply GPT's first answers (02-Dec-2026), each source checked on disk first (scripts/verify_gpt_1.py).

Question id L<letter>-<k>: note ⚠k of letter page <letter> (numbering of build_site.py / make_questions.py)."""
import json
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, str(Path(__file__).parent))
import build_site as bs  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "data" / "work"

# id: (list of (old, new) English replacements in that row, new note text)
ANSWERS = {
    "L17-8": ([("a man with an arrogant neck", "a man of haughty bearing"), ("[cf. Job 15:26]", "[cf. Psalms 75:6]")],
              "From Psalms 75:6, תדברו בצואר עתק ('speak with an arrogant neck'), turned from the manner of speech to "
              "the man himself. (Job 15:26 has בצואר but not עתק.)"),
    "L10-11": ([], "Solomon, the brother of Bahya ben Moses: the declarations in letter 9 name 'ר' בחיי נר\"ו ורבי שלמה "
                   "אחיו' and call the two physicians (Sefaria 29–30)."),
    "L21-28": ([("[cf. b. Sanhedrin 99b]", "")],  # avoid a double reference if one is there
               "After Rava, b. Sanhedrin 99b: טוביה לדזכי דהוי דרופתקי דאורייתא, 'happy is he who is a receptacle "
               "(pouch) for the Torah' (Rashi: a pouch). The spelling of the print is not checked on the scan."),
    "L10-2": ([("of the nobles and men of understanding", "of the nobles and men of understanding [of the communities]")],
              "Construct forms without a following noun. Bahya's letter to the same communities has the full phrase "
              "אצילי ונבוני הקהלות הנקהלות (Sefaria 39), so 'of the communities' is understood."),
    "L17-21": ([], "The French scholars before whom the books were read (לפני אותם החכמים in the sentence before), not "
                   "emissaries; משולח in the sense 'unbridled', as נער משלח in Proverbs 29:15."),
    "L18-52": ([], "From יבש, with the wine as subject (cf. Hosea 13:15, ויבוש מקורו, 'his spring shall dry up'); "
                   "less likely from בוש, 'be put to shame', with the objector as subject."),
    "L16-39": ([], "The exposition of Numbers 21:18–20 in b. Eruvin 54a ends with Isaiah 40:4, hence 'up to \"every "
                   "valley shall be lifted up\"'. The wording העם מקצה is that of Genesis 19:4 (כל העם מקצה); the second "
                   "midrash is not identified."),
}
ADD_REF = {"L21-28": "[cf. b. Sanhedrin 99b]", "L16-39": None}


def locate():
    """id -> (unit, row index in unit, row-local note number)."""
    units = json.loads((ROOT / "data" / "units.json").read_text(encoding="utf-8"))
    rows = []
    for u in units:
        o = json.loads((WORK / f"u{u['unit']:02d}.json").read_text(encoding="utf-8"))
        rows += [(u["unit"], i, r) for i, r in enumerate(o["rows"])]
    out = {}
    for li, (a, b, title) in enumerate(bs.LETTERS, 1):
        k = 0
        for unit, i, r in rows:
            if a <= int(re.match(r"\d+", r["piece"]).group()) <= b:
                for nt in r["notes"]:
                    k += 1
                    out[f"L{li}-{k}"] = (unit, i, nt["n"])
    return out


def main():
    where = locate()
    cache = {}
    for qid, (reps, note) in ANSWERS.items():
        unit, i, n = where[qid]
        o = cache.setdefault(unit, json.loads((WORK / f"u{unit:02d}.json").read_text(encoding="utf-8")))
        r = o["rows"][i]
        for old, new in reps:
            if old in r["en"]:
                r["en"] = r["en"].replace(old, new, 1)
            elif new:
                print(f"{qid}: NOT FOUND in English: {old!r}")
        if ADD_REF.get(qid):  # put the reference right after the ⚠ mark of this note
            r["en"] = re.sub(rf"⚠{n}(?!\d)", f"⚠{n} {ADD_REF[qid]}", r["en"], count=1)
        nt = next(x for x in r["notes"] if x["n"] == n)
        print(f"{qid} (u{unit:02d} row {i} ⚠{n}) {nt['he']}\n   old: {nt['note']}\n   new: {note}")
        nt["note"] = note
    for unit, o in cache.items():
        (WORK / f"u{unit:02d}.json").write_text(json.dumps(o, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
