"""QUESTIONS_FOR_MODELS.md: the open notes of the reader as questions for outside models (GPT, Gemini), in the form
of weiss-dor-dor/QUESTIONS_FOR_MODELS*.md.

  py -3.13 -I scripts/make_questions.py   -> QUESTIONS_FOR_MODELS.md (rewritten from the current notes)

A note is "open" if it says that something is uncertain, perhaps, probably, unclear, corrupt, unresolved ... (OPEN).
Settled corrections of the transcription ("Read X") are listed apart (section E) so that they can be checked on the
scan: none of them was checked on the scan. Question id L<letter>-<n> = letter page, note ⚠n of that page."""
import json
import re
import sys
from datetime import date
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, str(Path(__file__).parent))
import build_site as bs  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
SITE = "https://openseforim.org/iggerot-kenaot"
OPEN = re.compile(r"uncertain|unclear|obscure|unresolved|unknown|not identified|unidentified|perhaps|probably|"
                  r"possibly|presumably|apparently|seems|likely|may be|might|could be|or read|either|corrupt|"
                  r"elliptical|awkward|doubtful|not certain|cannot|unsure|\?", re.I)
KINDS = [
    ("A", "Readings: words of the transcription that look wrong or are unclear",
     re.compile(r"\bread\b|print|misprint|error|corrupt|letter|spelling|spelled|dittograph|omitted|transcri|"
                r"samekh|final|for [א-ת]", re.I)),
    ("B", "Sources: allusions and quotations we could not pin down",
     re.compile(r"verse|quot|allu|adapted|echo|cf\.|Talmud|Mishnah|Midrash|liturgy|b\. |m\. |Treatise|Guide|"
                r"Mishneh Torah|Sifre|Genesis|Exodus|Psalms|Isaiah|Proverbs|Job", re.I)),
    ("C", "Identifications: people, places, titles, abbreviations, dates",
     re.compile(r"abbreviat|refer|identif|name|R\. |city|place|title|year|date|community|acronym", re.I)),
    ("D", "Sense: phrases whose meaning, construction or word play is uncertain", None),
]


def context(en, n, width=330):
    """The English around ⚠n of the row (row-local number), plain text."""
    t = re.sub(r"\*", "", en)
    m = re.search(rf"⚠{n}(?!\d)", t)
    if not m:
        return t[:width]
    a = max(0, m.start() - width * 2 // 3)
    b = min(len(t), m.end() + width // 3)
    return ("…" if a else "") + t[a:b] + ("…" if b < len(t) else "")


def main():
    rows = bs.load_rows()
    marks, row_leaf = bs.page_marks(len(rows))
    qs = {k[0]: [] for k in KINDS}
    settled = []
    nopen = 0
    for li, (a, b, title) in enumerate(bs.LETTERS, 1):
        mine = [r for r in rows if a <= int(re.match(r"\d+", r["piece"]).group()) <= b]
        k = 0
        for ri, r in enumerate(mine, 1):
            para = int(re.match(r"\d+", r["piece"]).group())
            renum = {nt["n"]: k + i for i, nt in enumerate(r["notes"], 1)}  # row-local ⚠n -> the page's number
            en_page = re.sub(r"⚠(\d+)", lambda m: f"⚠{renum.get(m.group(1), m.group(1))}", r["en"])
            for nt in r["notes"]:
                k += 1
                item = {"id": f"L{li}-{k}", "letter": li, "title": title, "row": ri, "para": para,
                        "leaf": row_leaf[r["_g"]], "he": nt["he"], "note": nt["note"],
                        "en": context(en_page, k), "row_he": r["he"]}
                if OPEN.search(nt["note"]):
                    nopen += 1
                    kind = next(c for c, _, rx in KINDS if rx is None or rx.search(nt["note"]))
                    qs[kind].append(item)
                elif re.match(r"\s*(Read|Print error|Misprint|Probably a print|Transcription)", nt["note"], re.I):
                    settled.append(item)

    def links(it):
        return (f"[reader]({SITE}/letter-{it['letter']:02d}.html#l{it['row']}) · "
                f"[Sefaria]({bs.SEFARIA}.{it['para'] + 1}) · "
                f"[scan, f. {bs.folio(it['leaf'])}]({bs.SCAN.format(it['leaf'])})")

    out = [f"""# Questions on *Iggerot Kena'ot*, the letters of the Maimonidean controversy: a request for help

**For:** frontier models (GPT, Gemini, Codex). **From:** Ezra Brand, Open Seforim
(openseforim.org/iggerot-kenaot/), {date.today():%d-%b-%Y}.

## The text

*Iggerot Kena'ot* ("Letters of Zeal") is the collection of letters, bans and poems of the controversy over Maimonides'
*Guide of the Perplexed* and *Book of Knowledge*: the first wave of 1232–35 (David Kimhi and Judah ibn Alfakhar;
Nahmanides; the bans of Saragossa and Calatayud; Meir ha-Levi Abulafia; Abraham Maimonides' *Milhamot ha-Shem*), an
older letter of Aaron ben Meshullam of Lunel, and the second wave of about 1286–90 (Hillel of Verona; the ban of the
exilarch of Damascus; an anonymous letter with poems). It was printed as part 3 of *Kovetz Teshuvot ha-Rambam
ve-Iggerotav* (ed. A. Lichtenberg, Leipzig 1859), in Rashi type, ff. 1a–24b.

**Our Hebrew** is Sefaria's transcription of that print (*Iggerot HaRambam, Iggeret Kanaut*), not our own reading of
the scan. It has letter errors typical of a reading of Rashi type: **ס/ש**, **ט/ע**, **כ/ב**, **ר/ד**, **ח/ה**,
**ם/ס**, missing or doubled letters. Most letters are *melitsah*: rhymed prose built from biblical and rabbinic
phrases, bent by puns, changed letters and cut verses.

**The English** is a machine translation (Gemini 4 Argon) made from a brief, with every biblical reference checked by
script against the Hebrew Bible and the loose matches read by Claude. The notes marked ⚠ are the model's own. **They
have not been checked against the scan or against the critical literature.** This list gives the notes that remain
open, and the corrections of the transcription that we made without looking at the scan.

## How to answer

For each question you take up (you need not take up all of them):

1. **Your reading or identification**, in Hebrew where relevant, and in English.
2. **Confidence:** high / medium / low.
3. **Reasoning:** the letters you see on the scan, the context, the parallel or the source.
4. **Sources** we can check: author, title, edition, page or section; for rabbinic texts the standard reference
   (Bavli folio, Mishnah chapter:mishnah, Midrash by its Sefaria reference); for the Bible, chapter and verse in the
   Masoretic numbering. The modern editions are welcome as pointers (C. B. Chavel, *Kitvei Ramban*; R. Margaliot's
   edition of *Milhamot ha-Shem*; J. Shatzmiller on the 1230s letters; the studies of Septimus, Silver, Stern), but
   **never invent a source, a page number or a quotation.** If you are not sure that a book says something, say
   "I believe … but cannot confirm".
5. If you do not know, write **"unknown"** and stop. A short honest "unknown" is more useful to us than a plausible
   guess. If two readings are possible, give both and say which you prefer.

For a reading question, please look at the page image (the **scan** link opens the folio in the archive.org viewer;
a page usually begins in the middle of a row, so the word may be on the page before or after). Quote the Hebrew of
the question when you refer to it, and keep the question id (e.g. **L17-4**: letter 17, note ⚠4 of that page).

## Contents
"""]
    for c, label, _ in KINDS:
        out.append(f"- **{c}. {label}** ({len(qs[c])} questions)")
    out.append(f"- **E. Corrections of the transcription to check on the scan** ({len(settled)} items, a table)")
    out.append("")
    for c, label, _ in KINDS:
        out += [f"\n## {c}. {label}\n"]
        cur = None
        for it in qs[c]:
            if it["letter"] != cur:
                cur = it["letter"]
                out.append(f"\n### Letter {cur}: {it['title']}\n")
            out += [f"#### {it['id']} (row {it['row']}, Sefaria {it['para'] + 1}, f. {bs.folio(it['leaf'])})", "",
                    f"- **Hebrew:** {it['he']}",
                    f"- **Our English:** {it['en']}",
                    f"- **Our note now:** {it['note']}",
                    f"- **Links:** {links(it)}", ""]
    out += ["\n## E. Corrections of the transcription to check on the scan\n",
            "Each line: the word as transcribed, and our note. Please say only where the scan does **not** support "
            "the correction (or supports a third reading).\n",
            "| id | Hebrew (transcription) | our note | links |", "|---|---|---|---|"]
    for it in settled:
        out.append(f"| {it['id']} | {it['he'].replace('|', '/')} | {it['note'].replace('|', '/')} | {links(it)} |")
    (ROOT / "QUESTIONS_FOR_MODELS.md").write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"open notes {nopen}: " + ", ".join(f"{c} {len(qs[c])}" for c, _, _ in KINDS) + f"; settled corrections {len(settled)}")


if __name__ == "__main__":
    main()
