# *Iggerot Kena'ot* (אגרות קנאות), Letters of Zeal

The letters of the controversy over Maimonides' *Guide of the Perplexed* and *Book of Knowledge* (1230s, with later
pieces from about 1290), as printed in *Kovetz Teshuvot ha-Rambam ve-Iggerotav*, part 3 (ed. A. Lichtenberg,
Leipzig 1859). The Open Seforim reader gives the Hebrew with an open English translation.

<!-- top block: made by openseforim-kit/scripts/readme_top_block.py; edit work.json, not these lines -->
**[Read it at openseforim.org/iggerot-kenaot](https://openseforim.org/iggerot-kenaot/)**

- **Status:** Complete · 21 letters and documents
- **Cite:** *Iggerot Kena'ot*, Hebrew text with English translation, ed. Ezra Brand. Open Seforim, <https://openseforim.org/iggerot-kenaot/>.
- **Found a mistake?** [Open an issue](https://github.com/openseforim/iggerot-kenaot/issues) on this repository.
<!-- end of top block -->

## Status (02-Dec-2026)

| Step | State |
|---|---|
| Research: existing translations, source text | done: `research/SUMMARY.md`, `research/iggerot_kenaot_translations.csv` |
| Units (160 paragraphs → 169 pieces → 45 units, one letter per unit) | done: `data/units.json` |
| Model test (4 models, 4 units, against a reference translation) | done: `PLAN.md`, `data/test/` |
| Translation (Gemini 4 Argon via OpenRouter, $5.19) | done, not yet read by the owner: `data/work/uNN.json` (642 rows, 455 ⚠ notes, 2,602 verse references, 319 flagged for review) |
| Review of the references (226 loose matches read; 27 removed, 6 corrected) and of names | done |
| Reader (Open Seforim): 21 pages, one per letter, folio links to the scan | done: https://openseforim.org/iggerot-kenaot/ |

No open translation of the collection exists. Parts are translated in copyrighted works: F. Rosner (2000) for
Abraham Maimonides' *Milhamot ha-Shem* (§74–§104), C. B. Chavel (1978) for Nahmanides' letter to the French rabbis
(§53–§56), and probably J. Adler (1996) for the Kimhi–Alfakhar letters (§5–§22).

## Sources

- Hebrew: Sefaria, *Iggerot HaRambam, Iggeret Kanaut*, version "Kobetz Teshuvot HaRambam, 1859" (Public Domain),
  read from Sefaria's public export.
- Scan used for checks: Internet Archive [`ovetsteshuvothar008800`](https://archive.org/details/ovetsteshuvothar008800)
  (University of Toronto copy), part 3 on leaves 257–304. The Sefaria text has the same order and is complete; its
  §52 heading reads אגרת הרמב"ם where the print has אגרת הרמב"ן.

## Layout

- `scripts/make_units.py`: Sefaria JSON → `data/he/pieces.json`, `data/units.json`.
- `scripts/BRIEF.md`: the translation brief. `scripts/or_translate.py`: OpenRouter runner with checks.
- `scripts/tanakh.py`: verse lookup on the Sefaria Tanakh (local copy). `scripts/score_tests.py`: test scoring.
- `data/test/reference.md`: reference translation of three test letters.
- `scripts/build_site.py`: builds `docs/` (the reader) and runs the Open Seforim post-build.

Paragraph numbers (§) are 0-based indexes of the Sefaria text (§52 = Sefaria "Iggeret Kanaut 53").

## Licence

Translation and notes: CC BY-SA 4.0 (`LICENSE`). The Hebrew text is in the public domain. Translation by Gemini 4
Argon (Google), from a brief by Claude (Anthropic), with the checks and the review of references by Claude; directed
by Ezra Brand.

## For developers

The pages are built by GitHub Actions on every push and once a day (`.github/workflows/build.yml`, with the shared
build kit [openseforim/kit](https://github.com/openseforim/kit)); `docs/*.html` and `docs/work.json` are not
committed. To preview locally: `py -3.13 scripts/build_site.py` (needs the kit:
`py -3.13 -m pip install -e ../openseforim-kit`).
