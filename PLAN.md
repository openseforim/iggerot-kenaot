# *Iggerot Kena'ot*: translation plan (Step 2), 02-Dec-2026

Research (Step 1): `research\SUMMARY.md`. There is no open translation; Rosner (§74–§104), Chavel (§53–§56) and
probably Adler (§5–§22) are copyrighted. The source is the Sefaria text of Leipzig 1859 (public domain), checked
against the Internet Archive scan `ovetsteshuvothar008800` (same order, complete; §52 heading corrected to הרמב"ן).

## 1. Units

`scripts\make_units.py` → `data\he\pieces.json`, `data\units.json`.

- The 160 paragraphs are cut into 169 pieces. A paragraph longer than about 5,850 characters is cut at a word
  boundary into parts of about 4,500 characters (§12, §54, §61, §62, §82, §99).
- The pieces make 45 units, one letter per unit. A long letter has several units of up to about 5,000 characters.
  Headings, signatures and short poems are joined to a neighbouring unit.
- The text has almost no punctuation. The model splits each piece into rows of one to a few sentences and copies the
  Hebrew exactly. The runner checks that the rows give back the piece, ignoring spaces.

## 2. Model test (16 calls, $1.48)

Four units, each sent to four models:
- the three test letters: Radak §5–§8, Bahya §37–§39 and Hillel §65–§69;
- the long letter of Meir Abulafia, §41, which tests the output limit.

The outputs were scored against my reference translation (`data\test\reference.md`; scores in
`data\test\scores.csv`).

| Model (OpenRouter) | $ / 4 units | Hebrew copy | Allusions found (A / B / C) | Letter errors flagged | Notes |
|---|---|---|---|---|---|
| google/gemini-4-argon | 0.43 | exact in 4/4 | 14/17 · 19/21 · 27/35 | 7/7 | Best English. Caught Petit (שליט), the Lev 15:3 pun, Forlì, *rav ha-ḥovel*, החסר. Over-cites single common words |
| google/gemini-4-hydrogen | 0.77 | exact in 4/4 | 13/17 · 20/21 · 25/35 | 6/7 | As good as Argon, but uses 3–6 times more output (reasoning) tokens, so it costs more and is slower |
| google/gemini-3.8-flash | 0.23 | errors in 3/4 (u02 lost half of §5 and §7) | 11/17 · 21/21 · 22/35 | 6/7 | Abbreviated book names against the brief; ⚠ marks without notes |
| google/gemini-3.5-flash-lite | 0.06 | errors in 4/4 | 9/17 · 12/21 · 20/35 | 4/7 | Not usable: Hebrew changed, notes not matched |

Recommendation: **Argon, synchronous**.
- Cost: $0.43 for 13,400 Hebrew characters, which is $0.032 per 1,000 characters. For the whole text (157,700
  characters) that is **about $5**, or about $6–7 with reruns. On average this is about $0.11 per unit and $0.24 per
  letter (21 letters).
- Flash would cost about $2.50, but it breaks the Hebrew, and it finds fewer allusions.
- Batch mode would halve the price, but the earlier batches did not start (memory note).

The brief was tightened after the test: no reference for one common word, full book names, one verse per bracket.

## 3. Full run (needs the owner's OK: about $5–7)

```
py -3.13 -I scripts/or_translate.py --all --model google/gemini-4-argon --workers 6 --max-cost 8
```

- The output is `data\work\uNN.json`, one file per unit.
- The run can resume: units that are done are skipped.
- The log goes to `logs\or_translate_*.log`.
- The run stops at a 401, 402 or 403 answer from OpenRouter.
- The runner checks each unit: the Hebrew, ⚠ against its note, and each cited verse against the Tanakh on disk.
- A unit that fails the Hebrew check is run again.

## 4. Review pass (Claude Code, no API cost)

Use the `judaica-text-review` skill, unit by unit or by subagents of about 5 units each:

- Every reference marked WEAK by the runner is checked with `scripts\tanakh.py` and kept, corrected or removed.
  In the test, about 15% of Argon's references were WEAK. Most are a looser echo, and some are wrong.
- Missed allusions: search the key phrases with `tanakh.py find`. For Talmud and Midrash, use the corpora in
  `corpora\sefaria\` (Bavli, Mishnah, Midrash).
- Letter errors: look at the scan leaf (IA `ovetsteshuvothar008800`, leaves 257–304, from
  `research\align_scan2.csv`) before keeping a reading. The transcription's ס/ש and ט/ע errors are corrected in a ⚠
  note, not silently in the Hebrew.
- Names and the style rules of the owner's Weiss review (one spelling per name; Edom → Christendom; book titles in
  italics).

## 5. Reader (model: `weiss-dor-dor`, `tahkemoni`; checklist `openseforim-site\NEW_READER.md`)

- Repo folder: `C:\Users\ezrab\Ezra Brandt\Claude\judaica\iggerot-kenaot` (this folder). The slug will be
  `iggerot-kenaot`, published as `openseforim/iggerot-kenaot`.
- Pages: one page per letter (21 letters). Each page has rows of Hebrew and English, ⚠ notes at the foot, and a
  scan link at each printed page start (IA leaf; printed page from the scan's running heads).
- `scripts\build_site.py` writes `docs\` and `docs\work.json`, and ends with `tools\postbuild.py`.
- Sentence pairs: the method of `weiss-dor-dor\data\seg\AGENT_BRIEF.md`. Rows are already short, so most pairs
  are 1:1.
- Introduction page:
  - the controversy;
  - the collection and the 1859 edition;
  - the existing translations (Rosner, Chavel, Adler);
  - how this edition was made;
  - credit: "by Claude (Anthropic), directed and reviewed by Ezra Brand".
- Site: add the slug to `WORKS`, run `citation_files.py`, `build.py` and `tools\check_downloads.py` (0 problems).
- Weiss vol. 5, part 119, cites this collection: link it to the new reader after publication.
- Licence: CC BY-SA 4.0 for the translation. The Hebrew is public domain (Sefaria version "Public Domain").

## 6. Questions for the owner

1. OK to spend about $5–7 on the full Argon run?
2. Should a new translation be published only after your review of the text? (The checklist says the owner approves
   new translation text.)
3. Companion pieces: a blog post, a background page, an index of people and places. Do you want each one, and when?
4. Should `research\` (the Step 1 report) go into the public repo, or stay local?
