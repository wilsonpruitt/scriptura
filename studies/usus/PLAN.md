# usus — how Scripture is introduced, used and talked about

**Question (Wilson, 2026-11-15).** From the sensus census: Athanasius "argues from Scripture but
doesn't talk about how to read it." How does Scripture function in dogmatic and apologetic work
against commentary and homily? How is it introduced, and how is it described? The answer should
come from a script, not from judgment.

**Principle.** Every measure is a frozen word list or a mechanical match, fixed in this file before
the first run (as with sensus TERMS). Genre comes from titles by a fixed rule, and every work the
rule cannot place is kept as `other`, not guessed. Results are rates per work, aggregated by genre,
author and century. Nothing is read by a model.

## Measures (per work, and per 1,000-word window)

**A. How much Scripture: citation density.**
- **Greek:** word 5-grams of the work matched against the Septuagint and the Greek NT (Perseus
  `tlg0527`, `tlg0031`), normalised as in sensus (accents off, ς→σ).
  - Density = share of the work's words inside a matched span. A citation is a maximal matched span
    of 5 or more words.
- **Latin:** the existing canon spine (`studies/canon/spine/`), n-gram and inline streams.
- **Output:** citations per 1,000 words, scriptural share of words, mean span length (quotation
  against allusion).

**B. How Scripture is introduced: citation formulas.** A frozen list, sorted into classes. For each
detected citation, look in the 12 words before it for:
- **B1 authority (written, divine):** γέγραπται, ὡς/καθὼς γέγραπται, ἡ γραφὴ λέγει/φησίν, θεία γραφή,
  θεῖα λόγια, θεόπνευστος / *scriptum est*, *sicut scriptum est*, *dicit Scriptura*, *divina
  Scriptura*, *divina eloquia*.
- **B2 speaker:** ὁ ἀπόστολος / ὁ προφήτης / ὁ κύριος / ὁ σωτήρ / Δαυίδ / Μωϋσῆς / Παῦλος
  + λέγει / φησίν / βοᾷ / κράζει / *ait Apostolus*, *dicit Dominus*, *Psalmista*, *propheta
  dicit*.
- **B3 bare verb:** φησί(ν), λέγει, εἶπεν with no named subject / *inquit*, *ait*, *dicit*.
- **B4 lemma / deixis:** τό, τὸ εἰρημένον, τὸ γεγραμμένον, τὸ ῥητόν / *quod dicitur*, *illud*,
  *hoc quod ait*. This is the commentator's pointer.
- **B0 none:** no formula in the window, a woven-in allusion.
- **Output:** the share of citations in each class. The working guess: polemic leans on B1 and B2
  (authority, named witness); commentary on B4 (the lemma) and B3.

**C. How Scripture is described: talk about reading.** Frozen lists.
- **C1 sense terms:** the frozen sensus TERMS, Greek and Latin (letter, allegory, tropology,
  anagogy, spiritual, θεωρία).
- **C2 reading verbs:** νοεῖν, ἐκλαμβάνειν, ἐξηγεῖσθαι, ἑρμηνεύειν, σημαίνει, δηλοῖ, αἰνίττεται,
  τουτέστιν / *intellegere*, *significat*, *exponere*, *id est*, *hoc est*, *figurat*,
  *designat*.
- **C3 Scripture as object:** words naming Scripture as a text (γραφή, λέξις, ῥητόν, γράμμα / *littera*,
  *verba*, *textus*) not inside a citation formula.
- **Output:** rate per 1,000 words and per citation.

**D. The index Wilson's observation names.** The ratio of talk about reading to use:
- **R = (C1 + C2) per citation.** Low R means arguing from Scripture (cites much, interprets
  little). High R means talking about reading it.
- A second axis: B1+B2 share (Scripture as authority) against B4 share (Scripture as lemma).

**E. Genre, by rule from the title** (frozen regex, first match wins; the source is the CTS or TEI
title, or the PG running head):
- **commentary:** Commentari-, Comm., In <Book>, Expositio, Explanatio, Selecta in, Scholia,
  Quaestiones in, Ὑπόμνημα, Ἑρμηνεία;
- **homily:** Homilia, Sermo, Tractatus (in Ioh./Ps.), Ὁμιλία, Λόγος εἰς;
- **polemic and dogmatic:** Contra, Adversus, Adv., Refutatio, Apologia, De Trinitate, De fide,
  Oratio contra, Κατά, Ἔλεγχος;
- **letter:** Epistula, Ep., Ἐπιστολή;
- **other:** everything else (histories, lives, rules, poems), reported but not forced.

## Corpora, in order
1. **Pilot, Greek clean:** the Christian authors of Perseus and First1KGreek (8.0M words, CTS
   titles). Clean text, so the measures are tested without OCR noise.
2. **Latin:** the PL TEI with the canon spine (the citation stream already exists).
3. **Greek PG:** Kraken volumes as they finish, with work and genre from the running heads.
4. **Syriac:** Digital Syriac Corpus against the Peshitta (done; lists in `usus_syriac.py`, provisional).
5. **Rabbinic Hebrew and Aramaic:** Sefaria, open-licence texts only, 3.7M words. Lists frozen 2026-11-15 in
   `scripts/lists_rabbinic.py`, **provisional** pending a reader of rabbinic Hebrew. Genre by Sefaria category.
   The fourfold PaRDeS scheme is 13th-century, so it serves as a control, not a list.
6. **Coptic:** Coptic Scriptorium, open-licence documents only, 282K words. Lists frozen 2026-11-15 in
   `scripts/lists_coptic.py`, **provisional** pending a Coptologist. Genre by corpus folder; there is no commentary
   or polemic genre, so Coptic tests sense vocabulary (monastic, homiletic, Gnostic), not the genre contrast.

Both lists were fixed after one frequency count of candidate forms, before any citation or result was read;
counted-and-excluded forms are recorded in each file with the reason.

## Checks (still no judgment)
- **Formula lists:** before the run, a frozen sample of 200 citations is listed with its 12-word
  windows, so anyone can see what B catches and misses. The lists are not tuned after the run.
- **Genre rule:** the full title → genre table is published. Unplaced titles are counted, not
  hidden.
- **Same author across genres** is the cleanest test (e.g. Origen's *Contra Celsum* against his
  commentaries, Athanasius's *Orationes c. Arianos* against his *Ep. ad Marcellinum* on the
  Psalms). Within one author, style is held constant and genre varies.

## Output
`census/usus-works.tsv` (one row per work, all measures), `usus-genre.tsv`, `usus-authors.tsv`, and
a STUDY.md like sensus. Scripts: `scripts/usus.py` (Greek), `usus_latin.py`.

## Cost
No tokens. Greek n-gram index of LXX + NT, about 0.8M words; the pilot run takes minutes.
