# papyri — working record

Plan and frozen rules: `PLAN.md`. Script: `scripts/papyri.py`. Tables: `census/`. Data: papyri.info
`idp.data` (DDbDP, HGV, DCLP with LDAB/Trismegistos; CC BY 3.0). No tokens.

## 1. First run (2026-11-16)

**Inputs.** 14,850 DCLP records (LDAB metadata; about 2,170 transcribed) and 67,980 DDbDP documents
with an edition, dated from HGV.

### Parser changes during the run (logged; none touches a result already read)

All made while testing the overview parser on sample strings, before any count was read:
- Verse keys in the Bible index are canon positions, not book codes; the first test found no verses
  at all. Fixed.
- "01Kings" (no space) read as a book; numbers after an Ode's parenthesis return to the Odes.
- "and" continues a verse list as a comma does (`088.4-8 and 15-18`).
- Bare numbers after a one-chapter book (Obadiah, Philemon, 2–3 John, Jude) are verses.
- A capitalised name outside the book table ends the current book, so "01 Clemens 1-26" is not read
  as John. (A stray remains: an ordinal before such a name, "01 Clemens", is still read as chapter 1
  of the preceding book. Rare; left.)
- Letter-suffixed references ("5C") parse.
- Items with no language code are "unknown", not "other".

**A fault found in a shared tool while doing this.** `verses_xlang.greek_bible()` took the *last*
two numbers of a reference as chapter and verse; in Perseus and First1KGreek, three-part references
are chapter, verse, then a line or page milestone. 81 impossible verse keys (Luke 64, Matt 71) had
reached `usus/census/verses-xlang.tsv`. Fixed (first two numbers after the edition); Gen 1:26 and
1 Cor 8:6 rose from 12 to 23 Greek works. The site's verse chart was regenerated, and its sentence
"one Old Testament verse reaches all five corpora" corrected: eighteen do; Gen 49:10 is the one on
the chart.

### Layer A: the biblical manuscripts, from the catalogue

- **1,518 catalogued biblical manuscripts.** By language: Greek 498, unknown 312 (no language
  code; at least some are Coptic), Coptic 239, Latin 263, Syriac 191, Aramaic 8, Hebrew 7.
- **157 Greek manuscripts are certainly before 400** (latest possible date 400 or earlier).
- **Passages:** 894 items give verses, 271 chapters only, the rest the book only.

**The limit that governs everything below.** LDAB's overview is not a full contents list. Major
codices are often catalogued by book alone: P75, the 3rd-century papyrus that preserves most of
Luke 3–24 and much of John, is "gospel with titles: Lc Joh". So **verse-level coverage from the
catalogue is a floor, and an uneven one**. Luke's 2nd–3rd-century coverage comes out near zero,
which is false. **Counts of manuscripts per book are the reliable measure.** Verse-level results
should not be quoted until the major codices are filled in from their editions.

**Greek manuscripts per book** (an item counts once for each book it names):

| | all dates | certainly before 400 |
|---|---:|---:|
| Psalms | 112 | 27 |
| John | 66 | 26 |
| Luke | 63 | 13 |
| Matthew | 54 | 13 |
| Mark | 39 | 4 or fewer |
| Genesis | 35 | 16 |
| Exodus | 28 | 12 |
| Acts | 26 | 7 |
| the Odes | 20 | |
| Daniel | 18 | |
| Revelation | 16 | 9 |

The Psalms are the most-copied book in every period, and John leads the Gospels before 400. That
agrees with what papyrologists report from fuller lists; here it is computed from the catalogue
alone.

### Layer B-meta: uses named in the catalogue

1,007 DCLP items are uses by the frozen keyword rule (amulets, prayers, liturgy, school texts,
letters, homilies, commentaries, lectionaries) and name a passage. Among the Greek items, **Psalm 91
(LXX 90, "He who dwells in the shelter of the Most High") leads**: 91:1 in 13 items, verses 2–13 in
7–9 each. Next is **the Lord's Prayer** (Matt 6:9–13, 7–8 items). These are the amulet texts.

Counted by verse, the commentary and lectionary manuscripts swamp the list: one manuscript of a
commentary on Paul names hundreds of verses. Read this layer by item and type, not by verse total.

### Layer B-match: Scripture in transcribed documents

**v1, as frozen.** Of 72,446 transcribed uses (DDbDP and DCLP), **210 items have at least one
5-word match** (305 spans; 326 more appear only when editors' restorations are counted).

The leading "verses" are mostly **not quotation but shared formulaic language**:
- 1 Macc 11:36 in 49 legal documents: "from now for all time" (ἀπὸ τοῦ νῦν ἐπὶ τὸν ἅπαντα
  χρόνον) is chancery language that 1 Maccabees itself borrows. Documents begin in the 1st century.
- Jer 36:2, "the king and the queen", in Ptolemaic documents of the 2nd century BC.
- Eph 1:21, "every rule and authority", in Byzantine legal clauses.
- Josh 2:13 and 2:18 and Gen 37:10: "my mother and my brothers" in family letters.
- Job 21:17 and 2 Kgs 10:11: common phrases.

**The genuine uses form a small, clear set:**
- **Matt 28:19, the trinitarian invocation**, heading 26 Byzantine documents, mostly contracts,
  4th–8th centuries ("in the name of the Father and of the Son and of the Holy Spirit"). It is
  tagged *formula* under the standing rule and kept.
- **Psalm 91** in amulets (91:1, 2, 4, 10, 11).
- **Ps 110:1** ("The Lord said to my Lord") in school exercises.
- Rev 19:15's "God the Almighty" in 7th-century documents is an invocation formula shared with
  Revelation, not drawn from it.

**v2 (2026-11-16, decided after v1 was read; recorded as post hoc).** The `usus.STOP` list was built
for literary Christian Greek. v2 adds the 100 commonest normalised forms of the documentary corpus
(`documentary-stop-v2.tsv`), computed as the rabbinic STOP was. It barely changes anything: 196
items, the same leaders. The shared formulas are made of content words ("all time", "king",
"queen"), not function words, so a stop list cannot separate them. Both runs' tables are kept
(`used-*.tsv`, `used-*-v2.tsv`).

**What B-match needs, and it is a decision, not a tuning:**
- (a) Read the 210 items. A small, finite job; it would be the first judgment in this project, so it
  is Wilson's call.
- (b) A mechanical tag: a span that also occurs in documents dated before the book existed, or
  before any Christian document, is *shared language*, not use. This fits the standing rule (tag;
  drop only what is not drawn from the verse) and needs dating for the biblical books, a fixed
  table.
- (c) Report B-match only for Christian-marked documents (HGV keywords, or a cross, *chi-rho* or
  *nomina sacra* in the text).

Nothing is concluded from B-match until one of these is chosen.

### Rates of use by document type (v1; dominated by the formula matches above)

amulet/prayer 34 of 253 items (13%); letters 52 of 7,957 (0.7%); legal 93 of 24,785 (0.4%); lists 2
of 7,534. The amulet figure is real use. The legal and letter figures are mostly the shared formulas.

## 2. B-match v3: use versus shared language (Wilson's ruling, 2026-11-16)

**The question that decided it** (Wilson): do the stock phrases predate the Scripture they match?
**Mostly not, in this corpus.** The 54 documents matching 1 Macc 11:36 run from AD 1 to 439; only 2
are before AD 50, a century and more after 1 Maccabees was written. Only Jer 36:2 (Ptolemaic
documents of 156–143 BC) and Wis 17:7 (19 BC–AD 57) sit at or before their books. A date rule would
miss the largest case. What separates use from shared language is **who wrote the document** (a
pagan lease cannot be quoting 1 Maccabees) and **how far the match runs** (stock phrases stop at
five or six words; quotations run on: the Matt 28:19 invocation 8–17 words, a Psalm 91 amulet 16).

**Rule (frozen in PLAN.md before the run):** a match is *use* if the document carries a Christian or
Jewish mark (cross, rho-cross or chi-rho; a word in χριστ-, θεοτοκ-, τριαδ-, μοναχ-, μοναστηρ- in the
unmerged text; Christian or Jewish HGV or DCLP keywords) or runs 8 words or more. Otherwise it is
tagged *shared language* and kept in `used-matches-v3.tsv`, not dropped.

**Result.** 12,948 of 72,446 transcribed items carry a mark. Of v1's 305 spans, 119 are tagged
shared language; **186 spans in 97 items count as use.**

| verse | items (v3) | v1 | |
|---|---:|---:|---|
| Matt 28:19 | 26 | 26 | trinitarian invocation heading Byzantine documents, 4th–8th c. (*formula*) |
| Rev 19:15 | 6 | 6 | "God the Almighty": invocation shared with Revelation (see below) |
| Ps 91:1 and 91:2–14 | 4, 1–2 each | 4 | amulets |
| Job 21:17 | 4 | 4 | "not only… but also": a connective (see below) |
| Eph 1:21 | 3 | 3 | "every rule and authority" in Byzantine contracts (see below) |
| Mark 3:29 | 3 | 3 | |
| Ps 110:1 | 2 | 2 | school exercises |
| John 1:1 | 2 | 2 | |
| 1 Macc 11:36 | 2 | 49 | chancery phrase, now only in two marked documents |
| Jer 36:2, Wis 17:7, Gen 37:10, Josh 2:18 | 0 | 3–4 | gone: pagan documents, short matches |

**By type** (items using Scripture / items): amulet and prayer 29 / 253 (11.5%); liturgy and hymn
4 / 470; Christian literature 3 / 58; letters 20 / 7,957 (0.25%); legal 30 / 24,785 (0.12%); school
2 / 645; lists 1 / 7,534.

**What v3 tags that a reader might call use.** The five amulet-and-prayer spans tagged shared
language are pagan magical spells using formulas the Bible shares: "I adjure you by God" (Matt
26:63), "I am the God" (Gen 31:13), "the anger and the wrath" (Deut 9:19, in a spell to restrain
anger), and "into the holy of holies" (1 Kgs 8:6) on a magical gem. Only the last is arguably
Jewish-derived language.

**What v3 still counts that is not quotation.** Stock phrases inside Christian documents pass the
mark test: Job 21:17 (a connective), Eph 1:21 (a legal clause), Rev 19:15 (an invocation), 1 Macc
11:36 and 4:52 (dating and chancery phrases), Josh 2:13 (family greetings). **About 20 of the 186
spans.** They are named here and left as measured; the 97 items are few enough to read.

**What the count shows, with that caveat.** Outside the biblical manuscripts themselves, the
documents almost never quote Scripture. Where they do, it is in three places: the trinitarian
formula that opens Byzantine contracts, the Psalm 91 and Lord's Prayer texts of amulets, and a
handful of school exercises and letters. One amulet or prayer in nine uses Scripture; one letter in
four hundred; one contract in eight hundred.

## Next

1. ~~Choose a rule for B-match~~: v3 adopted (section 2). Optional: read the 97 items.
2. Fill the verse contents of the major codices (P45, P46, P47, P66, P75, the Bodmer and Chester
   Beatty papyri) from their editions or the INTF *Liste*, if open data exists, before quoting any
   verse-level coverage.
3. The untranscribed papyri (a Kraken papyrus model) remain the long goal.
