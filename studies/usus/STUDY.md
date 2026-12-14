# usus — working record

Plan and frozen lists: `PLAN.md`. Script: `scripts/usus.py`. Tables: `census/usus-*.tsv`.

## 1. Greek pilot (2026-11-15, no tokens)

**Corpus.** The Christian works of Perseus and First1KGreek, with author classes from
`sensus/scripts/census_classical.py`.
- Works under 1,000 words are dropped.
- 165 works, 6.74M words, 47,662 citations.
- Bible: the LXX (56 books, First1KGreek) and the NT (27 books, Perseus), 773K words and 660K
  distinct 5-grams. A 5-gram counts only if at least 2 of its words are outside a function-word list.

**Changes made during the pilot**, all before any result was interpreted:
- **Author classes:** the sensus classifier had counted Aelius Aristides and Dio Chrysostom as
  Christian. Fixed, and sensus section 14 corrected. On 2026-11-16 a third: the Stoic Arius Didymus (21K words, no
  citations, genre "other") was also filed as Christian. Fixed; only the "other" genre moves.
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

## 2. Latin: the whole PL (2026-11-15, no tokens)

**Corpus and method.** `scripts/usus_latin.py`, run over the whole PL TEI.
- 3,954 works of 1,000+ words, 86.5M words, 652,501 citations.
- Matching: 5-grams against the Clementine Vulgate (443K 5-grams), with the canon spine's spelling
  normalisation.
- Formula and reading lists: frozen Latin counterparts of the Greek lists, class for class.
- Sense terms: the sensus Latin core list.
- Genre: the same title rule as the Greek.
- Tables: `census/usus-latin-{works,genre,authors,century,sample}.tsv`.

### By genre

| genre | works | words | cites/1k | Scripture share | authority (B1+B2) | sense terms C1/1k | reading verbs C2/1k |
|---|---:|---:|---:|---:|---:|---:|---:|
| commentary | 310 | 19.0M | 13.3 | 13.1% | **20%** | **0.60** | 10.4 |
| homily | 208 | 7.8M | 10.6 | 9.3% | 27% | 0.48 | 5.6 |
| polemic-dogmatic | 239 | 5.3M | 8.2 | 8.0% | **29%** | **0.25** | 5.5 |
| treatise | 743 | 11.3M | 5.9 | 5.5% | 28% | 0.35 | 5.6 |
| letter | 492 | 11.3M | 3.9 | 3.9% | 24% | 0.12 | 3.1 |
| history-hagiography | 603 | 9.4M | 1.7 | 1.3% | 22% | 0.05 | 1.5 |
| other | 1,359 | 22.5M | 6.6 | 7.9% | 22% | 0.28 | 4.0 |

In Latin the genres separate, as they did not in the pooled Greek pilot:
- **Commentary** names the senses most (0.60) and introduces Scripture as authority least (20%).
- **Polemic** does the reverse (0.25; 29%).

### Over nine centuries (genre × century, cells over 0.2M words)

- **Authority share** is lower in commentary than in polemic in every century where both have over
  0.2M words (4th, 5th, 9th, 11th, 12th): commentary 13–22%, polemic 25–32%. It also holds in the
  6th, 7th and 13th, where polemic is thin (38–40%). The 8th has almost no polemic (1K words); in the
  10th (27K words of polemic) it reverses, 15.7% against commentary 17.5%. (Corrected 2026-11-16:
  the first write-up said "lowest in commentary in every century", which overstated it.) Still the
  steadiest result of the study.
- **Sense terms in commentary rise and settle:**

  | century | 4th | 5th | 6th | 7th | 8th | 9th | 10th | 11th | 12th | 13th |
  |---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
  | C1 per 1k | 0.24 | 0.45 | 0.26 | 0.58 | 1.36 | 0.80 | 0.52 | 0.51 | 0.56 | 0.47 |

  The peak is Bede (8th century). His titles carry the word: *Allegorica expositio in Samuelem*
  2.30, *in Cantica* 0.80.
- **Polemic stays low** (0.12–0.24) except in the 12th century (0.53). There the genre rule files
  Rupert of Deutz's *De Trinitate et operibus eius* under "De Trinitate", although it is a commentary
  on the whole Bible (676K words; 0.89). That is a known error of the title rule, left as measured.

### The same author in two genres

| author | dogmatic / polemic | C1 | C2 | exegetical | C1 | C2 |
|---|---|---:|---:|---|---:|---:|
| Hilary | *De Trinitate* | **0.02** | **11.5** | *Tract. super Psalmos* / *in Mt.* | 0.25 / 0.38 | 7.4 / 7.1 |
| Augustine | *De Trinitate* | 0.16 | 9.2 | *Enarr. in Ps.* | 0.15–0.22 | 5.6–6.0 |
| Ambrose | *De fide* / *De Spiritu Sancto* | 0.24 / 0.10 | 4.6 / 4.3 | *Exp. in Lucam* | 0.41 | 3.1 |
| Gregory I | *Dialogi* / *Regula past.* | 0.02 / 0.14 | 0.9 / 1.2 | *Hom. in Ezech.* / *Moralia* | 0.90 / 0.39–0.56 | 4.5 / 3.5–3.8 |
| Jerome | *Epistulae* | 0.25 | 6.3 | the prophet commentaries | 0.52–0.82 | 6.3–12.3 |
| Bernard | *De consideratione* / letters | 0.00 / 0.03 | 1.6 / 1.0 | *Serm. in Cant.* | 0.26 | 3.0 |

**Findings**
1. **The Athanasius pattern recurs in Latin, most sharply in Hilary**, who knew the Greek
   controversy at first hand. His *De Trinitate* names the senses 0.02 times per 1,000 words, and has
   more reading verbs (*intellegere*, *significat*, *id est*: 11.5) than his own exegesis (7.1–7.4).
   (2026-11-16 check of works over 100K words: only Boethius on Aristotle, 0.000, the Eutychian
   dossier under Leo's name, 0.009, and Augustine's *Opus imperfectum contra Iulianum*, 0.013, are
   lower among treatises, commentaries, sermons and polemic (letter collections and chronicles run
   lower still); the first write-up called Hilary's "the lowest of any major work", which was wrong. Two of
   the three are controversy too.) Dogmatic argument works on what words mean, not on levels of
   meaning.
2. **Polemic and dogmatic writing calls Scripture as a witness.** Ambrose's *De Spiritu Sancto*
   introduces 49% of its citations by authority or a named speaker, among the highest of any major
   work (2026-11-16 check, works over 50K words: Alan of Lille's *Distinctiones* 58%, Smaragdus on
   the Rule 52% and Maximus of Turin's sermons 48–51% run as high or higher; "the highest" was wrong). Commentary seldom does so, in every century.
3. **Augustine is an exception that proves the rule by author.**
   - He names the senses rarely everywhere, even in the *Enarrationes* (0.15–0.22).
   - The exceptions are the two books *about* reading: *De Genesi ad litteram* (0.69) and *De
     doctrina christiana* (0.59).
   - As in the Greek (Origen against Justin), the vocabulary follows the author's school as much as
     the genre. Jerome, Gregory and Bede are its Latin carriers.
4. **The genre effect is real but sits on top of the author effect.** The same writer (Gregory,
   Hilary, Bernard) shifts sharply between genres, and writers differ sharply within a genre.

**Check of the matching.** Of the first 15 sampled spans, 14 are Scripture (Mt 5:13, Ps 69:2, Rom 11:34,
Jn 10:30, Rom 13:4, Gen 1:26, Jas 1:17, Ps 103:25 and others). One is a stock phrase (*qui cum eo erant
in*). Rates are close to, and slightly above, true quotation.

**Limits**
- **Undated works** fall in century "00" in the table.
- **C2 counts *sensus***, which also means sense perception, and *id est*, which is also a
  glossator's habit. C2 measures talk about meaning broadly.
- **The title rule misfiles some works** (Rupert above; Gregory's *Dialogi* as "dialog" → polemic).
  The full title → genre list is in `usus-latin-works.tsv` for checking.

## 3. Greek PG volumes read by Kraken: PG 1–161 (2026-11-15, PG 26–31 added 2026-11-16, PG 32–82 added 2026-11-23, PG 83–161 added 2026-12-12, no tokens)

**Method.** `scripts/usus_pg.py`.
- **Works are found mechanically from the running heads.** On each page, the less frequent of the two
  facing heads names the work, because the author's name repeats across the volume. OCR variants are
  merged at a similarity ratio of 0.8 or more, and runs under 3 pages are absorbed into the preceding
  run.
- **Text:** Kraken, through the census_gr lexicon filter.
- **Measures and lists:** as section 1.
- **Size:** PG 1–25: 296 work segments, 4.08M Greek words, 38,291 citations. PG 1–30, repeated scan pages dropped: 385, 5.05M, 51,198. PG 1–31: 431, 5.31M, 54,966. PG 1–82 (eleven tomes not on archive.org, so not read: 67–69, 71–76, 78–79): 1,065, 13.95M, 128,181.
- **Tables:** `census/usus-pg-{works,genre}.tsv`.

**Validation: Kraken OCR of Migne against clean critical text.** Where a work is in both, the
measures agree closely.

| work | source | cites/1k | C1/1k | C2/1k | authority |
|---|---|---:|---:|---:|---:|
| Origen, *Contra Celsum* | Perseus | 6.6 | 0.90 | 1.07 | 16% |
| | PG 11 (Kraken) | 6.5 | 0.90 | 1.07 | 16% |
| Justin, *Dialogue* | Perseus | 17.4 | 0.17 | 2.98 | 16% |
| | PG 6 | 14.7 | 0.19 | 2.52 | 16% |
| Eusebius, *Dem. ev.* | First1K | 18.1 | 0.64 | 2.58 | 19% |
| | PG 22 | 18.6 | 0.69 | 2.64 | 18% |
| Athanasius, *De incarn.* | First1K | 5.0 | 0.15 | 2.38 | 29% |
| | PG 25 | 4.9 | 0.15 | 2.39 | 22% |

The rates of citation, sense terms and reading verbs agree almost exactly. The authority share
differs more where the OCR loses words in the lead-in (Athanasius 29% against 22%).

**New in the PG (not in the clean corpora)**
- **Ps.-Dionysius (PG 3)** talks about symbols and barely cites. The *Celestial* and *Ecclesiastical
  Hierarchy* use the sense vocabulary at **3.5–4.0 per 1,000 words**, the highest of any work in
  either language. They cite only 1.2–2.8 times per 1,000. Pachymeres's paraphrases run at 2.0–3.8.
  - This is the opposite pole from Athanasius: talk about symbolic reading without Scripture being
    argued from.
  - *De divinis nominibus* is lower (0.66–0.70). It is about names, not symbols.
- **Athanasius (PG 25) across his apologetic and doctrinal works:**
  - **Sense terms:** 0.00 in the *Apologia contra Arianos*, *De decretis*, *Apologia ad
    Constantium* and *Historia Arianorum*; 0.14 in *De incarnatione*; 0.84 in *Contra gentes*,
    where he discusses pagan myth.
  - **Reading verbs:** *De decretis* has **5.75 per 1,000**, the highest of any Greek work of 5,000+ words that is not exegesis (2026-11-16 check: only commentaries, catenae and scholia run higher, led by Maximus's scholia on Ps.-Dionysius at 9.5–11.2; the first write-up said "of any Greek work", which was wrong).
    It is the treatise that argues over the words of the Nicene creed (ὁμοούσιος, ἐκ τῆς οὐσίας).
    The dogmatic use of Scripture's words peaks exactly where the argument is about words.
  - **Authority share:** the *Apologia ad Constantium* introduces 44% of its few citations as
    authority.
- **Eusebius:** *Commentaria in Psalmos* (PG 23, 293K words) cites 19.4 times per 1,000 with sense
  terms at 0.42. Against the *Demonstratio* (0.69), the commentary does not name the senses more than
  the apologetic does.
- **Eustathius, *De engastrimytho contra Origenem* (PG 18):** sense terms 0.85, high for a polemic.
  It is a polemic *about* reading, the τροπολογία charge of sensus section 12.
- **Origen in the PG:** the *Selecta in Threnos* (1.77) and the Matthew commentary (1.14) are the
  densest sense-naming of his works in this run.

### PG 26–30 added (2026-11-16, no tokens)

Rerun of `usus_pg.py` over everything Kraken has read: **385 work segments, 5.05M Greek words,
51,198 citations** (repeated scan pages dropped). Pooled authority share: commentary 15%, polemic-dogmatic 22% (was 16% and 18%
over PG 1–25). Repeated scan pages are now dropped (see below). The volumes are Athanasius (PG 26–27), the Athanasian spuria (PG 28) and Basil
(PG 29–30, with the doubtful works).

**One author, two genres: the clearest case yet.** Athanasius wrote both a polemic and a commentary
on the Psalms, and the run reads both from the same Kraken model.

| Athanasius | genre | cites/1k | C1/1k | C2/1k | authority |
|---|---|---:|---:|---:|---:|
| *Orationes contra Arianos* (PG 26) | polemic | 9.4 | 0.07 | 2.84 | 27% |
| *Contra Apollinarium* I (PG 26) | polemic | 7.6 | 0.09 | 1.68 | 39% |
| *Ep. ad Serapionem* (PG 26) | letter | 17.6 | 0.24 | 2.19 | 44% |
| *Expositiones in Psalmos* (PG 27) | commentary | 22.4 | 0.20 | 4.32 | 11% |

- The same writer introduces Scripture as authority less than half as often when he comments on
  it as when he argues from it. The genre effect of sections 1–2 is not an effect of who writes
  commentary.
- His sense-term rate stays low in both (0.07, 0.20). He does not become an allegorist when he
  comments; what changes is how the verse is brought in, not whether a sense is named.

**Basil (PG 29–30)**
- *Adversus Eunomium* (polemic): authority 30%, sense terms 0.30. His *Homilies on the Psalms*:
  authority 10–12%. The same split as Athanasius.
- **Eunomius's own *Apologeticus*** (printed in PG 30): authority **47%**, sense terms **0.00**.
  The heretic argues exactly as the orthodox polemicists do.
- The *Commentary on Isaiah* (PG 30, doubtful, often given to Basil): authority 14%, sense terms
  0.61, the highest of the Basil volumes.

**PG 28 (spuria under Athanasius's name).** The anti-Arian dialogues (*De sancta Trinitate*,
*Contra Macedonianos*, *Disputatio contra Arium*) run at 34–40% authority and 0.00–0.16 sense
terms, the Athanasian pattern. Whoever wrote them, it is the pattern of the genre.

**Sense terms in PG 26–30 (census_gr, `sensus/census/gr-terms.tsv`).** No formula window. τροπολογ-
appears only in Basil (PG 29: 5, PG 30: 3); none in the 830K words of Athanasius and the spuria.
ἀλληγορ- 2–4 per volume. PG 26 has the most σωματικῶς of these volumes, a letter-family term used
there mostly of the Incarnation ("he came down bodily"; Col 2:9 "dwelt bodily"), once of reading
John 4:24 "not bodily but spiritually". The census counts it as the frozen list says; this note marks
that most uses are doctrinal, not a sense of Scripture.

**Repeated scan pages (found 2026-11-16, fixed).** The Google scans re-shoot blocks of pages: in
PG 26, 261 of 1,015 pages carry a Migne column already scanned. Both `census_gr.py` and `usus_pg.py`
counted them twice. `census_gr.repeats()` now drops a page when 60% or more of its word 5-grams
occur on one earlier page of the same volume; the running-head columns confirm the repeats. Over
everything read, 489 pages (3.3% of Greek words) went: PG 26 26%, PG 28 8%, PG 25 7%, PG 5 7%,
PG 16-3 6%, the rest under 5%. No formula window changed (still 9); no pooled genre rate moved by
more than a point; the PG 25 figures above are the corrected ones. The one finding that changed:
the *Letters to Serapion* had looked sense-heavy (0.72) only because a block of them was counted
twice; corrected, 0.24.

**Attributions (both kept, per house rule).** *De titulis psalmorum* (PG 27, 102K words, reading
verbs 7.3/1k) is printed as Athanasius and often given to Hesychius of Jerusalem. The Isaiah
commentary in PG 30 is printed as Basil's and disputed.

**Limits**
- **Title-rule misfilings.** "Oratio de incarnatione Verbi" goes to homily (the "oratio in" rule),
  and *De decretis* goes to other.
- **Front matter, indices and appendices form their own segments** (the "index graecitatis").
- **Genre pooling in the PG run** (`usus-pg-genre.tsv`) mixes these in. Read the works table first.

### PG 31 added (2026-11-16, no tokens)

Basil's homilies and ascetic works. Rerun over everything read: **431 work segments, 5.31M Greek
words, 54,966 citations.** Pooled authority share is unchanged (commentary 15%, polemic-dogmatic 22%);
no formula window was added (still 9).

- **The *Moralia* is made of Scripture.** 80 rules, each followed by the New Testament texts that
  ground it: 54% of its 28.9K words are matched Scripture, 48 citations per 1,000 words. That is the
  highest share of any work over 10,000 words in PG 1–31 that is not itself a biblical text (the
  Theodotion Daniel in PG 16-3 is 76%). Yet its authority share is ordinary (16%), its reading verbs
  near zero (0.17/1k) and its sense terms zero. Scripture here is the text of the rule,
  set down, not introduced, argued over or interpreted.
- **The homilies** (segments over 3,000 words) run at authority 0–25% and sense terms 0–0.57;
  the anti-heretical *Homily against the Sabellians, Arius and the Anomoeans* sits at 22%, the
  polemic level, inside the homily genre.
- **The monastic rules** run higher: *Regulae brevius tractatae* 25%, the *Constitutiones
  monasticae* 38% (doubtful; the highest sense-term rate of the volume among segments over 3,000 words, 0.67).
- **The address to young men on Greek literature** (*De legendis libris gentilium*) has no citation
  of Scripture at all in 4.5K words.
- **Sense terms (census_gr):** no τροπολογ- and no ἀλληγορ- in PG 31's 260K words; θεωρία 24 and
  πνευματικός 105 (broad terms, not read here for sense). Basil's eight τροπολογ- (PG 29–30) are the
  whole of it.

### Second repeated-page test (2026-12-08, no tokens)

`census_gr.repeats()` now also drops a page whose word types overlap a kept page within 60 pages at Jaccard >= 0.6
(both >= 25 types). A re-shot page is often blurred, so it agrees with its first copy at the word level but not at
the 60% 5-gram level. The Textus PG column work found 393 such pages that the 5-gram test missed, 137,324 words
(0.44% of the Greek text), mostly PG 39 (68 pages), PG 26 (27) and PG 160 (23); ten were checked against the plates
(gaps 2 and 10) and every one was the same printed page twice. **Like for like on the 73 volumes of the 2026-11-23
run:** 13,948,084 -> 13,897,650 words (-0.36%), 128,181 -> 127,597 citations (-0.46%). The census tables in this
repo were NOT regenerated with it: a full rerun now also reads 68 volumes Kraken has added since (1,997 works,
28.7M words, 205,816 citations through PG 161), and those have not been reviewed. Regenerate the tables, and
update the figures above, together with the next review of the new volumes.

### PG 32–82 added (2026-11-23, no tokens)

Rerun of `usus_pg.py` and `census_gr.py` over everything Kraken has read: **1,065 work segments,
13.95M Greek words, 128,181 citations**, so the Greek run is now 2.6 times its PG 1–31 size. The new
volumes run from Basil's letters (PG 32), Cyril of Jerusalem (33), Macarius and Palladius (34),
Gregory of Nazianzus (35–38), Didymus (39), Asterius, Nemesius and others (40), Epiphanius (41–43),
Gregory of Nyssa (44–46) and Chrysostom (47–64), through the mixed fifth-century volumes (65–66,
with Theodore of Mopsuestia in 66), to Cyril of Alexandria (70, 77) and Theodoret (80–82). Contents
are as the running heads show them.

**The gap in the run.** Eleven tomes have no archive.org scan, so Kraken skipped them: PG 67–69,
71–76 and 78–79. They hold most of Cyril of Alexandria and the church historians, so Cyril is
counted only from PG 70 (Isaiah) and PG 77 (letters, Paschal homilies and the *Collectanea*).

**Pooled authority share (`usus-pg-genre.tsv`):** commentary 14%, polemic-dogmatic 21% (15% and 22%
over PG 1–31). The genre gap holds. Homily is now the second-largest genre (181 segments, 2.83M
words, against 60 before), carried by Chrysostom; its authority share is 13%, the commentary level.

**Sense terms (census_gr, `sensus/census/gr-terms.tsv`).**
- **τροπολογ- is almost gone after Origen and Basil:** 9 in the 8.69M new words (0.1 per 100K).
  Gregory of Nyssa has 2 (PG 44); none of the other new volumes has more than one.
- **Theodoret prefers τροπικῶς:** 104 in PG 81 (the prophets and the Song), more than half of the
  190 in PG 32–82.
- **ἀλληγορ-** runs at 1.4 per 100K in the new volumes. Didymus (PG 39, 18) and the Chrysostom
  volume PG 56 (15) have the most.
- **ἀναγωγ-:** 126, with 33 in PG 55 (Chrysostom on the Psalms).

**Three new formula windows (12 in all; 9 through PG 31).** All three are in `gr-formulas.tsv`.
- **Gregory of Nyssa, *De vita Moysis* (PG 44 p. 191, col. ≈331):** ἱστορία, ἀναγωγή and τυπικῶς
  together. The history of the law of the sinning soul is read "προς την αναγωγην του νοηματος".
- **Gregory of Nyssa, *In Canticum* (PG 44 p. 488, col. ≈757):** the classic statement of names not
  mattering. Whether one calls the reading of the Song "ἀναγωγή, τροπολογία, ἀλληγορία or anything
  else", the name makes no difference so long as the sense profits. This is the one window in the
  run that sets all three names side by side and declares them interchangeable.
- **PG 61 p. 688 (col. ≈753), printed under Chrysostom (*Contra Iudaeos, in serpentem aeneum*):**
  a warning, "φευγε τας βεβιασμενας αλληγοριας". Sometimes Scripture itself gives the eyes for
  θεωρία, sometimes it teaches τροπολογεῖν, but where the history is laid bare one should not force
  it. Attribution not checked; the head places it in the Chrysostom volumes, and PG 61 holds spuria.

**Works worth reading next (segments over 10,000 words; not yet checked against the page):**
- **Gregory of Nyssa, *De vita Moysis* (PG 44):** sense terms 1.66 per 1,000 but only 1.7
  citations per 1,000 and authority 40%. A work about reading that seldom quotes. The
  Ps.-Dionysius pattern, in a work the title rule misfiles as history-hagiography.
- **The PG 77 *Collectanea* (pp. 584–643):** sense terms 4.76 per 1,000, the highest rate of any
  segment over 10,000 words in the whole run, above Ps.-Dionysius (3.5–4.0). Not yet read. It could
  be real or a segmentation artefact, and should be looked at before it is cited.
- **Theodoret on the prophets and Paul (PG 81–82):** the densest citation in the new volumes, 20–23
  per 1,000 and 19–25% matched Scripture. Most of them are filed as "other" by the title rule
  (see Limits).
- **Didymus, *De Trinitate* I–II (PG 39):** authority 29% and 41%, at 18–19 citations per 1,000.
  This is the polemic-dogmatic pattern at commentary density.

**Limits, sharpened by this run.**
- **"other" is now 624 of 1,065 segments (6.5M words).** The title rule catches "homil", "comment"
  and "epist", and misses most of the OCR-garbled heads ("isale", "zacharle", "quaest ingenes").
  Read the works table, not the pooled genres, until the rule is extended.
- **Some heads are scanner noise ("google", empty heads).** These form their own segments, as
  before.

### PG 83–161 and the eleven gap tomes added (2026-12-12, no tokens)

Kraken finished every PG tome it has a source for on 2026-12-12, and `usus_pg.py`, `census_gr.py`, `verses_xlang.py`
and `site_charts.py` were rerun with both repeated-page tests. **2,241 work segments, 33.74M Greek words, 242,158
citations** (was 1,065 / 13.95M / 128,181 for PG 1–82). PG 67–69, 71–76 and 78–79, the gap recorded below, are now
counted. `census_gr.py` counts 34.69M words over 194 volume units and translation files, a different denominator.
The new volumes have been read only as tables, not against the pages.

**Pooled authority share (B1+B2; `usus-pg-genre.tsv`), with the PG title extension below:** commentary 15% (203
segments, 6.13M words), polemic-dogmatic 23% (128 segments, 2.83M). Before the extension: 14% and 22% (131 and 117
segments); through PG 82: 14% and 21%. Homily is 14% (230 segments, 3.40M), the commentary level.

**Title extension (2026-12-13).** `usus_pg.pg_genre()` adds Latin and OCR-variant heads (enarratio, evangelium,
isaiam, antirrheticus, annalium and kin) for PG segments the shared rule leaves "other". The patterns were chosen
from the headings, but after the first pooled figures had been seen; both sets of figures are given above.

**Formula windows: 15** (`sensus/census/gr-formulas.tsv`), two new since the last table:
- **PG 128 p. 40 (col. ≈71), Euthymius Zigabenus, preface to the Psalter commentary:** not every saying is to be
  examined in one way, whether by history, prophecy, allegory or moral teaching. A real statement of method, twelfth
  century. Read from Kraken text only.
- **PG 143 p. 574 (col. ≈1089): do not cite as a Greek author's formula.** The running head is *Possini
  Observationum*, a seventeenth-century editor's notes. Needs reading before it is counted.

**Limits.** **"other" is still 1,289 of 2,241 segments and 14.8M of the words:** many heads name only an author.
The site's loan-word chart takes Greek from PG 1–86 only, to match the Latin cut at 600.

### The five-language verse chart takes its Greek from Migne (2026-12-14, no tokens)

`verses_xlang.greek()` had read only the 165 Perseus and First1KGreek Christian works; the 2026-12-12 note above that it
was rerun with the PG did not change its source. It now reads PG 1–86 (the Latin cut at 600), split into works by
`usus_pg.segments`, 1,147 works of 1,000+ words, without PG 15–16 (the Hexapla is Bible text). Same Bible, same
5-gram rule; the other four columns are byte-identical. Matt 28:19 is now first in Greek (154 works; was third);
"one commandment in a fifteenth of Greek works" (Exod 20:3) is now one in forty; verses in all five: 21 (was 18).

## 4. Syriac: the Digital Syriac Corpus (2026-11-15, no tokens)

**Corpus and method.** `scripts/usus_syriac.py`.
- **Texts:** Oxford-BYU Digital Syriac Corpus (CC BY 4.0), 632 TEI files. Its 27 NT books are taken
  out of the corpus and join the Bible index.
- **Bible:** Peshitta OT (ETCBC, MIT) plus that NT, 536K words.
- **Size:** 2.06M words; 330 works of 1,000+ words; 3,418 citations.
- **Normalisation:** vowel points and marks removed. Every list item may carry the proclitics w-, d-,
  b-, l-.
- **Lists:** frozen 2026-11-15 after one count of candidate forms, before any result was read.
  **They are provisional, pending a Syriacist's review.**

**Check of the matching.** Precision is good: the sampled spans include Gen 9:28, Jer 8:23 ("O that
my head were waters"), Mt 8:22, Mt 21:38–39, Ex 4:11, Ps 42:2 and Hag 2:17. Recall is low,
especially in the verse homilies, where metre reshapes the wording: Narsai and Jacob of Serugh find
0.17 citations per 1,000 words. **Syriac citation rates are floors.** Compare them within Syriac,
prose with prose, not with the Greek and Latin rates.

| | works | words | cites/1k | authority | C1/1k | C2/1k |
|---|---:|---:|---:|---:|---:|---:|
| commentary | 26 | 0.23M | 2.29 | **16%** | 0.44 | 2.62 |
| polemic-dogmatic | 34 | 0.15M | 5.38 | **50%** | 0.31 | 1.63 |
| homily (mostly verse *memre*) | 89 | 0.30M | 0.21 | 24% | 1.09 | 2.79 |
| hymn-verse | 65 | 0.18M | 1.08 | 49% | 0.82 | 2.06 |
| history-hagiography | 22 | 0.34M | 1.64 | 35% | 0.88 | 0.84 |

**Findings**
1. **The structural result holds in a third language.** Commentary introduces Scripture as authority
   least (16%, mostly Dionysius bar Salibi) and polemic most (50%). That is the order found in Greek
   and in every Latin century with enough text to compare (section 2).
2. **Aphrahat is the Syriac Athanasius.** He is a contemporary, and the *Demonstrations* are filed as
   polemic by the title rule. He has the highest citation rate of any author with over 10K words (9.95 per 1,000; Barlaha, 9.5K words, has 16.4), half
   of it introduced as authority (51%), and almost no sense vocabulary (0.10). He argues from
   Scripture without naming its senses.
3. **The verse homilists name the senses most.** Narsai (C1 1.29), Jacob of Serugh (0.97) and Isaac
   of Nineveh (1.43) are high. So is Timothy II's commentary on the mysteries, the liturgy and
   sacraments.

## 5. Rabbinic Hebrew and Aramaic: Sefaria (2026-11-15, no tokens)

**Corpus and method.** `scripts/usus_rabbinic.py`, lists in `scripts/lists_rabbinic.py`.
- **Texts:** Sefaria, open-licence editions only (licence of every edition checked; 40 texts swapped
  to an open edition, 7 dropped). Mishnah, Tosefta (each tractate once, Lieberman preferred), both
  Talmuds, the halakhic midrashim, Bereshit Rabbah, Pesikta de-Rav Kahana, Avot de-Rabbi Natan.
- **Dropped from Sefaria for licence, then recovered** from Hebrew Wikisource (CC BY-SA, the Vilna
  text, fetched 2026-11-15): Vayikra, Eikhah, Ruth, Esther and Shir HaShirim Rabbah, and a complete
  Bereshit Rabbah (141K words; Sefaria's open copy was partial); also Sifra (Malbim edition's base
  text, 131K) and the Mekhilta de-R. Yishmael (76K). All seven texts dropped for licence are now in.
- **Bible:** Tanakh, unpointed, Public Domain. **Size:** 4.03M words; 210 works of 1,000+ words;
  19,860 citations.
- **Lists:** frozen 2026-11-15 after one frequency count, before any result was read. **Provisional,
  pending a reader of rabbinic Hebrew and Aramaic.** One mechanical addition to the window rule:
  phrases are matched first, so the כתיב inside מאי דכתיב ("what is written") counts as a lemma
  question (B4), not as authority.

**Check of the matching.** Precision is good on the sample (Job 28:12–14 after שנאמר in Avot de-R.
Natan; 1 Kgs 20:35–36 after וכתיב; Zech 14:8 after כתיב; Lev 19:17–18 woven into Sifre Devarim).
Recall is low: rabbinic texts often quote three or four words and then write "etc.", which a
5-gram cannot catch. **Rates are floors**, as in Syriac.

| | works | words | cites/1k | authority | B0 none | C1/1k | C2/1k |
|---|---:|---:|---:|---:|---:|---:|---:|
| Talmud (Bavli, Yerushalmi) | 76 | 2.62M | 3.20 | **56%** | 28% | 0.09 | 3.40 |
| law code (Mishnah, Tosefta) | 120 | 0.49M | 1.84 | 43% | 47% | 0.07 | 1.57 |
| halakhic midrash (Mekhilta, Sifra, Sifre, Sifre Zuta, Midrash Tannaim) | 6 | 0.48M | 10.69 | 46% | 37% | 0.42 | **9.81** |
| exegetical midrash (Bereshit, Eikhah, Ruth, Esther, Shir HaShirim Rabbah) | 5 | 0.27M | 12.78 | 40% | 42% | 0.39 | 2.75 |
| homiletic midrash (Vayikra Rabbah, Pesikta de-Rav Kahana) | 2 | 0.13M | 12.78 | **30%** | **61%** | 0.45 | 2.12 |

**Findings**
1. **The order runs from legal argument to preaching.** The Talmud introduces Scripture as
   authority most (56%), then the halakhic midrashim and law codes (46%, 43%), the exegetical
   midrashim (40%), and the homiletic midrashim least (30%), which weave 61% of their verses in with
   no formula. Halakhic midrash is verse-by-verse in form but legal in purpose, and it sits with the
   Talmud, not with the aggadic midrashim. In the Christian corpora the commentaries are lowest;
   here the gradient follows how much the text argues, not whether it is a commentary in form.
   The homiletic end is uneven: the Pesikta is 18%, Vayikra Rabbah 43%.
2. **The halakhic midrashim talk most about how to read** (C2 9.8 per 1,000 words: "this teaches",
   "I would understand", "from here", the inclusion and exclusion terms, *qal va-ḥomer*). That is
   three times the Talmud and six times the law codes.
3. **But they almost never name a sense** (C1 0.42). Reading is talked about as a procedure (rules,
   inferences) rather than as levels. See sensus section 16.
4. **The Mishnah cites least** (0.5–3.6 per 1,000 by order). It is a law code that mostly does not
   argue from Scripture at all.

**Do not compare C2 across languages.** The rabbinic C2 list includes the hermeneutical rules
and the inclusion terms, which have no counterpart in the Greek and Latin lists; the rates are
comparable within this corpus only.

## 6. Coptic: Coptic Scriptorium (2026-11-15, no tokens)

**Corpus and method.** `scripts/usus_coptic.py`, lists in `scripts/lists_coptic.py`.
- **Texts:** 367 open-licence documents (CC BY, CC BY-SA, public domain); NC-licensed lives and
  unlicensed documents skipped. One corpus folder = one work. 282K words; 46 works of 1,000+ words.
- **Bible:** Sahidic OT (CC BY-SA), the Sahidica NT and the Bohairic NT (CC BY-SA). Sahidica
  ("Sahidica - A New Edition of the New Testament in Sahidic Coptic", (c)2000-2006 J Warren Wells,
  www.sahidica.org) is not openly licensed; it is used only as a private matching index, credited,
  and its text is not in this repository (Wilson's ruling, 2026-11-15). Matching is on lemma 5-grams
  of bound groups.
- **Lists:** frozen 2026-11-15 after one frequency count. **Provisional, pending a Coptologist.**
- A parser fix during the run: the Bible files list their annotation attributes in a different order
  from the other corpora, and the first run read nothing from them (12 citations). Fixed to read
  attributes in any order; no list was changed.

**Result: 417 citations** (229 before the Sahidic NT was added). Precision is good (Ps 52:8 "I am like
an olive tree"; "everyone who fears God", Psalms; the Old Testament formula "your servant has found
favour before you", Gen 18:3 and elsewhere). Recall is still low, so rates are floors.

| | works | words | cites/1k | authority | B0 none | C1/1k |
|---|---:|---:|---:|---:|---:|---:|
| history-hagiography | 16 | 106K | 0.84 | 38% | 42% | 0.71 |
| apocryphal-gnostic | 3 | 61K | 1.48 | 40% | 51% | 1.29 |
| monastic (Shenoute, Besa, Pachomius, AP) | 16 | 59K | 2.74 | 34% | 46% | 0.34 |
| homily | 10 | 46K | 1.55 | 42% | 30% | 0.98 |

The authority share is flat across genres (34–42%), and the open Coptic corpus has no commentary and
no polemic, so the genre test cannot be run in Coptic. The monastic texts cite most and name the
senses least: Shenoute's pattern is the Athanasian one (use without hermeneutical talk), but on
counts this small that is an observation, not a finding. What Coptic does give is its sense vocabulary (sensus section 16).
