# papyri — which verses the papyri copied, and which they used

**Question (Wilson, 2026-11-15/16).** Which verses of the Bible survive in the papyri, century by
century, and which verses did people *use* (in amulets, letters, prayers, school exercises) as
against copy? The answer should come from a script, not from judgment. Untranscribed papyri are a
later goal (a new Kraken papyrus model); this study uses what is already catalogued or transcribed.

**Principle.** As in `usus`: every rule below is fixed in this file before the first run. Nothing is
read by a model. Rules are not tuned after a result is seen; a needed change is dated and logged in
STUDY.md with its reason.

## Data

`~/patrologia/raw/papyri/idp.data` (papyri.info, github.com/papyri/idp.data, CC BY 3.0; credit the
Duke Databank of Documentary Papyri (DDbDP), the Heidelberger Gesamtverzeichnis (HGV), and the
Digital Corpus of Literary Papyri (DCLP) with LDAB/Trismegistos).
- **DCLP** (14,850 records): literary and subliterary items. Each has LDAB metadata, including a
  `term type="overview"` naming contents ("Old Testament; Proverbs 2.9; 3.13-17") and a date
  (`origDate notBefore/notAfter`). About 2,170 carry a transcription.
- **DDbDP** (67,981 texts): documentary papyri, transcribed. Dates, titles and keywords from the
  matching **HGV** record (`idno type="HGV"` = HGV filename).

## Layer A. Copied: the biblical manuscripts (metadata only)

- **Item:** a DCLP record whose overview begins with, or names, a biblical book, and which is not a
  use (Layer B rule below).
- **Parse:** a fixed table of book names (Latin and English forms as LDAB writes them: Mattheus,
  Marcus, Lucas, Johannes evang., Acta Apostolorum, Psalm(i), Genesis, Exodus, Isaias, Jeremias,
  Sapientia, Sirach, Canticum, abbreviations Mt Mc Lc Joh, and so on). After a book name, read
  `chapter.verse(-verse)`, `chapter,verse`, `chapter.verse - chapter.verse`, bare chapters
  `14-18`, and lists separated by `;` or `,`. Zero-padded Psalm numbers (`Psalm 088`) are LXX
  numbering and are converted to Hebrew numbering with `verses_xlang.lxx_psalm`.
  - A passage with verses → verse level. Chapters only → chapter level. A book name only → book
    level. Every item is counted at the finest level it gives; nothing is guessed.
  - Words the parser cannot read are written to `unparsed.tsv`, counted, not hidden.
  - **Detail fixed 2026-11-16 from the overview vocabulary, still before any run:**
    - An ordinal `01`–`04` before or after a book name numbers it (`01 Corinthians`, `Petrus 01`,
      `Esdras 04`). "Kings 01–04" and "Kingdoms" are the LXX Kingdoms: 1–2 → 1–2 Samuel, 3–4 →
      1–2 Kings (the overviews write "01 Kings 2.1-10" for the Song of Hannah). "Samuel" is Samuel.
    - "Ode N" (the biblical Odes) is not a book of the canon here; its parenthetical "(= Daniel
      3.52-88)" or "(Exodus 15)" is parsed as that book. A bare Ode is counted as Odes, book level.
    - `c.v`, `c,v` (no space) and `c. v` are chapter and verse. After a `c.v` item, a comma
      continues with verses of the same chapter (`42.18, 19`); a semicolon starts a new item.
      `c.v - c.v` crosses chapters, expanded with the verse counts of the Greek Bible index.
    - After a bare chapter, comma-and-space starts another chapter (`Mt 14-18, 22-25`), unless a
      number in the next item exceeds the book's chapter count, in which case it is verses of the
      preceding chapter (`Lc 4, 24-25`). A zero-padded Psalm (`047, 12-13`) is always followed by
      its verses.
    - Psalm numbers are LXX. Where two Psalm numbers are given, one in parentheses and differing by
      one (`089 (88)`), the smaller is the LXX number.
    - "passim", "partim", "?" and "fragm." are ignored; "Small prophets", "Prophets", "gospels",
      "epistulae catholicae" and the like count as no book.
- **Version:** the item's language (`langUsage`) and any version named in the overview
  (Peshitta, Harklean, Theodotion, Coptic). Greek is the main table; others reported separately.
- **Date:** `notBefore`–`notAfter`. An item counts in every century its range touches, with weight
  1/n for n centuries. Also a hard flag: **certainly before 400** (`notAfter` ≤ 400). Undated
  items are counted in the totals and in no century. BC dates are kept as negative years.
- **Output:** per verse, the number of manuscripts (weighted by century and in total); coverage
  per book per century (share of the book's verses attested at least once).

## Layer B. Used: Scripture outside the biblical manuscripts

An item is a **use** if it is a DDbDP document, or a DCLP record carrying any of these keywords or
overview words: *amulet, phylakterion, magic, spell, incantation, prayer, liturgy, hymn, school,
writing exercise, letter, homily, sermon, theology, hagiography, commentary, florilegium,
lectionary*. (A lectionary is a liturgical use of the text; it is a use.) Everything else naming a
biblical book is Layer A.

**B-meta (catalogue).** For DCLP uses, the passages the overview names are parsed as in Layer A,
counted per verse with the item's date. This reaches untranscribed amulets ("Psalm 090").

**B-match (transcription).** For every use with a transcription (DDbDP and DCLP), the Greek text is
matched against the Septuagint and Greek New Testament, word 5-grams, with verse identification by
`verses_xlang` (unambiguous grams; parallels in up to 3 verses credited to the canonical-first).
- **Text extraction from EpiDoc** (`div type="edition"`): `<reg>` over `<orig>`, `<corr>` over
  `<sic>`, `<expan>` (with `<ex>`) over `<abbr>`, `<lem>` over `<rdg>`; `<add>` and `<unclear>` kept;
  `<del>` dropped; words split at `<lb break="no"/>` joined.
- **Editors' restorations do not count.** `<supplied>`, `<gap>` and `<space>` become a break that no
  5-gram may cross. Editors restore lost biblical text *from* the Bible, so a match built on a
  restoration would count the editor, not the scribe. (An "as edited" count, with restorations,
  is reported beside it for comparison, never as the main figure.)
- **Normalisation:** accents off and final sigma as in `census_gr._n`; then, on both the papyri and
  the Bible, the itacistic and vowel mergers common in papyri: ει, η, οι, υ → ι (ου kept); ω → ο;
  αι → ε. The same function is applied to both sides before 5-grams are built.
- **Stop rule:** a 5-gram counts only if at least 2 of its words are outside `usus.STOP`
  (normalised the same way).
- **Date:** from HGV (DDbDP) or `origDate` (DCLP), weighted by century as in Layer A.
- **Document type (fixed rule on the HGV title, then keywords; first match wins):**
  - *amulet/prayer:* Amulett, Amulet, Phylakterion, Zauber, magisch, Magic, Spell, Gebet, Prayer,
    Fluch, Curse;
  - *letter:* Brief, Letter, Epistula, Privatbrief;
  - *liturgy/hymn:* Liturgie, Liturgy, Hymnus, Hymn, Lectionar;
  - *school:* Schul, School, Übung, Exercise;
  - *legal/administrative:* Vertrag, Contract, Kauf, Sale, Pacht, Lease, Darlehen, Loan, Quittung,
    Receipt, Eingabe, Petition, Testament, Will, Urkunde;
  - *list/account:* Liste, List, Abrechnung, Account, Konto;
  - otherwise *other*. Unplaced titles are listed, not forced.
  - **DCLP uses** take their type from keywords, first match wins: amulet/prayer (amulet,
    phylakterion, magic, spell, incantation, prayer); liturgy (liturgy, hymn, lectionary); school
    (school, writing exercise); letter; *Christian literature* (homily, sermon, theology,
    hagiography, commentary, florilegium).
- **Output:** each match (item, date, type, verse(s), matched words, strict or only-as-edited);
  per verse, the number of distinct items using it; per type and century, the share of items that
  use Scripture.

## Checks

- **Frozen sample:** 100 B-match spans (seed 20261116), with 8 words either side, written before
  any finding is drawn, so anyone can see what the matching catches.
- **Parser audit:** every unparsed overview fragment, counted.
- **Known traps, reported not fixed:** formulaic Christian phrases in letters ("ἐν κυρίῳ", "εὐχόμεθα")
  are not 5-gram Scripture; the opening of the Lord's Prayer and Psalm 90 LXX (91) are expected to
  dominate amulets; the trinitarian formula (Mt 28:19) is a use, kept and tagged formula, as in
  the canon study's standing rule (formulaic and liturgical uses are tagged, never excluded).

## Output files

`census/copied-verses.tsv`, `copied-books-century.tsv`, `used-matches.tsv`, `used-verses.tsv`,
`used-types-century.tsv`, `sample.tsv`, `unparsed.tsv`. Script `scripts/papyri.py`. STUDY.md.

## Cost

No tokens. Parsing 83K XML files and one Greek Bible index; minutes.

*Frozen 2026-11-16, before any run.*

## v3 rule for B-match (Wilson's ruling 2026-11-16, decided after v1 was read; frozen before v3 runs)

v1 and v2 found mostly shared formulaic language (STUDY section 1). Dates do not separate it: the
documents mostly postdate the books they match. What separates use from shared language is who
wrote the document and how far the match runs. Every v1 match is kept and tagged; none is dropped.

- **use** if the item has a Christian or Jewish mark, or the span is 8 or more words long;
- otherwise **shared language** (tagged, kept in the tables, not counted as use).

**Christian or Jewish marks** (only marks that cannot be pagan):
- in the edition: a `<g>` of type `stauros`, `rho-cross` or `chirho`;
- in the text, before vowel normalisation (accents off): a word beginning χριστ (Christ; the merged
  spelling would also catch χρηστός, so the unmerged text is used), θεοτοκ, τριαδ, μοναχ, μοναστηρ;
- HGV title or keywords: christlich, Kirche, Bischof, Kloster, Diakon, Mönch, Apa, jüdisch, Jude,
  Synagoge (not Priester, Presbyter or Episkopos, which are also pagan offices);
- DCLP: religion term christian or jewish.

Not used: supralines (they also mark numerals); the name Jesus (a common Jewish name);
ἐκκλησία (also a civic assembly).

## Layer A fill: New Testament contents from open lists (2026-11-16; frozen before the run)

STUDY §1 found that LDAB catalogues major codices by book alone (P75 = "Lc Joh"), so verse coverage
from the catalogue is a floor. The INTF *Liste* (NTVMR API) has the contents but states no licence,
so it is not used. Wikipedia's *List of New Testament papyri* (revision 1366826565) and *List of New
Testament uncials* (revision 1354573610), CC BY-SA 4.0, give a contents column for every Greek NT
manuscript; saved in `~/patrologia/raw/papyri/wikipedia/`.

- **Match** a DCLP Layer A record to a list row by its Gregory–Aland number, read from the record:
  "Aland, Repertorium I. Neues Testament N" gives PN; otherwise a CSNTM link `GA_X` gives X (a
  trailing "p" dropped). No match by title or date.
- **Contents:** the list's contents cell, wiki markup removed (links to their text, `<br>` and
  line breaks to ";", references and templates dropped), parsed by the same `parse_overview`.
- **Filled verses = the catalogue's verses together with the list's.** Chapters and books likewise.
  Only Greek New Testament copies (Layer A) are filled; B-meta and B-match are untouched.
- **Both kept:** the catalogue-only tables stay as they are; the filled ones are written beside them
  (`copied-verses-filled.tsv`, `copied-books-century-filled.tsv`, `filled-items.tsv`).
- **Not filled:** the Old Testament. No open contents list for the Septuagint manuscripts was found;
  OT verse coverage remains a floor.

## Parser faults fixed after the first run (2026-11-16; post hoc, logged in STUDY §3)

1. Comma notation: inside a run beginning `c,v`, a dot separates verses of the same chapter, except
   after a range whose end is lower than its start (then chapter.verse).
2. On a record whose overview is biblical, the keyword *letter* (the genre of an epistle) does not
   make it a use.
3. The overview header (before the first `;`) names authors; it counts as books only when the rest
   names no book.
