"""Split Iggeret Kanaut (Sefaria, Leipzig 1859) into translation units.

A piece = one Sefaria paragraph, or a part of a long paragraph (cut at a word boundary, about MAXP chars).
A unit = consecutive pieces of one letter, up to about MAXU Hebrew chars.
Writes data/he/pieces.json and data/units.json.

  py -3.13 -I scripts/make_units.py
"""
import json
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[1]
SRC = Path(r"C:\Users\ezrab\Ezra Brandt\Claude\judaica\corpora\sefaria\Responsa\Iggerot HaRambam.json")
MAXP, MAXU = 4500, 5000

# letters: (first §, last §, short title) — the working map of research/iggerot_kenaot_letter_map.csv
LETTERS = [
    (0, 4, "Title and the compiler's account"),
    (5, 8, "David Kimhi to Judah ibn Alfakhar (1)"),
    (9, 12, "Judah ibn Alfakhar to David Kimhi (1)"),
    (13, 15, "David Kimhi to Judah ibn Alfakhar (2)"),
    (16, 17, "Judah ibn Alfakhar to David Kimhi (2)"),
    (18, 20, "David Kimhi to Judah ibn Alfakhar (3)"),
    (21, 22, "Judah ibn Alfakhar to David Kimhi (3)"),
    (23, 25, "Nahmanides to the communities of Aragon, Navarre and Castile"),
    (26, 31, "The ban of Saragossa"),
    (32, 36, "The ban of Calatayud"),
    (37, 39, "Bahya ben Moses to the communities of Aragon"),
    (40, 42, "Meir ha-Levi Abulafia to Nahmanides"),
    (43, 45, "Abraham ben Samuel ben Hasdai to Judah ibn Alfakhar"),
    (46, 51, "Poem of Sheshet ben Isaac ha-Nesi'i"),
    (52, 56, "Nahmanides to the rabbis of France"),
    (57, 64, "Aaron ben Meshullam of Lunel to Meir ha-Levi Abulafia"),
    (65, 73, "Hillel of Verona to Isaac the physician"),
    (74, 104, "Abraham Maimonides, The Wars of the Lord"),
    (105, 131, "The ban of the exilarch Jesse ben Hezekiah of Damascus"),
    (132, 138, "Poem by a descendant of Maimonides"),
    (139, 159, "A letter found in an old manuscript, with poems"),
]


def clean(s):
    s = re.sub(r"<[^>]+>", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def split_para(i, text):
    if len(text) <= MAXP * 1.3:
        return [(f"{i}", text)]
    words, parts, cur = text.split(" "), [], []
    n = -(-len(text) // MAXP)  # number of parts
    size = len(text) / n
    for w in words:
        cur.append(w)
        if len(" ".join(cur)) >= size and len(parts) < n - 1:
            parts.append(" ".join(cur)); cur = []
    parts.append(" ".join(cur))
    return [(f"{i}{chr(97 + k)}", p) for k, p in enumerate(parts)]


def main():
    paras = [clean(p) for p in json.loads(SRC.read_text(encoding="utf-8"))["text"]["Iggeret Kanaut"]]
    assert len(paras) == 160
    if paras[52] == 'אגרת הרמב"ם':  # mislabel; the 1859 print (IA scan leaf 271) has הרמב"ן
        paras[52] = 'אגרת הרמב"ן'
    pieces, units = [], []
    for li, (a, b, title) in enumerate(LETTERS, 1):
        cur, size = [], 0
        for i in range(a, b + 1):
            for pid, txt in split_para(i, paras[i]):
                pieces.append({"id": pid, "para": i, "letter": li, "he": txt})
                if cur and size + len(txt) > MAXU:
                    units.append({"letter": li, "title": title, "pieces": cur}); cur, size = [], 0
                cur.append(pid); size += len(txt)
        units.append({"letter": li, "title": title, "pieces": cur})
    size_of = {p["id"]: len(p["he"]) for p in pieces}
    usize = lambda u: sum(size_of[x] for x in u["pieces"])  # noqa: E731
    merged = []
    for u in units:  # a unit under 600 chars (a heading, a signature, a short poem) joins its neighbour
        if merged and (usize(u) < 600 or usize(merged[-1]) < 600) and usize(u) + usize(merged[-1]) <= MAXU * 1.25:
            prev = merged[-1]
            if prev["letter"] != u["letter"]:
                prev["title"] += " + " + u["title"]
            prev["pieces"] += u["pieces"]
        else:
            merged.append(u)
    units = merged
    for n, u in enumerate(units, 1):
        u["unit"] = n
        u["chars"] = sum(len(p["he"]) for p in pieces if p["id"] in set(u["pieces"]))
    (ROOT / "data" / "he").mkdir(parents=True, exist_ok=True)
    (ROOT / "data" / "he" / "pieces.json").write_text(json.dumps(pieces, ensure_ascii=False, indent=1), encoding="utf-8")
    (ROOT / "data" / "units.json").write_text(json.dumps(units, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(pieces)} pieces, {len(units)} units, {sum(u['chars'] for u in units)} chars")
    for u in units:
        print(f"u{u['unit']:02d} L{u['letter']:02d} {u['chars']:5} {u['pieces'][0]}..{u['pieces'][-1]}  {u['title']}")


if __name__ == "__main__":
    main()
