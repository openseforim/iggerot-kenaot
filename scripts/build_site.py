"""Build the Open Seforim reader of Iggerot Kena'ot: docs/letter-NN.html (one page per letter or document),
docs/index.html and docs/work.json, then the shared post-build.

  py -3.13 -I scripts/build_site.py

Inputs: data/work/uNN.json (rows: piece, he, en, notes), data/units.json, data/he/pieces.json,
research/align_scan2.csv (Sefaria paragraph -> leaf of the IA scan ovetsteshuvothar008800).
In the English: [cf. ...] -> gray reference, *x* -> italics, ⚠n -> link to the note (renumbered per page)."""
import csv
import html
import json
import re
import subprocess
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
sys.path.insert(0, str(Path(__file__).parent))
from make_units import LETTERS  # noqa: E402

e = html.escape
SLUG = "iggerot-kenaot"
IA = "ovetsteshuvothar008800"
SCAN_N = "https://archive.org/details/" + IA + "/page/n{}/mode/1up"


class _Scan:  # the archive.org page index is the leaf (file number of the scan) minus 1: leaf 271 = n270 (checked)
    @staticmethod
    def format(leaf):
        return SCAN_N.format(leaf - 1)


SCAN = _Scan()
# Sefaria's segments are 1-based: our § 52 = Iggeret Kanaut 53
SEFARIA = "https://www.sefaria.org/Iggerot_HaRambam%2C_Iggeret_Kanaut"
# English subtitles and dates of the letters (by letter number, 1-based as in LETTERS)
ABOUT = {
    1: "The compiler's heading and account of the outbreak at Montpellier, the French ban, and the counter-bans of Provence, Catalonia and Aragon",
    2: "From Ávila, ill, Kimhi asks the Toledo physician to have Solomon of Montpellier and his students banned",
    3: "Alfakhar's answer, \"The Lord rebuke you, O Satan\": the *Guide* explains away the miracles of Scripture",
    4: "Kimhi's second letter, \"Judah, you, your brothers shall praise you\"",
    5: "Alfakhar's second, short answer",
    6: "Kimhi's third letter",
    7: "Alfakhar's third answer, \"Open rebuke is better\"",
    8: "Nahmanides to the communities of Aragon, Navarre and Castile; by the compiler's heading, a call to ban Solomon of Montpellier and his students until they repent",
    9: "Saragossa bans Solomon of Montpellier and his two students (Av 1232), with the signatures",
    10: "The community of Calatayud joins the ban",
    11: "Bahya ben Moses calls the communities of Aragon to arms for Maimonides",
    12: "Meir ha-Levi Abulafia of Toledo answers Nahmanides' letter about the quarrel",
    13: "After reading the letters above, the nasi Abraham ben Samuel ben Hasdai writes from Barcelona to Judah ibn Alfakhar",
    14: "A short satirical poem against Meir ha-Levi Abulafia",
    15: "Nahmanides' rhymed letter to the rabbis of northern France: lift the ban on the *Guide* and the *Book of Knowledge*",
    16: "Aaron ben Meshullam of Lunel defends Maimonides against Meir ha-Levi's attack on his view of resurrection",
    17: "Hillel of Verona to Isaac the physician (c. 1290): Solomon Petit, the burning of the books in France, and a proposed court",
    18: "Abraham Maimonides defends his father against the anti-Maimonists of Provence and France",
    19: "The ban of the exilarch Jesse ben Hezekiah of Damascus (1286) against those who speak against the *Guide*, with the signatures and the assent of Safed",
    20: "A short poem by a descendant of Maimonides",
    21: "An anonymous letter from an old manuscript on the second French agitation (c. 1290), with poems in praise of the *Guide*",
}
HEAD = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Noto+Serif:ital,wght@0,400;0,600;1,400&family=Noto+Serif+Hebrew:wght@400;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/reader.css">
<link rel="stylesheet" href="style.css">
<link rel="stylesheet" href="/assets/os.css">
<script src="/assets/os.js" defer></script>
</head>
<body>
"""


def folio(leaf):
    """IA leaf of part 3 -> folio of the print: leaf 257 = f. 1a, 258 = 1b, 271 = 8a (checked on the scan)."""
    return f"{(leaf - 255) // 2}{'a' if leaf % 2 else 'b'}"


def para_leaves():
    """Sefaria paragraph -> scan leaf where it starts (a weak OCR match takes the previous paragraph's leaf)."""
    out, prev, short = {}, 257, []
    for r in csv.DictReader(open(ROOT / "research" / "align_scan2.csv", encoding="utf-8-sig")):
        i = int(r["sefaria_para"])
        good = r["leaf_start"] and float(r["start_score"]) >= 0.3 and int(r["chars"]) >= 80  # a signature can match another
        leaf = int(r["leaf_start"]) if good else prev
        if leaf < prev or leaf > prev + 6:  # a short heading matched elsewhere: keep the order of the print
            leaf = prev
        out[i] = prev = leaf
        if not good:
            short.append(i)
    ends = {b for a, b, t in LETTERS}
    for i in reversed(short):  # a heading: the folio of the paragraph after it; a signature (a letter's end) stays
        if i not in ends and i + 1 in out and out[i + 1] - out[i] <= 2:
            out[i] = out[i + 1]
    return out


def fmt_en(text, renum):
    text = e(text, quote=False)
    text = re.sub(r"\*([^*\n]+)\*", r"<i>\1</i>", text)
    text = re.sub(r"\[cf\.([^\]]+)\]", r'<span class="ref">[cf.\1]</span>', text)
    return re.sub(r"⚠(\d+)", lambda m: f'<a class="warn" href="#n{renum[m.group(1)]}" id="r{renum[m.group(1)]}" '
                                       f'title="see the note">⚠{renum[m.group(1)]}</a>', text)


def load_rows():
    units = json.loads((ROOT / "data" / "units.json").read_text(encoding="utf-8"))
    rows = []
    for u in units:
        o = json.loads((ROOT / "data" / "work" / f"u{u['unit']:02d}.json").read_text(encoding="utf-8"))
        rows += o["rows"]
    for g, r in enumerate(rows):
        r["_g"] = g
    return rows


def page_marks(nrows):
    """data/page_starts.json (scripts/page_starts.py): the row where each page of the print starts.
    Returns {global row: [leaves starting in it]} and the leaf of every row (the page its start is on)."""
    ps = {int(k): v[2] for k, v in json.loads((ROOT / "data" / "page_starts.json").read_text(encoding="utf-8")).items()}
    marks = {}
    for leaf, g in sorted(ps.items()):
        marks.setdefault(g, []).append(leaf)
    row_leaf, cur = [], 257
    for g in range(nrows):
        cur = max([cur] + marks.get(g, []))
        row_leaf.append(cur)
    return marks, row_leaf


def letter_page(li, a, b, title, rows, marks, row_leaf, nletters):
    out, notes, k = [], [], 0
    marks = {g: list(v) for g, v in marks.items()}
    head = [r["_g"] for r in rows[:2]]
    early = [(g, lf) for g in head[1:] for lf in marks.get(g, [])]
    if early and not marks.get(head[0]) and len(rows[0]["he"]) < 120:  # a heading stands on the page that follows
        g, lf = early[0]
        marks[g].remove(lf)
        marks[head[0]] = [lf]
    for ri, r in enumerate(rows, 1):
        para = int(re.match(r"\d+", r["piece"]).group())
        g = r["_g"]
        renum = {}
        for nt in r["notes"]:
            k += 1
            renum[nt["n"]] = k
            notes.append((k, nt))
        here = list(marks.get(g, []))
        if ri == 1 and not here:  # the letter's first row: the page it is on
            here = [row_leaf[g]]
        mark = "".join(
            f'<a class="scanlink" href="{SCAN.format(lf)}" title="Leipzig 1859, part 3, f. {folio(lf)}: '
            f'{"the page begins in this row" if lf in marks.get(g, []) else "the page this letter begins on"}">'
            f'f. {folio(lf)}</a>' for lf in here)
        if ri == 1 or para != int(re.match(r"\d+", rows[ri - 2]["piece"]).group()):  # a paragraph of Sefaria begins
            mark += (f'<a class="sefaria" href="{SEFARIA}.{para + 1}" title="This paragraph on Sefaria '
                     f'(Iggeret Kanaut {para + 1})" target="_blank" rel="noopener">Sefaria {para + 1}</a>')
        label = f"row {ri}, § {para}, f. {folio(row_leaf[g])}"
        out.append(f'<div class="row" id="l{ri}" data-label="{e(label)}"><a class="ln" href="#l{ri}">{ri}</a>'
                   f'<p class="en">{mark}{fmt_en(r["en"], renum)}</p>'
                   f'<p class="he" lang="he" dir="rtl">{e(r["he"], quote=False)}</p></div>')
    note_rows = "\n".join(
        f'<li id="n{n}"><a href="#r{n}">⚠{n}</a> <span lang="he" dir="rtl" class="he-inline">{e(nt["he"])}</span>'
        f' — {fmt_en(nt["note"], {})}</li>' for n, nt in notes)
    prev = f'<a href="letter-{li - 1:02d}.html" rel="prev">← {li - 1}</a>' if li > 1 else ""
    nxt = f'<a href="letter-{li + 1:02d}.html" rel="next">{li + 1} →</a>' if li < nletters else ""
    pn = f'<span class="pn">{prev}{nxt}</span>'
    l1, l2 = row_leaf[rows[0]["_g"]], row_leaf[rows[-1]["_g"]]
    f1, f2 = folio(l1), folio(l2)
    page = HEAD.format(title=f"{e(title)} — Iggerot Kena'ot") + f"""<header class="chapter">
<nav class="crumb" aria-label="Letters"><span><a href="index.html">All letters</a> · {li} of {nletters}</span>{pn}</nav>
<h1>{e(title)}</h1>
<p class="sub">{fmt_en(ABOUT[li], {})}</p>
<p class="srclink"><a href="{SCAN.format(l1)}">Leipzig 1859, part 3, ff. {f1}{'–' + f2 if f2 != f1 else ''}, on archive.org ↗</a>
· <a href="{SEFARIA}.{a + 1}-{b + 1}?lang=he">Iggeret Kanaut {a + 1}–{b + 1} on Sefaria ↗</a></p>
<details class="about"><summary>About this text</summary>
<p class="meta">{len(rows)} rows (§ {a}–{b} of the Sefaria text). One row is one or a few sentences.
References in <span class="ref">[gray brackets]</span> identify biblical and rabbinic phrases; the biblical ones were
checked by script against the Hebrew Bible. <a class="warn" href="#notes">⚠</a> marks a doubtful reading of the
Hebrew, a probable printing or copying error, a pun or an unresolved abbreviation, explained at the end of the page.
A <b>Sefaria</b> mark opens the same paragraph on Sefaria (the source of the Hebrew text here).
An <b>f.</b> mark stands in the row where a page of the print begins, and opens the scan of that page; the
Scan button shows it beside the text. (The page starts were found from the archive.org OCR of the scan, and are exact
to about one row.)</p>
</details>
</header>
<main>
{chr(10).join(out)}
</main>
<footer id="notes">
<h2>Notes</h2>
<ul class="notes">
{note_rows}
</ul>
<nav class="crumb foot" aria-label="Letters"><span><a href="index.html">All letters</a></span>{pn}</nav>
</footer>
</body>
</html>
"""
    (DOCS / f"letter-{li:02d}.html").write_text(page, encoding="utf-8")
    return len(rows), len(notes)


def index_page(counts):
    sys.path.insert(0, str(ROOT.parent / "openseforim-site" / "tools"))
    import toc
    items = [{"href": f"letter-{li:02d}.html", "n": li, "title": e(LETTERS[li - 1][2])} for li in range(1, len(LETTERS) + 1)]
    contents = toc.render([{"title": None, "sections": [{"label": "", "items": items}]}])
    nrows = sum(c[0] for c in counts.values())
    nnotes = sum(c[1] for c in counts.values())
    page = HEAD.format(title="Iggerot Kena'ot, the letters of the Maimonidean controversy: Hebrew and English") + f"""<header class="home">
<h1><i>Iggerot Kena'ot</i>: Letters of Zeal</h1>
<p class="sub">The letters of the controversy over Maimonides' <i>Guide of the Perplexed</i>, 1232–c. 1290, with an English translation · <span lang="he" dir="rtl">אגרות קנאות</span></p>
</header>
<article>
{contents}

<details class="os-edition"><summary>About this edition: the collection, the method, the Hebrew text, other translations</summary>
<p class="meta">In 1232 Solomon of Montpellier and his students Jonah Gerondi and David ben Saul attacked Maimonides'
<i>Guide of the Perplexed</i> and <i>Book of Knowledge</i>, and won a ban from rabbis of northern France. The
communities of Provence and Aragon answered with bans of their own, and the letters flew between Narbonne, Toledo,
Saragossa, Barcelona and Lunel. The quarrel broke out again about 1286–90, when Solomon Petit agitated in Acre and
Italy. This collection gathers letters, bans and poems from both waves, nearly all on the side of Maimonides. It was
printed as the third part of <i>Kovetz Teshuvot ha-Rambam ve-Iggerotav</i> (Leipzig, 1859).</p>

<h2>Method</h2>
<ul>
<li><b>Rows.</b> The Hebrew has almost no punctuation. Each paragraph is divided into rows of one or a few sentences; the Hebrew of every row is copied unchanged, and a script checks that the rows give back the whole text.</li>
<li><b>English.</b> Close and readable; the ornate rhymed prose (<i>melitsah</i>) is rendered in plain prose, without the rhyme.</li>
<li><b>Allusions.</b> References in gray brackets identify biblical phrases (and some rabbinic ones). Every biblical reference was checked by script against the Hebrew Bible (Sefaria); about 230 loose matches were then read one by one, and 27 were removed and 6 corrected.</li>
<li><b>Notes.</b> ⚠ marks a doubtful reading, a probable printing or copying error (the transcription often confuses ס and ש, ט and ע), a pun or an unresolved abbreviation. The Hebrew is never corrected silently.</li>
<li><b>Translator.</b> The translation is by Gemini 4 Argon (Google), from a brief written by Claude (Anthropic), with the checks and the review of references by Claude; directed by Ezra Brand. {nrows} rows, {nnotes} notes.</li>
</ul>

<h2>The Hebrew text</h2>
<div class="tablewrap">
<table>
<tr><th>Source</th><th>Notes</th></tr>
<tr><td><a href="https://www.sefaria.org/Iggerot_HaRambam%2C_Iggeret_Kanaut">Sefaria</a>, <i>Iggerot HaRambam, Iggeret Kanaut</i></td><td>Transcription of the Leipzig 1859 edition (version "Kobetz Teshuvot HaRambam, 1859", public domain). This is the text used here. Its heading אגרת הרמב"ם before Nahmanides' letter to France is corrected to אגרת הרמב"ן, as in the print.</td></tr>
<tr><td><a href="https://archive.org/details/{IA}">Leipzig 1859 on archive.org</a></td><td>Scan of the University of Toronto copy; part 3 (in Rashi type) is on leaves 257–304. The order and the contents of the Sefaria text were compared with it.</td></tr>
</table>
</div>

<h2>Translations that exist</h2>
<ul>
<li>Abraham Maimonides, <i>Milhamot ha-Shem</i> (letter 18): F. Rosner, <i>Abraham Maimonides' Wars of the Lord and the Maimonidean Controversy</i> (Haifa, 2000).</li>
<li>Nahmanides' letter to the French rabbis (letter 15): C. B. Chavel, <i>Ramban (Nachmanides): Writings and Discourses</i>, vol. 2 (New York, 1978).</li>
<li>The letters of David Kimhi and Judah ibn Alfakhar (letters 2–7): J. Adler, "Letters of Judah Alfakhar and David Kimhi", <i>Studia Spinozana</i> 12 (1996).</li>
</ul>
<p>All three are in copyright, and none was used for this translation. No other translation of the collection was found; this list can be incomplete.</p>
</details>
<p class="powered"><a href="https://www.sefaria.org/" title="The Hebrew text comes from the Sefaria library"><img src="powered-by-sefaria.png" alt="Powered by Sefaria" width="92" height="48"></a></p>
</article>
</body>
</html>
"""
    (DOCS / "index.html").write_text(page, encoding="utf-8")


def work_json(counts):
    w = {"schema": 1, "slug": SLUG, "order": 37, "kind": "translation",
         "title": "*Iggerot Kena'ot*, Letters of Zeal",
         "short_title": "*Iggerot Kena'ot*",
         "title_he": "אגרות קנאות",
         "author": "Letters of the Maimonidean controversy (1232 – c. 1290)",
         "status_label": f"Complete · {len(counts)} letters and documents",
         "start": "letter-01.html", "start_label": "the first letter",
         "summary": "The letters, bans and poems of the controversy over Maimonides' *Guide of the Perplexed*, with an English translation sentence by sentence.",
         "base_edition": {"label": "Kovetz Teshuvot ha-Rambam ve-Iggerotav, part 3 (Leipzig 1859), via Sefaria",
                          "scan_url": f"https://archive.org/details/{IA}"},
         "method": "Row-aligned Hebrew and English; biblical references checked against the Hebrew Bible.",
         "cite": "*Iggerot Kena'ot*, Hebrew text with English translation, ed. Ezra Brand. Open Seforim",
         "url": f"https://openseforim.org/{SLUG}/", "repo": f"https://github.com/openseforim/{SLUG}",
         "licence": {"name": "CC BY-SA 4.0", "url": "https://creativecommons.org/licenses/by-sa/4.0/"}}
    (DOCS / "work.json").write_text(json.dumps(w, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main():
    DOCS.mkdir(exist_ok=True)
    rows = load_rows()
    marks, row_leaf = page_marks(len(rows))
    counts = {}
    for li, (a, b, title) in enumerate(LETTERS, 1):
        mine = [r for r in rows if a <= int(re.match(r"\d+", r["piece"]).group()) <= b]
        counts[li] = letter_page(li, a, b, title, mine, marks, row_leaf, len(LETTERS))
    assert sum(c[0] for c in counts.values()) == len(rows), "rows lost between letters"
    index_page(counts)
    work_json(counts)
    print(f"{len(LETTERS)} letter pages, {len(rows)} rows, {sum(c[1] for c in counts.values())} notes")
    tool = ROOT.parent / "openseforim-site" / "tools" / "postbuild.py"
    subprocess.run([sys.executable, str(tool), SLUG, str(DOCS)], check=True)


if __name__ == "__main__":
    main()
