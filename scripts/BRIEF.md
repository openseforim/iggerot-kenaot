# Brief: translate one unit of *Iggerot Kena'ot* into English

You translate one unit of *Iggerot Kena'ot* ("Letters of Zeal"), the letters of the controversy over Maimonides'
*Guide of the Perplexed* and *Book of Knowledge* (1230s, with later pieces from c. 1290), as printed in *Kovetz
Teshuvot ha-Rambam ve-Iggerotav*, part 3 (Leipzig 1859). The Hebrew comes from a digital transcription of that print.
The translation goes into an open bilingual reader (Hebrew and English side by side, row by row).

## The text

Most letters are written in *melitsah*: ornamental, often rhymed Hebrew prose built from phrases of the Bible and,
less often, of the Talmud and the liturgy. The writers bend these phrases: they change a letter, cut a verse, or use a
word in a second sense (a pun on a name, an obscene legal pun, a title made into an insult). Other pieces are plain
narrative by the compiler, lists of signatures, and short poems (half-lines are separated by `\`).

The transcription has no punctuation worth trusting, and it has letter errors from the Rashi type of the print:
ס for ש and ש for ס, ט for ע, כ for ב, ר for ד, ח for ה, missing or doubled letters. Do not silently correct: translate
the sense you are sure of and mark the word with ⚠ (see below).

## What to write

1. **Rows.** Split each piece of your unit into rows of one or a few sentences (about 150–450 Hebrew characters; a
   heading, a signature or a half-line pair is a row of its own). Copy the Hebrew of each row **exactly**, character
   for character, from the piece: the rows of a piece, joined with spaces, must give back the whole piece. Never
   leave out, add, reorder or correct Hebrew. Cut only between words.
2. **English.** A close, readable translation of each row: faithful to every clause, in plain modern English prose, not
   archaic and not paraphrase. Keep the tone (praise, irony, insult). Where a pun carries the sense, translate the sense
   and explain the pun in a note. Do not add words for smoothness that the Hebrew does not have, except what English
   needs; put needed additions in [square brackets].
3. **Biblical allusions.** After the English words that render a biblical phrase, write `[cf. Book C:V]` with the
   English book name (Genesis, Exodus, Leviticus, Numbers, Deuteronomy, Joshua, Judges, I Samuel, II Samuel, I Kings,
   II Kings, Isaiah, Jeremiah, Ezekiel, Hosea, Joel, Amos, Obadiah, Jonah, Micah, Nahum, Habakkuk, Zephaniah, Haggai,
   Zechariah, Malachi, Psalms, Proverbs, Job, Song of Songs, Ruth, Lamentations, Ecclesiastes, Esther, Daniel, Ezra,
   Nehemiah, I Chronicles, II Chronicles) and the chapter and verse of the Hebrew Bible (Masoretic numbering). Mark a
   phrase only when at least two distinctive words, or one rare word in its biblical sense, come from that verse
   (never for one common word such as "command", "gift", "pass through", "show favour"). Write the full book name
   from the list above, never an abbreviation, and one verse per bracket. If
   you are not sure of the verse number, do not guess: give no reference. Where a phrase occurs in several verses,
   give one. Talmud, Midrash, liturgy: `[cf. b. Berakhot 28b]`, `[cf. m. Avot 5:20]`, `[cf. liturgy]`, only when sure.
   When the writer changes the verse on purpose (a letter, a word), give the reference and say what was changed in a
   note.
4. **⚠ notes.** For each doubtful point put `⚠1`, `⚠2` … (numbered from 1 within the row) right after the English
   word, and add a note with the Hebrew word(s) in `he` and a short explanation in `note`: a probable letter error and
   the reading you followed ("read לשטן"); an obscure word; a pun; an unresolved abbreviation; a name you could not
   identify. Notes are short (one or two sentences). Use notes, not long brackets in the English.
5. **Names and terms.** One spelling for each person: Maimonides (for הרמב"ם, רבינו משה, "our Rabbi"), Nahmanides
   (רמב"ן, משה ב"ר נחמן), David Kimhi, Judah ibn Alfakhar, Solomon of Montpellier (ר' שלמה מן ההר), Jonah (Gerondi),
   David ben Saul, Meir ha-Levi Abulafia, Bahya ben Moses, Aaron ben Meshullam of Lunel, Hillel of Verona, Abraham
   Maimonides (son of Maimonides), Solomon Petit, Jesse ben Hezekiah (the exilarch). Places in their usual English form
   (Montpellier, Narbonne, Toledo, Ávila, Saragossa, Calatayud, Barcelona, Provence, Catalonia, Aragon, Castile,
   Navarre, Lunel, Acre, Damascus, Safed, Forlì, Ferrara, Ancona, Rome). Book titles in italics: *Guide of the
   Perplexed*, *Book of Knowledge*, *Mishneh Torah*. Keep "R." for רבי/ר'. Translate honorifics briefly ("of blessed
   memory", "may his light shine", "may its Rock preserve it"); keep a known abbreviation as its sense, and mark an
   unknown one with ⚠. "Edom" for the Christian lands: write "Christendom" or "the Christian lands" and note it;
   "Ishmael" for Muslims: "the Muslims".
6. **Report.** One short paragraph: anything you could not do, rows you are unsure of, and the number of ⚠ notes.

Return ONE JSON object (the schema is enforced): `rows` = list of `{piece, he, en, notes}` in text order, where `piece`
is the piece id given with the Hebrew, `notes` = list of `{n, he, note}` (n = "1", "2" … matching ⚠1, ⚠2 … in `en`);
and `report`.
