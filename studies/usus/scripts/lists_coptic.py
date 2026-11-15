"""Frozen lists for usus + sensus over Coptic (Coptic Scriptorium, open-licence documents). No tokens.

FROZEN 2026-11-15, PROVISIONAL: to be reviewed by a Coptologist, as the Syriac lists await a Syriacist. Drafted
from the Greek lists (Coptic borrows most of its exegetical vocabulary from Greek) plus native Sahidic forms, then
fixed after ONE count of candidate lemmas and phrases over the corpus (frequencies only; no citations, windows or
results read).

Corpus: 367 open documents, 282K words (bound groups), Bible folders and treebanks excluded; NC-licensed lives,
the Sahidica NT ("academic use only") and unlicensed documents excluded (see ~/patrologia/raw/coptic/README.md).
Units: Coptic Scriptorium's annotation. Single words are matched on the LEMMA (so articles and prefixes need no
handling); phrases on the space-separated NORM sequence, as segmented by Coptic Scriptorium (e.g. ⲉⲧⲉ ⲡⲁⲓ ⲡⲉ).
Window rule as elsewhere: 12 words (bound groups) before a citation, priority B1 > B2 > B4 > B3 > B0; phrases are
matched first and consume their tokens (as for Hebrew).
Counts are lemma counts unless marked (norm).
"""

# --- B: introduction formulas --------------------------------------------------------------------------------
B1 = {'norm': ['ⲥⲏϩ'],                 # 300 (norm) stative of ⲥϩⲁⲓ, "is written" (ⲉⲧ ⲥⲏϩ 191, ⲥⲏϩ ⲅⲁⲣ 33)
      'lemma': ['ⲅⲣⲁⲫⲏ']}              # 169 "Scripture"
B2 = {'lemma': ['ⲁⲡⲟⲥⲧⲟⲗⲟⲥ', 'ⲡⲣⲟⲫⲏⲧⲏⲥ', 'ϫⲟⲉⲓⲥ', 'ⲥⲱⲧⲏⲣ', 'ⲓⲏⲥⲟⲩⲥ', 'ⲭⲣⲓⲥⲧⲟⲥ', 'ⲡⲛⲉⲩⲙⲁ',
                'ⲇⲁⲩⲉⲓⲇ', 'ⲙⲱⲩⲥⲏⲥ', 'ⲡⲁⲩⲗⲟⲥ', 'ⲡⲉⲧⲣⲟⲥ', 'ⲓⲱϩⲁⲛⲛⲏⲥ', 'ⲥⲟⲗⲟⲙⲱⲛ', 'ⲏⲥⲁⲓⲁⲥ', 'ⲓⲉⲣⲏⲙⲓⲁⲥ',
                'ⲓⲉⲍⲉⲕⲓⲏⲗ', 'ⲉⲍⲉⲕⲓⲏⲗ', 'ⲇⲁⲛⲓⲏⲗ', 'ⲉⲩⲁⲅⲅⲉⲗⲓⲟⲛ', 'ⲯⲁⲗⲙⲟⲥ', 'ⲛⲟⲙⲟⲥ']}
      # 172 241 1630 328 763 516 417 / 107 80 68 51 216 49 21 6 / 5 2 34 76 39 77  (ⲡⲛⲉⲩⲙⲁ as in Syriac ܪܘܚܐ)
B4 = {'phrase': ['ⲡ ϣⲁϫⲉ ⲉⲛⲧ']}      # 83 (norm) "the word which (he said)"
B3 = {'lemma': ['ϫⲱ', 'ⲡⲉϫⲉ', 'ⲁϣⲕⲁⲕ', 'ⲧⲁϣⲉⲟⲉⲓϣ']}   # 3100 2118 9 42 "say", "said", "cry out", "proclaim"

# --- C1: sense terms (sensus families): L letter, A figure, S spiritual/contemplation -------------------------
TERMS = [
    ('ⲥⲁⲣⲕⲓⲕⲟⲥ fleshly', 'L', 'core', {'lemma': ['ⲥⲁⲣⲕⲓⲕⲟⲥ', 'ⲥⲁⲣⲕⲓⲕⲟⲛ']}),          # 3 / 10
    ('ⲓⲥⲧⲟⲣⲓⲁ history (loan)', 'L', 'core', {'lemma': ['ⲓⲥⲧⲟⲣⲓⲁ']}),                 # 0
    ('ⲕⲁⲧⲁ ⲥⲁⲣⲝ according to the flesh', 'L', 'broad', {'phrase': ['ⲕⲁⲧⲁ ⲥⲁⲣⲝ']}),  # 32 (often christological)
    ('ⲁⲗⲗⲏⲅⲟⲣⲓⲁ allegory (loan)', 'A', 'core', {'lemma': ['ⲁⲗⲗⲏⲅⲟⲣⲓⲁ']}),          # 0
    ('ⲧⲩⲡⲟⲥ type', 'A', 'core', {'lemma': ['ⲧⲩⲡⲟⲥ']}),                              # 96
    ('ⲥⲩⲙⲃⲟⲗⲟⲛ symbol', 'A', 'core', {'lemma': ['ⲥⲩⲙⲃⲟⲗⲟⲛ']}),                      # 6
    ('ⲁⲓⲛⲓⲅⲙⲁ riddle', 'A', 'core', {'lemma': ['ⲁⲓⲛⲓⲅⲙⲁ']}),                        # 5
    ('ⲡⲁⲣⲁⲃⲟⲗⲏ parable', 'A', 'broad', {'lemma': ['ⲡⲁⲣⲁⲃⲟⲗⲏ']}),                    # 24
    ('ϩⲓⲕⲱⲛ image', 'A', 'broad', {'lemma': ['ϩⲓⲕⲱⲛ', 'ϩⲉⲓⲕⲱⲛ']}),                   # 74 / 9
    ('ⲥⲙⲟⲧ form, likeness', 'A', 'broad', {'lemma': ['ⲥⲙⲟⲧ']}),                       # 170
    ('ⲙⲩⲥⲧⲏⲣⲓⲟⲛ mystery', 'A', 'broad', {'lemma': ['ⲙⲩⲥⲧⲏⲣⲓⲟⲛ']}),                  # 1077 (mostly Pistis Sophia)
    ('ⲡⲛⲉⲩⲙⲁⲧⲓⲕⲟⲥ spiritual', 'S', 'core', {'lemma': ['ⲡⲛⲉⲩⲙⲁⲧⲓⲕⲟⲥ', 'ⲡⲛⲉⲩⲙⲁⲧⲓⲕⲟⲛ', 'ⲡⲛⲉⲩⲙⲁⲧⲓⲕⲱⲥ']}),  # 4 / 54 / 1
    ('ⲑⲉⲱⲣⲓⲁ contemplation', 'S', 'core', {'lemma': ['ⲑⲉⲱⲣⲓⲁ', 'ⲑⲉⲱⲣⲉⲓ']}),          # 7 / 43
    ('ⲁⲛⲁⲅⲱⲅⲏ anagogy (loan)', 'S', 'core', {'lemma': ['ⲁⲛⲁⲅⲱⲅⲏ']}),                # 0
    ('ⲧⲣⲟⲡⲟⲗⲟⲅⲓⲁ tropology (loan)', 'S', 'core', {'lemma': ['ⲧⲣⲟⲡⲟⲗⲟⲅⲓⲁ']}),         # 0
]

# --- C2: reading verbs ---------------------------------------------------------------------------------------
C2 = {'lemma': ['ϩⲉⲣⲙⲏⲛⲉⲩⲉ', 'ϩⲉⲣⲙⲏⲛⲉⲓⲁ', 'ⲥⲏⲙⲁⲛⲉ', 'ⲛⲟⲉⲓ', 'ⲛⲟⲏⲙⲁ', 'ⲉⲝⲏⲅⲏⲥⲓⲥ'],   # 6 13 11 104 27 2
      'phrase': ['ⲉⲧⲉ ⲡⲁⲓ ⲡⲉ', 'ⲉⲧⲉ ⲡⲉⲓ ⲡⲉ', 'ⲉⲧⲉ ⲧⲁⲓ ⲧⲉ', 'ⲉⲧⲉ ⲛⲁⲓ ⲛⲉ']}       # 112 1 26 43 "that is"

# --- C3: Scripture named as text -----------------------------------------------------------------------------
C3 = {'lemma': ['ⲅⲣⲁⲫⲏ', 'ϣⲁϫⲉ']}     # 169 / 1465 (ϣⲁϫⲉ "word", in parallel with Syriac ܡܠܬܐ)

# --- Genre: by Coptic Scriptorium corpus folder (frozen; first match wins) ------------------------------------
GENRE = [(r'^(pistis-sophia|thomas-gospel|mysteries-john|acts-pilate|lament-mary)$', 'apocryphal-gnostic'),
         (r'^(shenoute-|besa-letters|abraham|pachomius-instructions|johannes-canons|AP$)', 'monastic'),
         (r'^(pseudo-|proclus-homilies)', 'homily'),
         (r'^(life-|martyrdom-|mercurius|helias|dormition-john|john-constantinople|theodosius-alexandria|bohairic-life-|bohairic-lausiac)', 'history-hagiography'),
         (r'^(doc-papyri|magical-papyri|lit-fragments)$', 'papyri')]
# Note: the open Coptic corpus has NO commentary and no polemic genre, so the commentary-vs-polemic test
# cannot be run in Coptic. What Coptic can test: sense vocabulary across monastic, homiletic and Gnostic texts.

# --- Counted and NOT listed -------------------------------------------------------------------------------
# ⲉⲓⲙⲉ 410 "know, understand": general, not reading-specific. ⲟⲩⲱϩⲙ 114: "interpret" but mostly "answer".
# ⲙⲉⲧⲁⲛⲟⲉⲓ: repentance (stem collision). ⲥϩⲁⲓ lemma 462: the verb "write" generally (its stative ⲥⲏϩ is B1).
# ⲗⲟⲅⲟⲥ 57: mostly the Logos. ⲅⲣⲁⲙⲙⲁ, ⲉⲓⲕⲱⲛ, ⲥⲏⲙⲉⲓⲟⲛ, ⲣⲏⲧⲟⲛ, ⲙⲛⲧⲡⲛⲉⲩⲙⲁⲧⲓⲕⲟⲥ: 0.
# Bible index for matching: Sahidic OT (CC BY-SA) + Bohairic NT (CC BY-SA) on lemma 5-grams; from 2026-11-15 also
# the Sahidica NT (Wells), as a private matching index only (Wilson's ruling; see usus_coptic.py). Rates are floors.
