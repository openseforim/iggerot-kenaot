# Iggerot Kena'ot: is there an open translation? (Step 1 report, 02-Dec-2026)

**Result: no open translation. Only partial translations, all copyrighted, and they cover about 30% of the text.**

## Existing translations

| Sefaria § | Letter | Translation | Open? |
|---|---|---|---|
| §74–§104 | Abraham Maimonides, *Milhamot ha-Shem* | Fred Rosner, *Abraham Maimonides' Wars of the Lord and the Maimonidean Controversy* (Haifa, 2000) | No, in print, copyrighted |
| §53–§56 | Nahmanides to the French rabbis | C. B. Chavel, *Ramban: Writings and Discourses* vol. 2 (Shilo, 1978) | No, in print, copyrighted; from Chavel's own Hebrew text |
| §5–§22 | Radak and Judah ibn Alfakhar, letters | J. Adler, "Letters of Judah Alfakhar and David Kimhi", *Studia Spinozana* 12 (1996) 141–168 | No, copyrighted. **Probable, not confirmed**: I saw only the catalogue record |
| §70–§71 | Hillel of Verona (2 paragraphs) | Sefaria sheet 738620 (user sheet, no licence) | Online, but no licence and too small to use |

- **Sefaria:** Hebrew only. None of the 160 paragraphs has English.
- **Nothing found** in German, French, Spanish, Italian or modern Hebrew. Hebrew editions exist (Chavel, *Kitvei Ramban* 1963; Margaliot's *Milhamot ha-Shem*), but they are not translations.
- **Leads I could not open** (loan-only on Internet Archive; search-inside refused): Silver 1965, Sarachek 1935/1970, Septimus 1982. These studies probably quote or paraphrase passages. They are not full translations.
- Marcus, *The Jew in the Medieval World* (1938, public domain) has no letter from this collection. Its 1305 ban is from the later controversy.

About 70% of the text has no translation in any language that I could find. This includes the Saragossa and Calatayud bans, Bahya, Meir Abulafia, Aaron of Lunel, Hillel of Verona, the Damascus exilarch's ban and the c. 1290 letter (§139–§159).

## Source text

- **Leipzig 1859** (Lichtenberg), part 3: public domain (1859).
- **Sefaria version** "Kobetz Teshuvot HaRambam, 1859": licence **Public Domain** (Sefaria API).
- **Scan:** the NLI page (NNL_ALEPH001362227) shows a bot check from this machine. I used a public copy of the same edition on Internet Archive: `ovetsteshuvothar008800` (University of Toronto copy). Part 3 is on scan leaves 257–304, in Rashi script.
- **Comparison:** I matched each Sefaria paragraph to the scan with letter-class trigrams, because the Rashi-script OCR confuses letters. The result is in `align_scan2.csv`.
  - Sefaria is complete: all 144 paragraphs that are long enough to match were found.
  - Sefaria has the **same order** as the print.
  - Sefaria does **not** include Lichtenberg's preface to part 3 (scan leaves about 252–256).
- **§52:** confirmed as a mislabel. The print (scan leaf 271, page ח) has **אגרת הרמב"ן**. Sefaria's אגרת הרמב"ם is a copying error. §52 is the heading of the letter in §53–§56.
- **Correction to the task text:** the file on disk has **160 paragraphs (§0–§159)**, not 151. Your §52/§53 numbers match this 0-based count. Sefaria's own references are 1-based, so §52 is "Iggeret Kanaut 53" on the site.

## Recommendation

Go on to Step 2. A new open (CC) English translation of the whole collection would be the first one.

- For §5–§22, §53–§56 and §74–§104, translate from the 1859 text **without consulting** Rosner, Chavel or Adler. They are copyrighted, so do not copy their wording.
- Cite these three translations in the reader's introduction.
- Before you start, the owner may want to see Adler 1996 to confirm what it covers.

## Files

- `C:\Users\ezrab\Ezra Brandt\Claude\judaica\iggerot-kenaot\research\iggerot_kenaot_translations.csv`: every item with its URL and licence.
- `C:\Users\ezrab\Ezra Brandt\Claude\judaica\iggerot-kenaot\research\iggerot_kenaot_letter_map.csv`: letters → § ranges → scan leaves. This is a working map; check it before you use it as units.
- `C:\Users\ezrab\Ezra Brandt\Claude\judaica\iggerot-kenaot\research\align_scan2.csv`: paragraph-to-leaf match scores.
- `C:\Users\ezrab\Ezra Brandt\Claude\judaica\iggerot-kenaot\research\scan_leaf0271_heading.png`: the §52 heading in the print.
