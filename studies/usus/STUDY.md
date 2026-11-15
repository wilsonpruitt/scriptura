# usus — working record

Plan and frozen lists: `PLAN.md`. Script: `scripts/usus.py`. Tables: `census/usus-*.tsv`.

## 1. Greek pilot (2026-11-15, no tokens)

**Corpus.** The Christian works of Perseus and First1KGreek, with author classes from
`sensus/scripts/census_classical.py`.
- Works under 1,000 words are dropped.
- 166 works, 6.76M words, 47,662 citations.
- Bible: the LXX (56 books, First1KGreek) and the NT (27 books, Perseus), 773K words and 660K
  distinct 5-grams. A 5-gram counts only if at least 2 of its words are outside a function-word list.

**Changes made during the pilot**, all before any result was interpreted:
- **Author classes:** the sensus classifier had counted Aelius Aristides and Dio Chrysostom as
  Christian. Fixed, and sensus section 14 corrected.
- **Genre rule v2:** after the unplaced-title list, three additions:
  - class `history-hagiography`;
  - class `treatise` (titles beginning "De ");
  - "xii prophet" added to commentary (Cyril, *In XII Prophetas*).
- **The formula lists (B) and reading lists (C) were not changed.**

**Check of the matching.** In the frozen sample (`census/usus-sample.tsv`, seed 20261115), the first
25 matched spans read as Scripture: Mt 4:20, Col 1:26, Ps 140:2, Jn 1:1, Mt 16:13 and so on. The
full 200 are there for anyone to check.

### By genre

| genre | works | words | cites/1k | Scripture share | authority (B1+B2) | sense terms C1/1k | reading verbs C2/1k |
|---|---:|---:|---:|---:|---:|---:|---:|
| commentary | 69 | 3.32M | 8.5 | 7.6% | 16% | 0.43 | 2.88 |
| polemic-dogmatic | 24 | 1.14M | 7.8 | 8.0% | 21% | 0.48 | 1.95 |
| history-hagiography | 21 | 0.97M | 3.0 | 3.0% | 17% | 0.17 | 0.78 |
| treatise | 15 | 0.38M | 3.4 | 3.3% | 19% | 0.16 | 1.04 |
| letter | 12 | 0.21M | 6.4 | 6.1% | 16% | 0.16 | 1.11 |
| homily | 4 | 0.12M | 9.5 | 8.3% | 18% | 0.47 | 1.18 |

Pooled by genre, the differences are modest. Genre is not the main axis.

### Same author across genres, and the Athanasius observation

| work | cites/1k | C1 sense terms/1k | C2 reading verbs/1k | authority share |
|---|---:|---:|---:|---:|
| Athanasius, *Or. c. Arianos* I–III | 8–11 | **0.04–0.10** | **2.2–3.6** | 25–36% |
| Athanasius, *De incarnatione* | 5.0 | 0.15 | 2.4 | 29% |
| Origen, *Comm. in Jo.*, *in Mt.*, *Sel. in Ps.* | 14–20 | **0.75–1.20** | 1.4–2.7 | 14–17% |
| Origen, *Contra Celsum* | 6.6 | **0.90** | 1.1 | 16% |
| Origen, *Hom. in Jer.* | 17–19 | 0.46–0.95 | 1.0–1.6 | 15–18% |
| Justin, *Dialogue with Trypho* | 17.4 | 0.17 | 3.0 | 16% |
| Eusebius, *Demonstratio evangelica* | 18.1 | 0.64 | 2.6 | 19% |
| Eusebius, *Contra Marcellum* | 11.6 | 0.78 | 2.1 | 30% |
| Clement, *Protrepticus* | 4.3 | 0.21 | 1.4 | 40% |
| Clement, *Stromata* | 6.8 | 1.07 | 2.2 | 27% |

**Findings**
1. **Athanasius argues from Scripture and does not name its senses.** In the *Orations against the
   Arians* he cites 8–11 times per 1,000 words, but uses the sense vocabulary (letter, allegory,
   tropology, anagogy, spiritual, θεωρία) 0.04–0.10 times per 1,000. That is about a tenth of
   Origen's rate, in Origen's commentaries and in his polemic alike.
2. **But Athanasius does talk about meaning, more than Origen does.** His reading verbs (σημαίνει,
   δηλοῖ, νοεῖν, διάνοια, τουτέστι) run at 2.2–3.6 per 1,000, against Origen's 1.1–2.7. He argues
   over what words in Scripture *mean* (what "made", "begotten" or "image" signify), not over what
   *level* of Scripture is speaking. The dogmatic use of Scripture is semantic, not hermeneutical.
3. **Polemic introduces Scripture as authority.**
   - Athanasius introduces 25–36% of his citations with an authority formula (it is written, the
     Scripture says) or a named witness (the Apostle, David). So do Clement's *Protrepticus* (40%)
     and Eusebius's *Contra Marcellum* (30%).
   - Origen's commentaries do so for 14–17%: the commentator does not need to authorize the text he
     is commenting on.
4. **The sense vocabulary follows the author more than the genre.**
   - Origen uses it as much in *Contra Celsum* (0.90) as in his commentaries (0.75–1.20).
   - Justin's *Dialogue*, as dense in citation as a commentary (17.4/1k), hardly uses it (0.17).
   - Talk about senses is an Alexandrian habit (Clement 0.9–1.1, Origen, Eusebius 0.5–0.8), not a
     property of commentary as such.

**Limits, measured, not adjusted**
- **The B4 "lemma" list barely fires** (2–4% everywhere; Hippolytus's *Refutatio* 14%, probably from
  the generic τὸ δέ/τὸ μέν). In these TEI texts the commentary lemma is not reliably preceded by a
  pointer word. A structural measure (a citation at the start of a paragraph or section) would be
  needed, as a v2 measure, dated.
- **The ratio R (talk per citation) explodes where citations are near zero** (Procopius, *Vita
  Constantini*). Read the two axes, citations/1k and C1/1k, separately.
- **Procopius is in the Christian class by date**, though his histories are secular. He is kept, and
  barely cites (0.0/1k).
- **5-gram matching catches quotation and close paraphrase, not allusion.** Rates of use are floors.

**Next**
- The Latin PL, using the canon spine citation stream (`usus_latin.py`).
- The PG volumes as Kraken finishes them, with genre from the running heads.
- The same-author test on Latin pairs: Augustine *De Trinitate* against *Enarrationes*, Jerome
  *Adv. Iovinianum* against the commentaries.
