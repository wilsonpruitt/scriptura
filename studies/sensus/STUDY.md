# `sensus` — de Lubac's four senses, counted

Started 2026-11-09. The design is `../../PLAN.md` section 5 (rulings S1–S4, stages A–G); this file
is the Study's working record. Amend rulings by number there, not here.

## 1. The question

Henri de Lubac argued from thousands of hand-picked passages that the fathers and the medievals
read Scripture in four senses that are really one movement. What does every exposition in the
Latin and Greek fathers show when it is read against that claim?

## 2. Layers

- **Used:** the PL TEI (`~/patrologia/sources/pl/tei/`, 5,276 files) and its works index
  (`~/patrologia/data/cc-pl-index.json`); the PG tome-author table
  (`~/patrologia/data/pg-tome-authors.json`, tome level only).
- **Produced so far:** a PL locator, volume and column to work (`data/pl-locator.tsv`,
  `data/pl-columns.json`; 5,204 works across all 217 volumes). Any project that has to turn a
  "PL 76, 843" into a text can use it. And the de Lubac ledger, below.

## 3. Stage A: de Lubac's footnotes as a ledger

### 3.1 The edition in hand (answers PLAN section 8, item 1)

*Exégèse médiévale: les quatre sens de l'Écriture*, Aubier (the "Théologie" series), French, all
four volumes, as Internet Archive scans of the Claremont School of Theology copies, each with an
OCR text layer. Wilson supplied them 2026-11-09; the originals are still in `~/Downloads`.

| file | volume | cited here as | printed pages | PDF pages |
|---|---|---|---|---|
| `em1.pdf` | Première partie, tome I (1959) | I/1 | to 366 | 378 |
| `em2.pdf` | Première partie, tome II (1959) | I/2 | 373–710 (continuous with I/1) | 352 |
| `em3.pdf` | Seconde partie, tome I (1961) | II/1 | to 562 | 574 |
| `em4.pdf` | Seconde partie, tome II (1964) | II/2 | to 552 | 570 |

His list of abbreviations is at I/2 pp. 683–5 (journals and collections, not patristic works), with
a supplement at the end of II/1. The index of proper names for Part I is at I/2 pp. 687–710, and
for Part II at II/2 pp. 517–552.

⛔ **The book is in copyright** (de Lubac died in 1991). The PDFs and the extracted text live in
`sources/`, and the Latin he quotes in `working/`; both are listed in `.gitignore` and neither is
ever published or pushed. The ledger is pointer-only: where he cites a passage is a fact, and his
words are not stored. `cited_as` (his abbreviated author and work) and `raw` (the reference as
printed) are working columns; review them before any export.

### 3.2 Method (all computation, no model tokens)

Run in this order from `studies/sensus/`. Use `python3 -I`, because the text comes from downloaded
files.

1. `scripts/pl_locator.py` builds the locator from the TEI `<pb n="0473A"/>` marks.
2. `scripts/harvest_refs.py` reads the four text files page by page. It maps each PDF page to its
   printed page from the running head, finds the footnote zone, splits it into notes, and takes
   every reference in three forms:
   - **explicit**: `(PL, CVII, 406 BC)`;
   - **bare**: `(CXCVIII, 1046 B)`. De Lubac drops the siglum freely, above all in Part II;
   - **column only**: `(312-4)`, a number with no volume.
   Roman numerals are repaired where the OCR damaged them (`CXCVIIL`, `XXKVI`), and each repair is
   flagged. A bare reference takes its series from the last siglum before it in the same note, so
   a bare number after `CCL` is not counted as Migne. A column-only reference takes its volume
   from an earlier reference in the same note, and only if the column lies inside that same work.
3. `scripts/verify_quotes.py` runs the one check that tests everything at once. Where de Lubac
   prints the Latin before the reference (about a quarter of the references), that Latin should
   stand in the TEI at that column. A match confirms volume, column and work together.
4. `scripts/summarize.py` writes `ledger/SUMMARY.md`.

### 3.3 What the harvest found (2026-11-09)

Full tables in `ledger/SUMMARY.md`. In short:

Numbers as of the harvest fix after the pilot (3.6), 2026-11-09:

- **9,011 references in the ledger:** 4,347 PL with the siglum, 3,627 PL with it dropped, 641
  column-only with the volume carried, 322 PG, 74 bare references that belong to another series.
  (The first harvest found 7,690. The pilot showed it dropped every column after the first in a
  list such as "(PL, LIV, 290 A, 311 B)", plus some damaged numerals; 3.6.)
- **8,304 of the 8,615 PL references resolve to a work** in the TEI: 347 author headings, 1,225
  works, 197 of the 217 volumes.
- **The quote check confirms 1,604 of 1,860 at the column (86%).** By form: explicit 88%, bare 85
  to 87%, carried 78%. Another 31 stand in the same work at a different column, which is either an
  OCR digit error or a slip of de Lubac's; the rest were not found. List items carry no quotation;
  95% of them resolve to a work, and 83% to the same work as the item before.
- **A first reading map already exists.** Gregory the Great and Rupert of Deutz lead (546 and
  507), then Augustine, Jerome, Rabanus, Bede, Hugh of St Victor. By the author's death, 36% of
  the resolved references are twelfth-century and 16% ninth-century.

### 3.4 What the ledger does not yet hold (read before quoting any number above)

1. **The map undercounts everyone he cites from a critical edition.** Origen is the clearest case:
   he is central to the book and nearly absent from the table, because de Lubac cites him by page
   of the Berlin edition, and those references fall in the column-only residue. Augustine and
   Jerome are undercounted for the same reason (Corpus Christianorum). The author table is a map of
   his *Migne* references only until item 2 is done.
2. **Column-only residue: 2,252 references with no volume** (679 with a band letter, so surely
   Migne; 1,573 bare numbers that may be a Migne column, an edition's page, or a folio). They are
   in `ledger/colonly.tsv`. Assigning each to a work takes a reader with the note in view; the
   pilot did it reliably (3.6).
3. **About 600 ledger references need a look at the printed page:** 53 unreadable
   volume numerals, 222 columns absent from the TEI (some are Migne's prefatory matter, which
   Corpus Corporum does not carry; some are OCR), 31 low volume numbers that may be a modern
   work's "(II, 164)", and the 256 that failed the quote check.
4. **5,300 resolved references have no quotation to check.** Their error rate is unmeasured. The
   quote check bounds it loosely: at most 14% of checked references failed, and some of those are
   mismatched quotations, not wrong references.
5. **Note numbers are approximate.** The OCR loses some note numerals; 514 references have no note
   number and others may be off by one. Page numbers are sound (1,623 of 1,878 read from the
   running head, the rest from the offset).
6. **A known trap, flagged and not yet settled:** a bare "(XXXVIII, 123)" may be Corpus
   Christianorum 38 and not PL 38. The `ccl_collision` column marks the candidates. The list of
   CCL volumes behind it was written from memory and needs checking against a catalogue.
7. **Rules that were tried and thrown out.** Carrying a volume across notes on the same page:
   the quote check confirmed 29% (60 of 207), so the rule was removed.
8. **Upstream data, flagged and left:** the works index dates "Guillelmus abbas" to 1268, which
   looks wrong for William of Saint-Thierry; 405 references sit under undated headings
   ("Auctor incertus"). Pseudonymous works sit under the heading Migne gave them.
9. **PG references are resolved to the tome only.**

### 3.5 What stage A still owes, and what it costs

The plan asks for the *claim each passage is cited for*. That, and items 1 to 3 above, need a
reader, so they are one model pass over the book and a **hard stop**:

- **The pass:** each of the 1,622 pages that carry notes, read once, with that page's ledger rows
  beside it. For each note the reader returns (a) corrections to the harvested references, (b) the
  work and volume for each column-only reference, checked against the locator afterwards, and (c)
  what the passage is cited for, in the record form below.
- **Estimated burn, corrected by the pilot:** the pilot measured about 6,000 input and 3,200 output
  tokens per page at Opus 5.5, effort high (output includes thinking). Over 1,622 pages that is
  about 9.7M in and 5.2M out for one coder, about **$145 at Opus 5.5 ($4/$20), about $73 with the
  Batch API**. Sonnet 5.5 would be half that. The first estimate (3M / 0.8M) left out thinking and
  the ledger rows sent with each page. Chapter VI is dense in notes, so the average page may be
  cheaper. One-shot per-page work, so it goes through the direct API, not agents.
- **Before the pass, a pilot on one chapter** to settle the record form. Proposed form, for Wilson
  to rule on:

  ```
  { ref_id,                  // the ledger row
    role,                    // example | theory | vocabulary | history | other
    senses: [],              // the senses de Lubac says are in play, in his order (S1)
    authorLabel,             // the source's own term if he quotes it, verbatim (S2)
    scripture,               // refKey of the verse under exposition, or null
    cited_for }              // one line, our words, none of his
  ```

  `role` matters because many of his references are not examples of a reading at all: they attest
  a word, state the theory, or establish a date. Only `example` rows can serve as the gold set for
  stage D.
- **Blind control:** two independent codings of the pilot chapter before the volume run, per the
  rule in PLAN section 4.

### 3.6 The pilot (2026-11-09)

I/2, chapter VI, "Les noms des sens bibliques" (PDF pp. 9–60; 50 pages carry references).
Two independent codings, coder A and coder B, both Claude Opus 5.5 at effort high, neither shown
the other's output. Script `scripts/pilot_read.py`; agreement `scripts/pilot_agree.py`; outputs,
agreement table and disagreements in `working/pilot/` (gitignored: they echo his reference
strings). The ledger as the coders saw it is kept in `working/pilot/ledger-at-pilot/`, because the
row ids changed when the harvest was fixed. Cost: 600,710 input and 325,380 output tokens,
**$8.91** for both codings.

- **Agreement is high where the field is factual.** Role: kappa 0.91 over 447 rows. Verdict on the
  harvested reference: 99%. Kind of a column-only number: kappa 0.98. Volume and work assigned to
  column-only rows: 86%. Scripture verse: 95–96%.
- **Agreement is lower where the codebook is silent:** senses 86–87%, the source's own label
  81–85%. The disagreements are about convention, not reading; 4 below.
- **The coders corrected 25–28 harvested references** (OCR volumes, misparses) and threw out 1–3.
- **The harvest was undercounting.** Each coder listed about 230 references the harvest missed,
  about 100 of them PL with volume and column. Located causes: the columns after the first in a
  list; a list after a bare reference; OCR "W" and split numerals ("XXXWVIII", "XXX VIII"); "8o"
  for 80; arabic volumes ("(184, 706 C)"); a lost comma. All fixed in `harvest_refs.py`, with the
  quote-check rates unchanged. The fixed harvest catches about 80 of the 100. One bad rule was
  caught on the way: allowing a list after a bare reference first read "(CCL, 40, ...)" as PL 201.
  Series sigla are now barred from being read as numerals.
- **The role mix of this chapter:** vocabulary 46%, theory 23%, other 16%, example 14%, history
  1%. Expected for a chapter on the names of the senses; it says nothing yet about the book.

**Rulings the pilot needs (Wilson), before the full pass:**

1. **A definition of allegory** ("one thing said, another meant"), or a reading that sets the
   letter aside to reach the figure: senses `[letter, allegory]` (the movement, per S1) or
   `[allegory]` alone? The coders split on this more than on anything else.
2. **Pagan allegory** (Homer, the Stoics, myth), cited for contrast: code its senses, or leave
   senses empty because no scripture is being read?
3. **The source's label:** every term it uses ("secundum litteram; allegorica; spiritus"), or only
   the term for the sense in question? Verbatim form, or lemma?
4. **"Spiritual" versus a named sense:** when the source says *spiritualiter* and de Lubac glosses it
   as allegory, which is recorded: the source's word (`spiritual`) or his gloss?

### 3.7 The pilot rerun with R1–R7, and the Part I pass (2026-11-09)

Same chapter, two blind Opus 5.5 codings, effort high, through the Batch API: **$5.75**. Output
in `working/pilot2/`. Against the first pilot: senses 86% → 91% (harvested rows) and 87% → 93%
(column-only); label 81–85% → 86–89%; role kappa unchanged at 0.91. New fields: stance 98–100%,
allegory kind 92–96%, `term_differs` 94–95%. The gate Wilson set (kappa ≥ 0.85, senses ≥ 90%) passed.
Measured cost with the R1–R7 codebook: about $0.0575 a page on Batch.

**Part I pass, one coder, submitted 2026-11-09:** I/1 whole and I/2 chapters VII–IX, 528 pages,
about $30 (batch `msgbatch_01GmCd7s2sMhRBgEkskmzrwb`, output `working/partI/A/`). I/2
chapter X (PDF pp. 257–352, 59 pages) was held for credit margin, then run 2026-11-10: ✅ 59/59
pages, **$2.91** (432K in, 204K out; batch `msgbatch_01GPybvXqjvctnJTqC92j9vw`). Part I is now
complete: 7,875 claims rows; cross-check agree 525, differ 61. Part II: see below.

**Part II pass, 2026-11-10** (Wilson refilled credit): II/1 and II/2, all 984 pages with citations,
one batch (`msgbatch_016p8KXM3aw5Z7XYfteaA2XM`), Opus 5.5 high, codebook R1–R7. ✅ 984/984 pages,
**$39.16** (6.94M in, 2.53M out; under the $57 estimate). `ledger/claims-partII.tsv`, 9,166 rows,
51 dropped by the reader; `ledger/READING-MAP-partII.md`. Part II reaches past the PL into the
13th–16th centuries (Erasmus, Roger Bacon, Lefèvre, Gerson, Ficino), so 179 aliases went into
`data/author-aliases.tsv` (mostly `hand`; 17 modern scholars). Cross-check now agree 1,009, differ
62 (Part I: 528 / 58). Still unmatched: 503 rows under 511 names, mostly single mentions.
Part II examples lead with Rupert (144), Augustine (125), Joachim (100); 12th century 35%.

**Part I pass, returned 2026-11-09:** all 528 pages with valid JSON, **$27.73** (3.97M in, 1.98M
out). `scripts/merge_pass.py partI A` writes **`ledger/claims-partI.tsv`: 7,195 coded rows**
(harvested 4,062, column-only 1,260, references the reader found that the harvest missed 1,873).
41 harvested rows came back uncoded (`working/partI/dropped-A.txt`). The reader corrected 413
harvested references (10%) and threw out 17.
- Roles: vocabulary 1,801, other 1,690, example 1,570, theory 1,476, history 675.
- **1,563 examples** (readings of a text), 918 with a verse key. Movements: letter > allegory 356,
  spiritual 288, allegory 263, letter > spiritual 160, tropology 153, allegory > tropology 89; the
  full four-step letter > allegory > tropology > anagogy only 20.
- **The critical-edition hole is visible:** among examples the reader coded from column-only and
  missed references, Origen leads (about 147), then Jerome and Augustine. Among examples resolved
  through the PL: Rupert 68, Gregory 66, Rabanus 57, Bernard 47, Augustine 44, Bede 40.
- One coder only: no agreement figure for Part I beyond the pilot's.

**Clean-ups, no tokens (2026-11-09):** `scripts/enrich_claims.py partI` (run after
`merge_pass.py`) rewrites the claims file with:
- **Locations resolved:** every PL location the reader supplied goes through the locator: 333
  missed references, 202 column-only rows, 325 corrected harvest rows; 21 columns not in the TEI.
- **Authors normalized:** the reader's 716 free-text names map to the Corpus Corporum headings
  (`scripts/authors.py` + `data/author-aliases.tsv`, about 240 aliases). Authors outside the PL
  index get a Latin heading and a death year marked `hand` (general knowledge, unchecked). Left:
  278 rows of a long tail of names used once or twice, 469 with no author, 24 modern scholars
  (excluded from the map).
- **Cross-check:** where both exist, the locator's author agrees with the reader's in 483 of 528
  (91%). The 45 that differ are mostly real attribution questions (Pseudo-Richard vs Hugh,
  *Glossa* vs Anselm of Laon) and some wrong reader volumes; they are flagged `loc_vs_reader =
  differ`, and the locator's author is kept.
- **`ledger/READING-MAP-partI.md`:** in Part I, **Origen leads the examples** (161), then
  Augustine 86, Rupert 79, Gregory 75, Jerome 68, Bernard 66, Rabanus 65, Bede 57. By century,
  examples are 36% twelfth-century, 13% fifth, 12% third (almost all Origen), 11% ninth. The
  Migne-only table (3.3) had Origen nearly absent: the reader pass is what puts him back.

### 3.8 Cheaper models tested on the pilot chapter (2026-11-09)

Sonnet 5.5 (coder S) and Haiku 5.5 (coder H), effort high, the same codebook, one Batch coding
each of I/2 ch. VI: **$1.12 and $0.22**. Each was scored against both Opus codings; the Opus-vs-Opus
agreement (A vs B) is the ceiling. `working/pilot2/agreement-{AB,SA,SB,HA,HB}.md`.

| field | Opus vs Opus | Sonnet vs Opus | Haiku vs Opus |
|---|---:|---:|---:|
| role (kappa) | 0.91 | 0.79–0.81 | 0.66–0.68 |
| senses | 91% | 79–80% | 70–71% |
| allegory kind | 92% | 87–88% | 74–76% |
| stance | 98% | 78–79% | 88% |
| source's label | 86% | 69–70% | 59–64% |
| work for column-only rows | 89% | 72–74% | 72% |

Sonnet's stance gap is systematic (it calls 153 rows `reported` where Opus calls about 65), so a
prompt note might close that one; the senses gap, the field the Study exists for, is the larger
and is not one pattern. Haiku is cheap but well below. **Result: Opus stays the coder.** Mixing
models across the book would put a 10-point consistency step at the boundary.

## 4. Codebook and rulings

S1–S4 in PLAN 5.2. Study rulings R1–R7 below, all approved by Wilson 2026-11-09: R3–R6 are his
rulings on the pilot (3.6); R1, R2 and R7 are the allegory definition he asked to have fleshed out.
The coder's prompt carries them as codebook "R1-R7 2026-11-09".

**The senses** (the medieval distich de Lubac starts from: *littera gesta docet, quid credas
allegoria, moralis quid agas, quo tendas anagogia*):

| code | what the passage reads in the text |
|---|---|
| `letter` | what happened or was said; includes a figure of speech when the source or de Lubac counts it with the letter |
| `allegory` | what the things and events signify of Christ and the Church: what to believe |
| `tropology` | what they signify for the soul's conduct: what to do |
| `anagogy` | what they signify of the last things: where we are headed |
| `spiritual` | an undivided spiritual sense, when none of the three is named or meant |
| `other` | a sense outside the scheme (say which in `cited_for`) |

**R1. Allegory has a kind.** Every row whose senses include `allegory` takes `allegory_kind`:
- `in_factis`: the thing or event told signifies another (Augustine's *in facto, non in verbo*;
  Ambrose; Bede). Senses `[letter, allegory]`: the letter is the first step of the movement (S1).
  This is the Christian allegory of de Lubac's thesis, and the default for a narrative.
- `in_verbis`: a figure of speech, words saying one thing and meaning another (the grammarians'
  trope). Senses `[allegory]`, no history to pass through; but `[letter]` alone if the source or
  de Lubac counts the figure with the letter.
- `mythic`: pagan allegory of myths (Homer, the Stoics; physical or moral). Senses `[allegory]`.
- `letter_denying`: allegory that abolishes or bypasses the letter. Senses `[allegory]`.
- `unspecified`: the word is used without showing which.
**R2. Stance.** Every row takes `stance`: `endorsed`, `rejected` or `reported`, the cited
source's stance toward the reading it names. Origen censuring letter-denying allegory is
`[allegory]`, `letter_denying`, `rejected`; it is not an empty sense list.
**R3. Pagans are coded** like anyone else: senses as read, `scripture` empty.
**R4. The source's label records all its terms** for the sense, verbatim as printed, separated
by "; ".
**R5. Senses use de Lubac's term.** `term_differs` is true when the source's own word names a
different sense, or one outside the scheme (*mystice*, *spiritualiter*, *anagoge* where he says
allegory). The word itself is in the label (R4).
**R6. A compound naming one sense is one sense:** *spiritalis allegoria*, *mystica allegoria* →
`[allegory]`, both words in the label.
**R7. A figurative reading with no sense named** (the breasts of the Song as preachers) is coded
by the table above, confidence at most medium.

## 5. Ledger

`ledger/refs.tsv` (one row per reference: de Lubac's tome, page, note; series, volume, column,
band; work, author and year from the locator; status), `ledger/quote-check.tsv`,
`ledger/colonly.tsv`, `ledger/notes.tsv`, `ledger/pages.tsv`, `ledger/SUMMARY.md`.

## 6. The finding

None yet. Stage A's own finding will be the reading map: which authors and centuries carry his
argument, and which he passed over. It could come out otherwise than the Migne-only table
suggests, because the critical-edition citations are not yet in it.

## 7. Outputs owed

Scholarly and pastoral, as in PLAN 5.4. Nothing is published from this Study yet.

**Attribution layer (2026-11-10).** Every claims row now carries `author_printed` (the heading the
PL prints), `author_alt` (the other candidate) and `attrib_status`: `ruled` where
`data/author-rulings.tsv` chose de Lubac's attribution, `open` where Wilson has not ruled. Open
cases live in `data/attributions-open.tsv` and count under a joint heading until a confirmation
pass settles them. First open case: **Haymo of Halberstadt / Haimo of Auxerre**, 121 rows (38
examples), counted as "Haymo (Halberstatensis / Antissiodorensis)". Wilson: keep both, confirm
later. Both died in the 9th century, so the century tables do not depend on it. The confirmation
pass is `attrib_status != ''` in any claims file.

## 8. Stage B: the vocabulary census (2026-11-10)

`scripts/census.py` (no tokens, 21 s) over all 5,276 PL TEI files, 87.1M words. Output in
`census/`: `CENSUS.md` (totals, variants, core terms per million words by century, formulas),
`terms-by-work.tsv`, `terms-by-century.tsv`, `formulas.tsv` (each place with volume, column and a
Latin snippet; the PL is public domain).

- **Terms.** The plan's starter list, opened to 36 terms in five families (L, A, T, N, S). Each is
  graded `core` (technical: *allegorice, tropologia, anagoge, ad litteram, spiritualiter*…) or
  `broad` (common words that often name a sense: *historia, littera, figura, mysterium,
  sacramentum, typus, mysticus, moralis, spiritualis*; read as upper bounds). **Frozen by Wilson 2026-11-10 at 41 terms**: added
  *iuxta/secundum historiam* (838), *mystica intelligentia / mysticus sensus* (410), *sensus moralis /
  moralis intelligentia* (195), *parabolice* (98), *allegorizare* (48), *theoria* (303) and
  *theorice* (8), the last two filed under S as the bridge to the Greek census. *littera,
  sacramentum, mysterium* stay counted but never enter rates or the formula test.
- **Stated formulas:** three or more of L, A, T, N within 60 words, from core terms plus
  *historia*. 269 places on the frozen list (251 before); 85 name all four. Hugh of St-Victor leads (26), then Rabanus (18),
  Honorius (12). Spot-checked hits: Cassian, *Conl.* XIV.8 (PL 49, 962 C); Eucherius, *Formulae*
  (PL 50, 728 B); Bede, *De schematibus* (PL 90, 185 B); Guibert, *Quo ordine sermo* (PL 156, 25 D).
- **Shape, first read.** The technical vocabulary jumps in the 8th–9th centuries (Bede, the
  Carolingians: *mystice* 128 per million words in the 8th century against 15 in the 7th) and is
  densest in the 12th by volume (111 of the 269 formulas). Centuries after the 13th hold under 0.5M
  words in the PL and their rates mean nothing.
- **Variants.** *spiritalis* against *spiritualis*: 36% *spirit-* overall. *intellegentia*
  barely occurs (14 files): Corpus Corporum's text is normalized ("Classical Latin orthography" in
  every header), so that variant cannot be studied from this text.
- **Limits.** Migne's editorial matter is counted with the work it sits in. Authors and years come
  from the PL locator, so the century table carries the PL's attributions (11.4M words undated).
  A formula is a co-occurrence, not yet a read statement of theory: stage D reads them.

## 9. Stage D, first pass: what the stated formulas say (2026-11-10)

The 269 census formulas (section 8), each with ~1,900 characters of Latin, read twice blind by
Opus 5.5 (codebook F1 in `scripts/formulas_read.py`; batches `msgbatch_01FBLL9ztfRs7ygfXss3VrYG`,
`msgbatch_01McYKndsv3pMMcx24SFzJjF`; **$6.32** for both, estimate was $10–16). Merged by
`scripts/formulas_merge.py` → `ledger/formulas-coded.tsv`, `ledger/FORMULAS.md`.

- **Agreement:** kind 257/269 (kappa 0.93); scheme (senses in order of first mention)
  250/269; stated number 265/269 once 'quatuor' = 4; authority 258/269.
  - The 12 kind splits were ruled by one recorded rule (R-kind): a passage that states the
    number of senses or defines one is theory.
- **What the 269 are:** 132 theory, 68 list, 62 application, 5 quotation, 2 false hits. So
  the census's co-occurrence test finds a statement of theory about half the time.
- **The schemes:** L-A-T-N is the most common of 137 (36); L-A-T has 23.
  - Gregory's L-T-A order appears 4 times, and L-T-A-N 4 times.
  - 45 passages state "four" and 33 "three".
- **Earliest four-fold statements in the PL:** Cassian (*Conl.* XIV.8, PL 49, 962 C; order
  history, then tropology, allegory, anagoge), then Eucherius (*Formulae*, PL 50, 728 B), then
  Bede. The canonical L-A-T-N order is first stated by Bede (*De tabernaculo*, PL 91, 410 B),
  then Amalarius and Rabanus.
- **Authorities invoked:** Gregory (7) and Augustine (5) lead. **Figures:** Jerusalem 28
  passages; the four feet of the tabernacle table 5.
- **Caveats:** this is the PL only, and only what the census window catches. A scheme laid out
  over a longer passage, or stated with terms outside the frozen list, is missed. Authors carry
  the PL's attributions (Haymo is open; see the attribution layer).

## 10. Stage D, second step: the formulas against de Lubac (2026-11-10, no tokens)

`scripts/formulas_vs_lubac.py` matches the 269 formulas against de Lubac's PL citations by
volume and column (±1 column). Ledgers: `ledger/formulas-vs-lubac.tsv` (one row per formula),
`ledger/lubac-theory-vs-census.tsv` (one row per de Lubac theory citation) and
`ledger/lubac-theory-misses.tsv` (one row per miss, with its cause).

**Census → de Lubac.** Of the 132 theory formulas:
- de Lubac cites 96 for theory and 12 for another role;
- 5 more are cited for theory by the same author within 10 columns (Lyra's prologue: he cites
  113, 28; the formula is 113, 33 C);
- 8 belong to authors he cites for theory without a PL column (Eucherius among them);
- **11 he does not cite at all:**
  - F002 Bruno Carth., 152, 957 C
  - F006 Radulfus Ardens, 155, 1899 A
  - F022 Hildebert, 171, 681 A (the four-legged table)
  - F039 anon. (Hugh?), 175, 664 B
  - F080 anon., 177, 1196 D
  - F094, F095, F097 Wolbero, 195, 1035–1150
  - F195 anon. (Cassiodorus?), 70, 1077 B
  - F217 Sedulius, 103, 155 D
  - F269 Atto, 134, 433 C

  These are candidates, not findings yet. The anonymous ones may sit in his apparatus under an
  attributed name, and he may cite another edition. A reader confirms them before any of them is
  called something de Lubac missed. The table figure (F022, F039, F080) he does know: he cites it
  in Rabanus on Chronicles, 109, 449.

**De Lubac → census.** He has 1,843 PL theory citations (1,360 distinct loci). The census's
three-sense window can only be asked about the ones where he says three or more senses are named.
Of those, **222 of 440 (50%) land on a census formula**. For two-sense and one-sense citations the
figures are 9% and 13%, as expected, since the census never looked for them.

**Why the census misses the other 218** (172 loci, re-read at the TEI with the census's own term
list; the first test a locus passes is its cause):

| cause | loci | citations |
|---|---:|---:|
| window: formula-grade terms for 3 of L/A/T/N in the columns, never within 60 words | 20 | 27 |
| broad: reaches 3 within 60 words once moralis, mysticus, littera… count | 42 | 60 |
| S: reaches 3 once the spiritual family counts as a sense | 19 | 25 |
| wide: reaches 3 only within 200 words | 17 | 21 |
| no terms: under 3 families anywhere in the three columns | 64 | 71 |
| no text: the column is not in the TEI | 10 | 14 |

So about half the misses (98 loci) are a rule of the census: admitting broad terms, the S family,
or a wider window would find them. The cost is precision, which the 269 currently do not
pay. The 64 "no terms" loci are where de Lubac reads a scheme the vocabulary doesn't name:
- figures: the three modes of cooking the sacrifices, four casks in a cellar, shadow / image /
  truth, the threefold coming of Christ;
- or his column is off. A sample shows at least one locator error: "Cyprianus, 4, 464" is
  Irimbert's *In Ruth* in Pez, *Thesaurus* IV, read as PL 4. This is the stage A locator; flagged,
  not chased.

A vocabulary census over this corpus can find stated formulas. It cannot find figured ones. Those
are de Lubac's own contribution, and the ledger is the only place they are counted.

## 11. The Latin Origen: PG 12–14 (2026-11-10, no tokens)

**Text.** Tesseract 5, `lat+grc` at 300 dpi, over 2,632 pages (`scripts/pg_latin_ocr.py`).
`scripts/pg_latin_clean.py` then:
- keeps the Latin lines;
- rejoins hyphenated line ends;
- repairs the systematic errors (ae read as z/x, c/e, n/u, rn/m) only where the repair is a PL word
  (lexicon: every form occurring twice in the PL TEI, `sources/pl-lexicon.txt`);
- assigns PG columns from the running heads (column = 2 × page index + the windowed mode of the
  offsets; spot-checked at 587, 991 and 1699);
- tags each page **Latin-only** (the ancient translations: Rufinus, Jerome, the old Latin Matthew
  series) or **bilingual** (Greek with Migne's facing Latin, i.e. early-modern humanist
  translations).

**94–95% of Latin words are PL words** (about 3% by rule). The residue is 5–6%, so counts are a
lower bound; the sense terms are long and survive OCR well. Front matter (the roman-paginated
prefaces) and index pages are excluded. They are the editors' own Latin: Delarue summarises Origen
as "Triplex est scripturae sensus, litteralis, moralis, et mysticus seu allegoricus". Migne's
footnotes cannot be separated cheaply and remain; the residual *litteralis* (1.3 per 100K, a word
Rufinus does not use) is the trace of them.

`scripts/pg_census.py la|bi` → `census/pg-terms-{la,bi}.tsv`, `census/pg-formulas-{la,bi}.tsv`.
Per 100K words:

| term | Latin-only (862K words) | humanist (606K) | PL, cent. 2–5 |
|---|---:|---:|---:|
| iuxta/secundum litteram | **13.6** | 3.0 | 1.8 |
| spiritualiter | **11.6** | 6.1 | 5.6 |
| allegoria | **7.0** | 3.0 | 1.4 |
| spiritualis intelligentia | **5.0** | 0.5 | 0.9 |
| allegoricus | 5.0 | 1.2 | 0.7 |
| moraliter | **2.6** | 3.1 | 0.2 |
| iuxta/secundum historiam | 2.2 | 2.5 | 1.0 |
| tropologia | 0.7 | 2.1 | 1.1 |
| anagoge | 0.3 | **3.1** | 0.6 |

**Findings (provisional):**
- **The ancient Latin Origen speaks in two levels, letter against spirit**, and far more densely
  than the Latin Fathers of his own centuries: *secundum litteram* 7.5×, *spiritualis
  intelligentia* 5.5×, *allegoria* 5×, *moraliter* about 13×. If Latin spiritual exegesis learned
  its vocabulary somewhere, these translations are a prime candidate. That is de Lubac's thesis,
  now with a rate.
- **The technical names are rare in the ancient translations** (*anagoge* 0.3, *tropologia*
  0.7, below the early PL) and common in the humanist Latin of the Greek works (*anagoge* 3.1,
  *tropologia* 2.1). The Greek Origen used ἀναγωγή and τροπολογία. Rufinus and Jerome mostly
  rendered them as *spiritualis intelligentia* and *moraliter*. This is a translator's effect, to be
  checked against the Greek (G3).
- **Only 4 stated formulas** (three or more of L/A/T/N within 60 words) in the ancient
  translations, 2 in the humanist ones. Origen's scheme is not stated in the medieval terms; it is
  carried by the letter/spirit pair and by figures, as in section 10.
- **The Greek side, first look** (2026-11-10). The Greek lines of the 1,083 bilingual pages of PG
  13–14 (Tesseract `grc`, not Kraken: 350K Greek words, normalized without accents; a lower bound)
  give these rates per 100K words: ἀναγωγ- **12.6**, τροπολογ- **10.3**, ἀλληγορ- 7.4, θεωρ- 61.4,
  ἱστορ- 32.6, πνευματικ- 10.3, σωματικ- 7.7. Against *anagoge* 0.3 and *tropologia* 0.7 in the
  ancient Latin translations, **the Greek Origen uses the technical names some 15–40 times as
  often.** The contexts are his own usage ("κατὰ δὲ τὴν ἀναγωγήν", "πρὸς ἀναγωγήν", "τροπολογεῖ",
  "ἀλληγορητέον"). The translator's effect holds at this grain. Caveat: the Greek and the Latin are
  mostly different works (the Greek Matthew and John commentaries and the Jeremiah homilies,
  against Rufinus's Genesis–Judges, Song and Romans). **The decisive test is a work extant in
  both:** the Jeremiah homilies (Greek, and Jerome's Latin of part of them), set side by side.
- **The Jeremiah parallel** (`scripts/jeremiah_parallel.py`). PG 13 prints Greek beside Jerome's
  own Latin for 11 homilies ("Interprete S. Hieronymo", "Eodem interprete"; pp. 145–237, 67
  pages, 25K Greek words). The others carry the editor's 18th-century Latin. **In Jerome's homilies
  the Greek has no ἀναγωγ- or τροπολογ- at all** (Tesseract `grc`; to be confirmed on Kraken). All
  four ἀναγωγή pages are in homilies with the editor's Latin, and he keeps *anagoge*. So this
  parallel cannot decide the translator's effect: where Jerome translated, Origen did not use the
  technical names. Next parallels with an ancient Latin beside surviving Greek: the Matthew
  commentary, where the *vetus interpretatio* overlaps Greek tomes 12–17, and the Luke homilies
  (Jerome) against their Greek fragments. **Confirmed on Kraken** (run landed 2026-11-10, 1,083
  pages in ≈5 h, raw/kraken/origen-pg013, -pg014): Jerome's 67 pages, 26.7K Greek words, no
  ἀναγωγ-, τροπολογ- or ἀλληγορ-; only λέξις/ῥητόν 19, ἱστορ- 7, πνευματικ- 7, θεωρ- 5.
- **Kraken Greek rates** (accent-insensitive, per 100K words). PG 13 (216.7K words): ἀναγωγ- 12.9,
  τροπολογ- 17.1, ἀλληγορ- 5.1, θεωρ- 41.1, ἱστορ- 31.8, πνευματικ- 54.9, μυστικ- 10.2. PG 14
  (156.7K, mainly John): ἀναγωγ- 10.2, τροπολογ- 1.9, ἀλληγορ- 8.9, θεωρ- 88.1, ἱστορ- 34.5,
  πνευματικ- 74.7. Tropology is a Matthew word; in John Origen says θεωρία and πνευματικός.
  (2026-11-16: with repeated scan pages dropped, PG 13 is 211.4K words; ἀναγωγ- 25 = 11.8,
  τροπολογ- 36 = 17.0. PG 14 loses no page. See usus STUDY section 3 on the repeated pages.)
- **The Matthew parallel: the decisive test** (`scripts/matthew_parallel.py`). PG 13 pp. 521–830
  (293 pages, tomes 10–17) print three layers on one page: Origen's Greek, the humanist Latin facing
  it, and below both, under "VETUS INTERPRETATIO", the ancient Latin of the same passage. Greek
  82.7K words (Kraken), humanist 66.5K, vetus 87.9K (Tesseract). Page-level counts:

  | | Greek | humanist Latin | ancient Latin |
  |---|---:|---:|---:|
  | ἀναγωγ- / *anagog-* | 6 | 4 | **0** |
  | τροπολογ- / *tropolog-* | 21 | 17 | **0** |
  | ἀλληγορ- / *allegor-* | 7 | 6 | 7 |
  | θεωρ- / *theori-* | 35 | 7 | 0 |
  | *moral-* | – | **0** | **26** |

  **The ancient translator never writes *tropologia* or *anagoge*; he writes *moraliter*.** The 21 τροπολογ-
  fall on 18 pages; 14 of them have *moral-* in the vetus block; the humanist on those
  pages keeps *tropologia*, and never writes *moral-* anywhere in the span. ἀναγωγή is rendered by
  paraphrase, once also by *moraliter intelligere* (p. 658, "εἰς αὐτὰς ἀναγωγῆς" → "secundum
  historias moraliter intelligere"). *Allegoria* alone is carried over by both.
  **So the translator's effect is real and has a direction:** the Latin West received Origen's
  τροπολογία as the *moral* sense. This is the root of the medieval *tropologia = moralis* and its
  displacement of Origen's broader use (any figurative reading). It also qualifies section 11's
  rates: the low *tropologia* in the ancient Latin Origen is the translators' word choice, not
  Origen's scheme. Caveats: page-level, not aligned; Tesseract Latin; the vetus's date is disputed
  (5th–6th c.) and is not Rufinus or Jerome.
- **The Greek term list, FROZEN by Wilson 2026-11-10** (`scripts/census_gr.py`; proposal counted on
  373K words of Origen and 245K of six other Kraken works). It mirrors the Latin list: families L, A,
  T, N, S; tiers core/broad; the same formula rule. Core: L κατὰ/πρὸς τὸ ῥητόν, τὴν λέξιν, τὴν
  ἱστορίαν, σωματικῶς; A ἀλληγορ-, τροπικῶς/-ώτερον, μυστικῶς/-ώτερον, τυπικ-, συμβολικ-,
  παραβολικ-; T τροπολογ-, ἠθικ-; N ἀναγωγ-; S πνευματικῶς, κατὰ τὸ πνευματικόν, νοητῶς, θεωρία.
  Broad: ἱστορία, ῥητόν, λέξις, γράμμα (singular), σωματικός; μυστικός, μυστήριον, τύπος, σύμβολον,
  αἴνιγμα, ὑπόνοια, σκιά; ψυχικός; βαθύτερον, πνευματικός, νοητός. Wilson's four rulings:
  σωματικῶς core L (Greek-only, no *carnaliter* in the Latin list); τροπικῶς core A, not T (it is
  *figuraliter*, any figure); βαθύτερον broad S; ψυχικός broad T (Pauline uses). Left out on purpose:
  παραβολή (the Gospel parables), ἀνάλογον, νοητέον, the verb θεωρεῖν, διάνοια.
- **The Greek census, first run** (raw Kraken, 9 works, 618.9K words; `census/gr-terms.tsv`,
  `gr-formulas.tsv`). **Two stated formulas, both Origen, both L+A+N**, about 5 per million words
  against the PL's 3.1: so not rarer, but different in kind. In both, allegory and anagogy are one
  thing named twice: "τηρουμένης τῆς κατὰ τὰ γενόμενα ἱστορίας τὴν ἐπὶ τὰ πνευματικὰ ἀπταιστον
  ἀναγωγήν … ἀλληγορούμενα" (PG 13 p. 456, Matthew); "τὰς κατὰ ἀναγωγὴν ἀλληγορίας τῶν
  ἀναγεγραμμένων ἱστοριῶν" (PG 14 p. 110, John). None names tropology with the others; none names
  four. Two-family windows in Origen: letter + allegory 21, letter + anagogy 11, letter + tropology 5,
  and the spiritual names with each other 9 (A+T 4, A+N 4, N+T 1). **Origen's working scheme is a
  pair, the letter against one higher reading, which he calls allegory, anagogy or tropology
  interchangeably.** The four-name grid is not in his Greek; the Latin West built it, and the
  Matthew parallel shows one step of the building (τροπολογία → *moraliter*). Outside Origen, the
  six later works (Maximus, Dorotheus, Moschus, Sophronius, Procopius) have no formula and almost
  no T or N terms (ἀναγωγ- 2, τροπολογ- 0). Kraken PG in volume order will widen this.

- PatroLLM triage, planned for the census windows, is not needed at this grain. Six formula
  windows can be read by eye, and the term counts are lexicon words, not the real-word residue
  where the scorer helps.

## 12. The Greek in volume order: PG 1–11 (2026-11-12, no tokens)

Kraken over whole volumes (`~/patrologia/htr/pg-volumes.sh`, ruling G2), counted by
`census_gr.py` with the lexicon line filter (section 11). PG 9 (Clement, the rest of the *Stromata*),
PG 12 and PG 15 have since been read and counted (2026-11-13). Rates are per
100K Greek words; counts are lemma-stem hits, not readings.

| | words | ἀλληγορ- | τροπολογ- | ἀναγωγ- | θεωρία | συμβολικ- |
|---|---:|---:|---:|---:|---:|---:|
| PG 1 (Apostolic Fathers) | 96K | 0 | 0 | 0 | 0 | 1.0 |
| PG 2 (Clementina etc.) | 157K | 11.5 | 0 | 0 | 1.3 | 1.3 |
| PG 3 (Ps-Dionysius) | 165K | 1.8 | 0 | **63.6** | 76.3 | 26.0 |
| PG 4 (Ps-Dionysius, scholia) | 122K | 8.2 | 0 | 16.4 | 46.6 | 37.6 |
| PG 5 | 64K | 0 | 0 | 3.1 | 0 | 0 |
| PG 6 (Justin and others) | 233K | 3.4 | 1.3 | 1.3 | 7.7 | 2.1 |
| PG 7-1 (Irenaeus, Greek parts) | 46K | 6.5 | 0 | 2.2 | 4.3 | 4.3 |
| PG 8 (Clement of Alexandria) | 171K | **24.5** | **0** | 0.6 | 14.6 | 4.1 |
| PG 10 (Greg. Thaumaturgus, Hippolytus …) | 140K | 0.7 | 0 | 2.1 | 13.6 | 1.4 |
| PG 11 (Origen, mostly *Contra Celsum*) | 256K | 14.1 | 12.9 | 3.1 | 5.5 | 3.5 |
| PG 13 (Origen on Matthew) | 216K | 5.1 | 17.1 | 13.0 | 7.4 | 4.6 |
| PG 14 (Origen on John) | 156K | 9.0 | 1.9 | 10.2 | 9.0 | 3.2 |

The volume labels are the main contents. Page-level attribution comes from the running heads
(`~/patrologia/htr/pg-heads.py`, 2026-11-12): every page's printed head is read by Tesseract, which
gives the work title and, after a fitted map, the Migne column (OCR evidence, cited "col. ≈N").
`census_gr.py` now prints both for every formula.

**Clement uses allegory more than Origen, and means something else by it; but the rate is the
*Paedagogus*.**
- **Rate.** PG 8 has 42 ἀλληγορ- in 171K words (24.5; 41 once a duplicated page is removed),
  against Origen's 5.1 (Matthew), 9.0 (John) and 18.6 (*Contra Celsum* proper, pp. 301–850, 172K
  words). And **Clement has no τροπολογ- at all**; Origen has 33–36 in PG 11 and PG 13 (repeated scan pages dropped).
- **Form.** Clement's are almost all verbs, and 4 of 42 are nouns (ἀλληγορία/-αν). Origen's
  *Contra Celsum* has 17 nouns of 32. In Clement the subject of the verb, or the thing allegorized,
  is Scripture, the Word or a biblical author: "the Word allegorizes us as lambs" (p. 142); "Paul,
  allegorizing, names it milk" (p. 160); "pleasure is allegorized as the serpent" (p. 120); "Egypt
  is allegorized as the world" (p. 370). **For Clement, allegory is what the text does** (it speaks
  in figures). In *Contra Celsum* it is what readers do: τοὺς ἀλληγοροῦντας, "those who
  allegorize", and ἀλληγορίαν ἐπιδέχεσθαι, "to admit an allegory". Only one Clement hit is
  method-shaped (p. 581: heretics who take "what was said by allegory" straight).
- **By work** (running heads): *Paedagogus* 28 in 54K words (**52.1**); *Protrepticus* 3 in 24K
  (12.3); *Stromata* I–IV 10 in 83K (12.0); one more on an editorial page. **Outside the
  *Paedagogus*, Clement's rate (12) sits between Origen's commentaries (5–9) and *Contra Celsum*
  (18.6).** So the high volume rate is one work, and much of it one theme: *Paedagogus* I's
  argument that Scripture calls believers children, lambs and milk (pp. 139–191). What survives
  the split is the *form*, not the rate: the verb with the text as subject, and no τροπολογία.
- **The test, PG 9 (2026-11-13): the form holds, and the rate rises where the subject is the hidden
  sense.** The books are counted by Migne's column ranges, using the running-head map, because the
  heads misread VI as V. The results:

  | | words | ἀλληγορ- | per 100K |
  |---|---:|---:|---:|
  | *Stromata* V | 23K | 14 | **61.3** |
  | *Stromata* VI | 26K | 7 | 27.0 |
  | *Stromata* VII | 22K | 4 | 18.4 |
  | *Stromata* VIII | 7K | 0 | 0 |
  | *Stromata* V–VIII | 77K | 25 | 32.3 |

  - **Book V outruns the *Paedagogus* (52.1).** Book V is the one on symbol and enigma.
  - **The form is the same:** 20 of the 25 are verbs or participles (ἀλληγορεῖται alone 6×) and 5
    are nouns.
  - **τροπολογία never appears in the *Stromata*.** PG 9 has it twice, neither in a work securely
    Clement's: once at col. ≈715 in the *Eclogae propheticae*, which Migne prints among the doubtful
    works, and once at col. ≈1545 in the Greek index.
  - **Correction to the line above:** Clement's rate is not one work. It follows the topic. It is
    high where he argues about how Scripture speaks (*Paedagogus* I, *Stromata* V) and low
    elsewhere (*Stromata* I–IV 12.0, VII 18.4, VIII 0).
  - **The habit is Clement's:** the verb with the text as subject, and no τροπολογία.
  - PG 9 and PG 12 have no formula windows, and neither does PG 15.

**PG 11: five formula windows, all in *Contra Celsum*, all pairs again.** Celsus's mentions
(κελσ-) run pp. ~300–850, and 32 of the volume's 36 ἀλληγορ- and 33 of its 33 τροπολογ- fall
there (13 and 14 of them in pp. 551–600, book IV on Genesis). The windows:
- p. 351 (I.18): Celsus, "accusing the history of Moses, blames those who tropologize and allegorize
  it" (αἰτιᾶται τοὺς τροπολογοῦντας καὶ ἀλληγοροῦντας). The second window on the page adds
  ἠθικοὺς λόγους, "moral discourses", set beside laws: a genre, not a sense.
- p. 556 (IV.45): Celsus on Lot's daughters, "neither examining it according to the letter nor
  searching it by anagogy" (οὔτε κατὰ τὸ ῥητὸν … οὔτε κατὰ τὴν ἀναγωγήν), and then "the
  tropology of the place".
- p. 559 (IV.49): the histories "written with tropology as their aim" (ὡς σκοπῷ τροπολογίας),
  against Celsus's "not such as to admit an allegory".
- p. 561 (IV.51): Numenius "sets out a story about Jesus … and tropologizes it"; writings "that
  contain allegories".

**In every window the higher names are synonyms.** "Tropologize and allegorize" is one charge;
anagogy and tropology on p. 556 are one reading set against the letter. τροπολογία in Origen's
Greek is figurative reading in general, used of pagan myth as of Moses; in none of these windows is it the moral sense.
That confirms section 11 from a second work: Origen's scheme is letter against figure, and the
moral *tropologia* is the Latin translators' (PG 13's vetus: τροπολογία → *moraliter*).

**The picture so far, PG 1–14.**
1. Before Origen, ἀλληγορ- is the common name (PG 2, 7, 8), and in Clement it is a figure of
   speech in the text.
2. **τροπολογία is older than Origen: Justin has it.** All three PG 6 hits are in the *Dialogue
   with Trypho* (c. 160; running heads, cols ≈605, 739, 777): "if we are at all experienced in
   tropology" (εἰ τροπολογίας ἔμπειροι); Christ is called a stone "in parable" and Jacob and Israel
   "in tropology" (ἐν τροπολογίᾳ); and Trypho's side, "the words do not admit tropology, as the
   sophists try to expound them". In Justin it is figurative naming, Christ named under a figure,
   the same general sense Origen uses. Clement, between them, never uses it. Origen makes it a
   working term; the moral sense is still the Latin translators' (section 11).
3. ἀναγωγή is light everywhere but in Origen's commentaries (10–13) and Ps-Dionysius (63.6 in PG
   3), where it is the ascent, beside θεωρία and συμβολικῶς.
4. No Greek window so far names four senses. All 8 three-name windows name one higher reading
   twice. The 7 in Origen are above. **PG 4 p. 290 is not Dionysius: it is the scholia** (running
   heads: "S. Maximi scholia in Epp. S. Dionysii", col. ≈567, on the Letters; Migne prints the
   scholia as Maximus's, much of them now given to John of Scythopolis). The scholiast paraphrases
   the letter's point: "what is said symbolically or historically in Scripture has not bare history
   but life-giving perfection … showing that anagogy and allegory must be taken up"
   (ἀναγκαίως τὴν ἀναγωγὴν καὶ ἀλληγορίαν παραλαμβάνεσθαι). One reading, two names, against bare
   history.

**PG 16–19 (2026-11-14): no formula windows. τροπολογία turns up where Origen is being argued
over.** The rates below are per 100K Greek words.

- **PG 16 (1–3) and PG 19 (Eusebius, *Chronicon*):** τροπολογ- 0. ἀλληγορ- reaches only 1.3 in
  PG 19.
- **PG 17, Huet's *Origeniana* and the supplement to Origen's exegetica: τροπολογ- 7 (8.3).** Six
  of the seven are Origen's Greek as Huet quotes it.
  - col. ≈147, *Excerpta in Psalmos*: "I know, by tropology, many rivers of Egypt…"
  - col. ≈909, on "the lamp of the body is the eye": τροπολογικῶς the body is taken of the soul.
  - col. ≈1069: "to be led up to tropology (ἀναγεσθαι ἐπὶ τροπολογίαν) we did not teach first;
    we received it from wise men above."
  - Here the term is a reading that *leads up* (ἀνάγεσθαι), the same move Origen elsewhere calls
    anagogy.
- **PG 18, Eustathius of Antioch, *De engastrimytho contra Origenem*: all 5 τροπολογ- in cols.
  ≈655–659.** Every one is hostile.
  - Origen "tropologized the doings of Isaac and Rebecca" (ἐτροπολόγησε).
  - He "tries to tropologize" the stoning narrative, and so "falsifies the gospel letter".
  - He "overturned everything by tropologies" (ἅπαντα τροπολογίαις ἀνέτρεψε).
  - The earliest anti-Origenist polemic in the corpus so far (c. 330) uses τροπολογία, not
    ἀλληγορία, for the thing it attacks. By then the word names Origen's method, and it is used
    pejoratively.
- **Picture:**
  - Justin uses τροπολογία neutrally.
  - Origen owns it: 37 in PG 13 and 33 in PG 11.
  - Clement never uses it.
  - Eustathius throws it back.
  - The term's career so far runs through Origen. Watch for it in the Antiochenes (Diodore,
    Theodore, PG 33, 66) and in the Origenist controversy (Epiphanius, PG 41–43).


**PG 20–21, Eusebius (2026-11-14).**
- **PG 20** (*Historia ecclesiastica*, *Vita Constantini*): 0 τροπολογ- and 5 ἀλληγορ-.
  κατὰ τὴν λέξιν (27×) is the historian's, not the exegete's.
- **PG 21** (*Praeparatio evangelica*): one window, at the proem of book II (col. ≈91). The ancient
  theologians, he says, "referred nothing to physical tropologies (εἰς φυσικὰς … τροπολογίας), did not
  allegorize (ἀλληγορεῖν) the myths about the gods, but kept the stories on the bare letter
  (ἐπὶ μόνης … τῆς λέξεως)."
  - τροπολογία is again figurative reading in general, a synonym of ἀλληγορεῖν, set against
    λέξις/ἱστορία. That is Origen's use in *Contra Celsum* IV (section 13), here applied to pagan
    physical allegory.
  - It is still a pair, not a third sense.
  - The volume's 38 ἀλληγορ- (15.5/100K) sit in the same discussions of myth.
  - Its ἠθικός (18×) is ethics as a branch of philosophy, not a sense of Scripture.

## 13. De Lubac's PG citations against the Greek (2026-11-14)

This section tests de Lubac's PG references against what the Greek says. It names him and cites his
references as *EM* volume, page and note, so that any step can be checked against his own text.

**Method**
- **Raw material.** *Exégèse médiévale* cites PG 322 times; the citations were harvested in Stage A.
  Until now they stopped at "PG tome, column", because the resolver knew only PL.
- **Placement** (`scripts/pg_refs_check.py`, no tokens):
  - The running heads of every PG page are now mapped to Migne's columns
    (`~/patrologia/data/pg-heads/`).
  - With that map, the 206 references that fall in tomes already read by Kraken were placed on their
    page and in their work.
- **Reading.** 68 of the placed references fall on pages where Migne prints Greek beside his Latin.
  Each was read with the Greek (Kraken) and the Latin (Tesseract) of the cited page and its two
  neighbours, by Opus readers working only from those pages.
  - Each reader recorded how the Latin renders the sense terms.
  - Each also recorded whether de Lubac's point stands on the Greek.
  - These are model readings of OCR text; quote them as "read by machine, to be checked".
- **Correction.** The four *Selecta in Threnos* references at *EM* I/2 419 n. 2 are printed
  "PG XIV". The work stands in PG XIII, and the running heads there confirm it, so they were re-read
  in PG 13.

**Results** (references whose point could be tested)

| de Lubac's point… | refs |
|---|---:|
| holds on the Greek | 43 |
| holds partly | 7 |
| holds only on Migne's Latin | 2 |
| not found at the cited column (garbled or slipped citation) | 5 |

- **Not counted above:** 11 more references have no coded claim to test, but the passages were read.
- **Migne's Latin:** faithful in 34, loose in 20, shifts the sense in 5. 9 have no Greek to compare,
  mostly Rufinus' Latin, where the Greek is lost.

**1. His Greek citations stand.** Where he quotes or paraphrases the Greek, the Greek bears him out,
often word for word.
- *EM* I/1 43 n. 5, "secundum anagogiae leges" (PG 13, 620 B): the Greek of the *Selecta in Threnos*
  is κατὰ τοὺς τῆς ἀναγωγῆς νόμους.
- *EM* I/2 419 n. 10, "il faut nécessairement admettre l'allégorie et l'anagogie" (PG 4, 568 D,
  the scholia on Dionysius, Ep. 9):
  - the Greek is ἀναγκαίως τὴν ἀναγωγὴν καὶ ἀλληγορίαν παραλαμβάνεσθαι;
  - the census found the same window independently (section 12, PG 4 p. 290).
- *EM* I/2 419 n. 6 (PG 11, 1108 B, *Contra Celsum* IV.49): he quotes ταῖς ἱστορίαις ὡς σκοπῷ
  τροπολογίας γεγραμμέναις and calls Migne's Latin "bien traduit". It is.
  - The Latin puts *ut allegoriis explicarentur* for σκοπῷ τροπολογίας.
  - So Origen's τροπολογία here is figurative reading in general, interchangeable with ἀλληγορία, and
    not the moral sense (compare section 12, PG 11).

**2. Where his point rests on Migne's Latin, the Latin is not the Father's.** Two references rest on
words the Greek does not have, both in a modern facing translation.
- *EM* II/1 107 n. 1 (PG 13, 545–6 D, *Selecta in Jeremiam*): *perverse in fide sentientes*. The
  Greek is the neutral τῶν ἑτεροδόξων; "perverse" is the translator's.
- *EM* II/1 342 n. 4 (PG 12, 1014 B, the homily on the witch of Endor): *secundum historiae
  seriem* and *sensu mystico ac recondito*. The Greek has κατὰ τὴν ἱστορίαν and κατὰ τὴν ἀναγωγήν.
- In both, the Latin is a modern version of a text whose Greek survives, not an ancient Latin
  Origen. The vocabulary de Lubac draws on there belongs to the translator, and no medieval reader
  could have inherited it from Origen.

**3. Migne's Latin turns Greek ἀναγωγή into the Latin "spiritual sense".** The pattern appears in
every work read so far.
- **ἀναγωγή** becomes *spiritalis sensus* or *mysticus sensus*:
  - *Sel. in Ez.* PG 13, 821–2 C (*EM* I/2 432 n. 8; I/2 493): "ἔχει καὶ τὴν ἀναγωγὴν κατάλληλον"
    becomes *convenientem etiam spiritalem sensum habet*, and τὰ νοητά becomes *spiritalia*;
  - PG 13, 813 C (*EM* I/2 418): κατὰ τὴν ἀναγωγήν becomes *secundum mysticum sensum*;
  - *Sel. in Ps.* PG 12, 1125 C (*EM* I/2 418): πρὸς ἀναγωγήν becomes *secundum spiritalem sensum*.
- **Origen's plain πρὸς διάνοιαν** ("as to the meaning") in the *Selecta in Threnos* (*EM* I/2 419
  n. 2) becomes *ad sublimiorem sensum* (609 A), *mystice* (616 C) and *spiritaliter* (652 B).
- **Where Origen names the method itself, the Latin calques it:** *per anagogen* (616 C),
  *anagogice* (608 D), *secundum anagogiae leges*.
- **Pagan allegory is Christianized or renamed:**
  - *Sel. in Ez.* PG 13, 799 A (*EM* I/2 514 n. 5): those skilled in the ἀναγωγή of Greek myths
    and of "so-called mythical theology" become men who *gentilium fabulas … profanam theologiam ad
    sensus spiritales trahant*.
  - Tatian, PG 6, 853 B (*EM* I/2 465 n. 8): Metrodorus turning everything εἰς ἀλληγορίαν becomes
    *ad physiologiam revocans*.
- **The term "anagogy" is sometimes de Lubac's own framing.** Of the future age in *Sel. in Ps.*
  22:5 (PG 12, 1264 A, *EM* I/2 631 n. 2), the Greek has μέλλων αἰών and θεωρία but not ἀναγωγή.

**What this means for the study**
- **The Greek Fathers' own distinction is two-level:** ῥητόν/λέξις/ἱστορία against
  ἀναγωγή/διάνοια/θεωρία. That agrees with the census (sections 11–12): pairs, not quaternities.
- **The Latin translations re-express the higher term in the vocabulary of the medieval Latin
  tradition.** A reader who knows the Greek Fathers only through Migne's Latin will find the Latin
  "spiritual sense" in them already.
- **Where de Lubac quotes the Greek, he is exact.** Where he quotes Migne's Latin, he sometimes
  inherits the translator's vocabulary as the Father's.
- **The ancient Latin translations differ.** The surviving Latin of Rufinus and Jerome belongs to the
  history de Lubac traces. The early-modern facing versions in Migne do not.
- **Still to come:** the remaining 116 PG references (PG 20 onward, largest PG 93 with 17) will be
  placed and read as Kraken reaches their tomes. The per-reference readings are kept in the local
  ledger (`ledger/pg-greek-check.tsv`).

## 14. Outside Migne: the same terms in classical and early Greek (2026-11-14, no tokens)

**Question.** Is the vocabulary of the senses Christian, or did the Fathers inherit it from pagan
and Jewish allegory?

**Corpus.** Perseus `canonical-greekLit` and OGL `First1KGreek`, both clean TEI and CC BY-SA 4.0,
cloned to `~/patrologia/raw/greek-classical/`.
- 1,822 works by 371 authors, one edition per work.
- Each author is sorted by name into pagan, Jewish, Christian, or Byzantine compilation (scholia,
  the Suda, lexica).
- Greek words by class: pagan 20.2M, Christian 7.5M, Jewish 0.95M, Byzantine 3.0M. (Corrected
  2026-11-15: the first run counted Aelius Aristides and Dio Chrysostom as Christian. The fix moved
  about 0.5M words and left every finding standing. Corrected again 2026-11-16: `Arius` in the
  Christian pattern also caught the Stoic doxographer Arius Didymus, 21K words; he is now pagan. No
  rate in the table below moves at the precision shown.)

**Method.** `scripts/census_classical.py` uses the frozen lexicon and formula rule of `census_gr.py`,
without the OCR filter. It writes `census/classical-authors.tsv`, `classical-formulas.tsv` and
`classical-kwic.tsv`; the last holds every ἀλληγορ-/τροπολογ-/ἀναγωγ-/ὑπονοι- hit with its CTS
reference.

**Validation.** The 8 formula windows found in the Christian texts are the windows the Kraken census
found in Migne:
- *Contra Celsum* I.17 and IV.45, 48 and 51;
- *Comm. in Jo.* VI (PG 14, col. ≈205);
- *Comm. in Mt.* X.14 (PG 13, col. ≈867);
- *Praep. ev.* II proem (PG 21, col. ≈91).

The census on raw Kraken text recovers what clean critical texts give. The PG 4 scholia window is
missing only because those scholia are not in these corpora.

| per 100K words | pagan | Jewish | Christian | Byzantine |
|---|---:|---:|---:|---:|
| ἀλληγορ- | 0.5 | 4.6 | 4.1 | 4.4 |
| τροπολογ- | 0.005 (1 hit) | 0 | 1.4 | 0 |
| ἀναγωγ- | 2.4 | 1.2 | 1.6 | 1.2 |
| συμβολικ- | 0.7 | 5.3 | 1.4 | 0.4 |
| τροπικῶς | 0.1 | 1.2 | 1.9 | 1.2 |
| κατὰ τὴν λέξιν | 2.1 | 0.3 | 3.1 | 1.0 |
| formula windows | 0 | 0 | 8 | 0 |

**1. τροπολογία is a Christian word, and Origen's.**
- **Pagan Greek: one hit in 20.2M words.** Chrysippus (SVF II 910, as transmitted): Athena's
  attributes are explained "so that it may be tropologized (τροπολογῆται) and said that Athena is
  φρόνησις". That is Stoic physical and ethical allegory of myth, the use Eusebius has at *Praep.
  ev.* II.
- **Philo: none.**
- **Christian texts: 106,** of which Origen has 82. The rest are Eusebius (9), the NT catenae (10),
  Justin (3), Clement (1) and Epiphanius (1).
- This agrees with the PG run (sections 12–13): Justin uses τροπολογία in passing, Origen makes it
  his, Clement avoids it, and Eustathius turns it against Origen. The word comes into exegesis with
  Origen, from a Stoic verb for figuring a myth.

**2. Pagan ἀλληγορία is concentrated, and it is a trope, not a sense.**
- **Heraclitus's *Homeric Problems* holds 45 of the 109 pagan hits,** in 14,300 words
  (315 per 100K, the densest text in either corpus).
- **Most of the rest are rhetoric and grammar,** where allegory is a trope: Demetrius *On style*
  (12), Tryphon's *On tropes* (7), Hermogenes, Longinus.
- **Artemidorus (7)** uses it for dream interpretation.
- **Plutarch (5)** fixes the word's date. At *De audiendis poetis* 19E the myths are those "which
  were formerly read by ὑπόνοιαι and are now called ἀλληγορίαι".
- **The older word still runs beside it:** ὑπονοι- has 334 pagan hits.

**3. Pagan ἀναγωγή is not exegesis.** Its 490 pagan hits are Galen's and the physicians' "bringing
up" (128 Galen, plus Aretaeus and Dioscurides), Alexander of Aphrodisias's logical reduction (42),
and the Neoplatonists' ascent of the soul (Iamblichus 25, Proclus 14). The exegetical ἀναγωγή of
sections 12–13 is a Christian application of the Platonist word for ascent.

**4. No formula window anywhere outside the Christians.** Pagans, Philo and the Byzantine
compilations show none: no window with three of letter, allegory, tropology and anagogy within 60
words.
- **The pagan allegorists set two levels against each other:** λέξις/μῦθος against
  ὑπόνοια/ἀλληγορία.
- **Philo** is the densest Jewish allegorist (ἀλληγορ- 10 per 100K) and uses συμβολικῶς heavily
  (5.3). He too names two levels, not three.
- **Multiplying the higher level begins with the Christians,** and in the Greek even there it stays
  a pair named twice (sections 11–13).

### 14a. The four findings in detail (2026-11-14, no tokens)

Read from `census/classical-kwic.tsv`; passages are cited by CTS reference. Co-occurrence is measured
within about 25 words either side of each hit.

**1. τροπολογία: from a Stoic verb about myth to Origen's word for figurative reading.**
- **The one pagan hit** (Chrysippus, SVF II 910, as transmitted): Athena's birth, arms and names are
  set out so that "it may be tropologized (ἵνα … τροπολογῆται) and said that Athena is φρόνησις."
  - The verb names the move from a mythic image to a physical or ethical concept.
  - It is the Stoic reading of myth that Eusebius describes and rejects at *Praep. ev.* II proem
    (εἰς φυσικὰς … τροπολογίας, section 12).
- **No Jewish use.** Philo never uses it, though he is the densest allegorist in either corpus after
  Heraclitus.
- **Christian use is Origen's.**
  - 82 of the 106 hits, spread through *Contra Celsum* (34), the Matthew commentary (26), the
    Jeremiah homilies (6), the Luke fragments (4), the *Philocalia* and the John commentary.
  - Most are verbs (τροπολογεῖν, τροπολογεῖται, τροπολογητέον, "it must be tropologized").
    Tropology is something one does to a text, not a level of it.
  - In *Contra Celsum* the word moves between Origen's own practice and Celsus's charge that
    Christians "tropologize" from shame (I.17, IV.48–51). The contested word for figurative
    reading is the one both sides use.
- **The other Christian hits stay in Origen's orbit:**
  - Justin 3 (before him);
  - Eusebius 9 (his heir, including the *Eclogae propheticae* "let it be tropologized");
  - the NT catenae 10 (mostly the Apocalypse commentary);
  - Clement 1 (the *Eclogae*, section 12);
  - Epiphanius 1 (the anti-Origenist).
- **Not yet the moral sense.** In no corpus does τροπολογ- stand near ἠθικ-. The later Latin equation
  *tropologia = sensus moralis* is not in this Greek.

**2. Pagan ἀλληγορία: a trope of style, and Homer's defence.**
- **Heraclitus, *Homeric Problems*** (45 hits; 315 per 100K words).
  - The defining text (ch. 5): "the trope that says (ἀγορεύων) one thing (ἄλλα) and signifies
    something other than what it says is called, by its very name, allegory."
  - His examples are lyric before they are Homeric: Archilochus's war as a sea-storm, Alcaeus's
    tyranny as a ship in a storm.
  - The motive is apologetic (ch. 1): without the "allegorical mode", Homer would be "a Salmoneus
    and a Tantalus" for what he says about the gods.
  - Allegory here rescues a text from impiety. It does not add a sense.
- **The rhetoricians** (Demetrius *On style* 12, Tryphon 7, Hermogenes 2, Longinus 2) file it among
  the tropes.
  - Tryphon's list of fourteen tropes puts it between catachresis and riddle. His definition: "a
    statement that properly shows one thing and presents the thought of another, mostly by
    likeness."
  - He separates it from the riddle (αἴνιγμα): in allegory either the wording or the thought is
    obscured, in a riddle both are.
  - Longinus allows Homer's wounded gods only if "taken by allegory" (κατ' ἀλληγορίαν), otherwise
    they are godless. He also faults Plato's "allegorical bombast".
- **Artemidorus** divides dreams into θεωρηματικοί, which come true as seen, and ἀλληγορικοί, "which
  signify one thing through another."
- **Plutarch** dates the word (*De aud. poet.* 19E): the myths "which formerly were read by ὑπόνοιαι,
  and are now called ἀλληγορίαι." The older word persists: ὑπονοι- has 334 pagan hits, though many
  are its ordinary sense, "suspicion".
- **Pagan allegory sits beside myth (10% of hits) and physics (7%), rarely beside the letter (7%),
  and never beside ethics (0%).**

**3. ἀναγωγή: a Platonist word for ascent, put to exegetical use by Christians.**
- **490 pagan hits (485 before the 2026-11-15 correction), of which 32 stand near words for myth, poetry, symbol or interpretation.** None of
  the 32 is a way of reading a text. They are:
  - Galen's and the physicians' "bringing up" of phlegm or blood (the largest group);
  - Thucydides' "putting out to sea";
  - Alexander of Aphrodisias's logical "reduction";
  - Plotinus's "reduction to the One" (*Enn.* I.3, V.5) and the "ascent" to the intelligible
    (*Enn.* I.3);
  - Iamblichus's theurgic ascent, 18 hits in *De mysteriis* (ἀναγωγὸς ἡγεμών, the ἱερατικὴ
    ἀναγωγή);
  - Julian's "anagogic rays" of the Sun.
- **The nearest pagan approach to exegesis is Proclus.** In the *Republic* commentary the secret
  myths are "a mystagogy and an initiation that leads the hearers up" (μυσταγωγίαν καὶ τελετὴν
  ἀναγωγὸν τῶν ἀκουόντων). It is what the myth does to the hearer, not a level of meaning.
- **The Christian sense is a new application.** "The anagogy" is the higher meaning of a text, set
  against the letter.
  - Christian ἀναγωγ- stands near λέξις/ῥητόν in 19% of hits and near ἱστορία in 10%. Pagan
    ἀναγωγ- does so in 4% and 1%.
  - The Christians took the Platonist word for the soul's ascent and made it the name of the reading
    that leads the soul up.

**4. Two levels everywhere outside the Christians, and the source of Origen's "laws".**
- **Every pagan and Jewish scheme in these corpora names two levels:**
  - Heraclitus: poetic tradition against the allegorical mode;
  - Porphyry, *Homeric Questions*: two kinds of solution to a scandal in Homer, "from the wording"
    (ἀπὸ τῆς λέξεως) or by "allegory, all of it said about the nature of the elements";
  - Artemidorus: the dream as seen against the dream that signifies one thing through another;
  - Tryphon: the proper sense against the other thought.
- **Philo sets allegory against the letter** far more than the pagans do (λέξις/ῥητόν near 30% of his
  ἀλληγορ- hits, against 7% pagan):
  - "by the letter of Scripture (τῷ ῥητῷ τῆς γραφῆς) … but by the laws of allegory (κατὰ τοὺς ἐν
    ἀλληγορίᾳ νόμους)" (*De Abrahamo* 68);
  - "following the laws of allegory (τοῖς ἀλληγορίας νόμοις)" (*De somniis* I.102);
  - "those who allegorize according to the thought (κατὰ διάνοιαν)" (*De agricultura* 27).
- **Origen's phrasing reproduces Philo's, with ἀναγωγή for ἀλληγορία:**
  - "according to the laws of anagogy" (κατὰ τοὺς τῆς ἀναγωγῆς νόμους, *Sel. in Thren.*, PG 13,
    620 B, section 13);
  - the paired formula "as to the letter … as to the thought" (πρὸς τὸ ῥητόν … πρὸς διάνοιαν) that
    runs through the same fragments.
  - The two-level grammar, the "laws", and even διάνοια are Philo's. The new thing in Origen is the
    name of the upper level.
- **Only the Christians name the upper level twice or more in one breath**, which is what the formula
  windows catch: allegory *and* anagogy *and* tropology beside the letter. Even there, sections
  11–13 show it is one higher reading under several names. The Greek inheritance, pagan and Philonic
  alike, is a pair. The many-named upper level is Christian, and the four ranked senses are Latin and
  later.

## 15. Syriac: the vocabulary of the senses (2026-11-15, no tokens)

`usus/scripts/usus_syriac.py` (counts in `census/syriac-terms.tsv`). Corpus: the Digital Syriac
Corpus (Oxford-BYU, CC BY 4.0), 2.06M words, NT books excluded. The lists are provisional (usus
section 4).

**1. Syriac did not borrow the Greek names of the senses, except θεωρία and τύπος.**
- ἀλληγορία, ἀναγωγή, τροπολογία and ἱστορία: **0 hits each.** Every spelling of the loan core was
  searched (ܓܘܪܝ, ܓܘܓ, ܛܪܘܦ, ܣܛܘܪܝ); the only hits are Gregorios, Gog, metropolitans and
  Nestorians.
- θεωρία (ܬܐܘܪܝܐ, 222) and τύπος (ܛܘܦܣܐ, 350) were borrowed.
- The higher reading is named in native words:
  - ܐܪܙܐ *rāzā*, mystery or symbol: 1,459 hits, 71 per 100K words;
  - ܐܪܙܢܐܝܬ *rāzānāʾit*, mystically;
  - ܪܘܚܢܐܝܬ *ruḥānāʾit*, spiritually.
- The letter is named in native words too:
  - ܦܓܪܢܐܝܬ *pagrānāʾit*, bodily or literally;
  - ܦܫܝܛܐܝܬ *pšiṭāʾit*, plainly;
  - ܬܫܥܝܬܐ *tašʿitā*, narrative or history.

**2. Still two levels.** No tropology or anagogy family exists to freeze. The vocabulary sets the
letter or body against *rāzā* or spirit: the same pair as the Greek (section 14a), in native words.

**3. Who uses which word** (per 100K words):
- **Narsai** (the school of Nisibis): *rāzā* 181, *ruḥānāʾit* 48, *rāzānāʾit* 29, *ṭupsā* 27.
- **Jacob of Serugh:** *rāzā* 171, *ṭupsā* 29.
- **Ephrem:** *ṭupsā* 45, *rāzā* 69. The corpus's Ephrem is mostly prose (refutations, commentary),
  not the hymns, so this is not a test of his symbolic theology.
- **Aphrahat:** *rāzā* 44, everything else near zero.
- **θεωρία is a monastic and late word in Syriac.** Isaac of Nineveh has it 112 times per 100K,
  Bar Hebraeus 27 and Timothy II 47. In exegesis it is absent: Narsai 0, Dionysius bar Salibi 1. The
  Antiochene exegetical θεωρία does not appear as a Syriac loan in this corpus.
- **Timothy II** has *rāzā* 616 per 100K, in a commentary on the liturgical mysteries.

## 16. Rabbinic Hebrew and Coptic: the vocabulary of the senses (2026-11-15, no tokens)

Counts from `usus/scripts/usus_rabbinic.py` and `usus_coptic.py` (`census/rabbinic-terms.tsv`,
`census/coptic-terms.tsv`). Corpora and licences: usus sections 5 and 6. Both lists are provisional.

**Rabbinic (4.03M words, with the Wikisource midrashim, Sifra and the Mekhilta).**
1. **Pre-600 rabbinic texts do not name levels of meaning.** The later fourfold PaRDeS (פשט, רמז,
   דרש, סוד) was the control, and it is absent as a scheme:
   - **plain sense:** פשוטו "its plain sense" 31 hits (0.8 per 100K); the principle "a verse does not
     leave its plain sense" 4 (all Bavli); כמשמעו "as it means" 129, half of them (68) in the halakhic
     midrashim; "the Torah speaks in human language" 34;
   - **figure:** the parable formulas ("a parable: to what is the matter like?", "a parable of a
     king") 278; רמז "hint" 108; דוגמא "figure, example" 36; the *doreshe reshumot*, a name for
     allegorical interpreters, 21;
   - **esoteric:** סוד "secret" 76; the restricted topics *ma'aseh merkavah* and *ma'aseh bereshit* 96.
     These name subjects, not a sense of the text.
2. **What is named is the activity.** The *derash* family (to expound, exposition) is 1,411 hits, 35 per
   100K, against 16 per 100K for all the core sense terms together. The rabbis talk about reading as
   something done to a verse, by rules (usus section 5: the reading moves run to 9.8 per 1,000 words
   in the halakhic midrashim), not as a layer the verse has.
3. **The parable is where figure lives.** The parable formulas cluster in the midrashim (20 per 100K
   in the halakhic midrashim, 24 in the aggadic), against 1–3 in the Talmuds, 4–6 in the Tosefta and almost none in the Mishnah.
4. **Against the Christian corpora.** Greek and Latin name a letter and a higher sense (sections 12,
   14a); Syriac names the same two in native words (section 15). The rabbinic corpus has a word for
   the plain sense, used rarely, and no word for a higher sense at all; its counterpart to allegory is
   the parable and the activity of *derash*.

**Coptic (282K words).**
1. **The same pattern as Syriac.** ἀλληγορία, ἀναγωγή, τροπολογία and ἱστορία: **0 hits each**, though
   Coptic borrows Greek words freely. What was borrowed: τύπος 96, πνευματικός 59, θεωρία (noun and verb)
   50, σύμβολον 6, αἴνιγμα 5.
2. **But most of it is one Gnostic book.** *Pistis Sophia* has 66 of the 96 τύπος, all 6 σύμβολον, 19 of 24
   παραβολή, and 1,009 of the 1,077 μυστήριον. Its "mysteries" and "types" are cosmological, about
   the heavenly realms, as far as a count can show; whether any are exegetical needs reading, which
   this study does not do.
3. **θεωρία is again a hagiographic and monastic word,** as in Syriac: the *Life of John of
   Constantinople* 10, the *Life of Pisentius* 8, Pseudo-Celestinus 5; all of Shenoute 1.
4. **Dates.** Several Coptic works are 6th–7th century (Pisentius, Theodosius) and the manuscripts
   later still; the Coptic counts are not a strictly pre-600 sample.

## Next

1. Part I is in `ledger/claims-partI.tsv`, enriched, with `ledger/READING-MAP-partI.md` (3.7).
   Part I complete with chapter X (2026-11-10). Open: check the `hand` death years; rule the 58
   locator-vs-reader author differences; 274 reader rows still unmatched.
2. Part II coded 2026-11-10 ($39.16), `ledger/claims-partII.tsv`. Stage A's reading pass is
   complete. Open: 62 author differences, 511 unmatched names (long tail), `hand` years.
3. Stage B done (section 8); stage D first pass done (section 9); D against de Lubac done
   (section 10). Open for D: a reader confirms the 11 uncited theory formulas. Optionally a
   relaxed census (broad + S, 60 words) priced by its precision on a sample. And Wilson's read
   of the earliest statements.
4. `LAYERS.md` (PLAN section 7, item 1) is still unwritten.
5. Editions beyond Migne (2026-11-09), in `sources/editions/` (public domain, gitignored):
   PG 12, 13, 14 (Latin Origen; only PG 12's OCR reads the Latin, 13 and 14 need a Latin OCR),
   *Maxima Bibliotheca Veterum Patrum* XIII (Lyon 1677; Ambrose Autpert, as "Ansbertus"),
   Aponius on the Song (Rome 1843). Not on the Internet Archive: Beatus (Sanders 1930),
   Apringius (Férotin 1900).
   **The Latin OCR for PG 12–14: Tesseract, not vision** (tested 2026-11-10, no tokens). The
   Archive's text of PG 13 reads the Latin as Greek ("εὐπίδηδα, οἱ 58Πη016"), so it is unusable.
   Tesseract 5 with `lat+grc` at 300 dpi takes about 2 s a page. Keep the lines that are over 80%
   Latin script, rejoin hyphenated line ends, and the Latin column of four sample pages (150, 300,
   520, 880) scores **89–95% in a PL lexicon after simple rules**. That is a lower bound, since the
   lexicon came from 600 sampled works and misses real words like *inscrutabilium* and
   *interficiemus*.
   - The errors are systematic: the æ ligature read as z or x (*czesus*, *przdixissent*,
     *Judzeos*), c/e and n/u (*qued*, *autein*, *operc*), and split words.
   - Pipeline: Tesseract reads; rules plus a whole-PL lexicon fix the non-words; PatroLLM
     (`~/latin-lm`, a scorer that cannot read an image) flags the real-word residue, where it beat
     frequency on FitzRalph (AUC 0.77 vs 0.73). Only the flagged lines that fall inside a census
     window get an image check.
   - That is census-grade, not translation-grade. The sense terms are long words, and Tesseract
     gets them right.
   - Cost: about 3,000 pages, about 20 min on 6 cores. Not run yet. This is the sensus Origen gap,
     not the PG track (which is Greek, Kraken, volume order).
