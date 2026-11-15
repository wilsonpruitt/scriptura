"""Frozen lists for usus + sensus over rabbinic Hebrew/Aramaic (Sefaria, open-licence texts). No tokens.

FROZEN 2026-11-15, PROVISIONAL: to be reviewed by a reader of rabbinic Hebrew and Aramaic, as the Syriac lists await
a Syriacist. Drafted from the standard rabbinic formula repertoire, then fixed after ONE count of candidate forms
over the corpus (frequencies only; no citations, windows or results read). Forms that were counted and left out are
listed at the end with the reason, so the exclusions are visible.

Text: unpointed; nikkud and cantillation removed; gershayim kept (ת"ל, הקב"ה). Prefixes: formulas are listed as
exact forms, with optional ו- only ("and"); sense terms may carry up to two proclitics [ובכלמהשד].
Matching rule (same as Greek/Latin/Syriac): the 12 words before a citation are searched; class priority
B1 > B2 > B4 > B3 > B0. One Hebrew-specific mechanical rule: multi-word phrases are matched first and their tokens
are consumed, so the כתיב inside "מאי דכתיב" counts as B4 (the lemma question), not B1. A bare דכתיב elsewhere in
the window still counts as B1.
Corpus counts below are over the 241 texts with Tosefta Vilna left out (Lieberman preferred where both exist).
"""

# --- B: introduction formulas --------------------------------------------------------------------------------
# B1 authority: Scripture as written, divine text
B1 = ['שנאמר',            # 6123 "as it is said" - the tannaitic formula
      'כתיב', 'דכתיב', 'וכתיב', 'כדכתיב',   # 2604 / 3917 / 969 / 69, Aramaic "it is written"
      'שכתוב', 'ככתוב', 'כתוב',             # 261 / 23 / 706
      'הכתוב',            # 1407 "Scripture"
      'אמר קרא',          # 724 "the verse says"
      'תלמוד לומר', 'ת"ל',                  # 2182 / 3272 "Scripture teaches, saying"
      'אמר רחמנא',        # 292 "the Merciful One said" (= the Torah says)
      'וכן הוא אומר', 'וכה"א', 'הרי הוא אומר',   # 434 / 29 / 211 "and so it says"
      'לפי שנאמר', 'ממשמע שנאמר']            # 93 / 68
# B2 named speaker or book
B2 = ['משה', 'דוד', 'ישעיה', 'ישעיהו', 'ירמיהו', 'יחזקאל', 'הנביא', 'נביא', 'הנביאים',
      'הקדוש ברוך הוא', 'הקב"ה', 'רחמנא', 'התורה', 'תורה']
# B4 lemma / deixis: the verse as the object of a question or comment
B4 = ['מאי דכתיב', 'מאי קרא', 'האי קרא',  # 358 / 58 / 24 "what is (the meaning of) what is written"
      'מה תלמוד לומר', 'מה ת"ל',            # 390 / 495 "why does Scripture say"
      'הדא הוא דכתיב', 'היינו דכתיב',        # 81 / 158 "that is what is written"
      'מנא הני מילי', 'מנה"מ',              # 125 / 35 "whence these words?"
      'פתח ר\'', 'פתח רבי',                # 8 / 12 the proem opening
      'לכך נאמר', 'לא נאמר']                # 167 / 212
# B3 bare verb (in rabbinic texts mostly a sage speaking: reported, never read as Scripture-specific)
B3 = ['ואומר', 'אומר', 'אמר', 'אמרו']

# --- C1: sense terms (sensus families) ----------------------------------------------------------------------
# L plain sense, A figure, S esoteric/higher. 'core' enters C1; 'broad' is counted and reported only.
TERMS = [
    ('פשוטו its plain sense', 'L', 'core', ['פשוטו', 'פשטיה', 'פשטא']),                 # 7 / 5 / 6
    ('אין מקרא יוצא מידי פשוטו', 'L', 'core', ['אין מקרא יוצא מידי פשוטו']),           # 3
    ('כמשמעו as it means', 'L', 'core', ['כמשמעו', 'כמשמעה']),                        # 77 / 5
    ('ככתבו as written', 'L', 'core', ['ככתבו']),                                     # 7
    ('דברה תורה כלשון בני אדם', 'L', 'core', ['דברה תורה כלשון בני אדם']),            # 31
    ('פשט (also "stretch")', 'L', 'broad', ['פשט']),                                  # 70
    ('משל למה / משל למלך parable', 'A', 'core', ['משל למה הדבר דומה', 'משל למלך']),    # 98 / 72
    ('דוגמא figure, example', 'A', 'core', ['דוגמא', 'דוגמה']),                       # 21 / 5
    ('רמז hint', 'A', 'core', ['רמז', 'רמזו']),                                      # 63 / 3
    ('דורשי רשומות/חמורות allegorists', 'A', 'core', ['דורשי רשומות', 'דורשי חמורות', 'כמין חומר']),  # 8 / 3 / 4
    ('משל (also "rule")', 'A', 'broad', ['משל']),                                     # 906
    ('סימן sign (also mnemonic)', 'A', 'broad', ['סימן']),                             # 559
    ('מעשה מרכבה / בראשית', 'S', 'broad', ['מעשה מרכבה', 'מעשה בראשית']),             # 3 / 22
    ('סוד secret', 'S', 'broad', ['סוד']),                                            # 35
]
# D derash: the rabbinic name for interpretive reading; reported as its own family AND counted in C2.
DERASH = ['דרש', 'דורש', 'דרשו', 'דורשין', 'דרשה', 'מדרש', 'אין דורשין']   # 482 / 173 / 75 / 75 / 15 / 99 / 18

# --- C2: reading verbs and moves ----------------------------------------------------------------------------
C2 = DERASH + [
    'מלמד', 'ללמדך', 'למדנו', 'הא למדת', 'מכאן',               # 1411 / 173 / 215 / 59 / 1313 "this teaches"
    'מגיד', 'בא הכתוב', 'הכתוב מדבר',                          # 361 / 128 / 404
    'שומע אני', 'אין לי אלא',                                  # 282 / 838 "I would understand", "I have only"
    'מאי משמע', 'משמע', 'שמע מינה', 'ש"מ',                    # 99 / 714 / 787 / 788 "infer from it"
    'היינו', 'כלומר', 'דהיינו',                                # 1339 / 35 / 33 "that is"
    'קל וחומר', 'ק"ו', 'גזירה שוה', 'ג"ש',                     # 483 / 352 / 97 / 24 the middot
    'להביא', 'למעט', 'ריבה', 'מיעט', 'ריבוי', 'מיעוט', 'לא נצרכה']   # inclusion / exclusion

# --- C3: Scripture named as text ----------------------------------------------------------------------------
C3 = ['מקרא', 'המקרא', 'פסוק', 'הפסוק', 'פסוקא', 'קראי', 'כתובים', 'דברי תורה', 'כתבי הקדש', 'כתבי הקודש']

# --- Genre: by Sefaria category (frozen) --------------------------------------------------------------------
# Added 2026-11-15 (mapping only, no list change): the Hebrew Wikisource midrashim (CC BY-SA), filed by the standard
# classification - exegetical: Bereshit, Eikhah, Ruth, Esther, Shir HaShirim Rabbah; homiletic: Vayikra Rabbah.
# Sifra and the Mekhilta de-R. Yishmael (Wikisource) are halakhic midrash.
GENRE = [('Wikisource/ספרא', 'commentary-halakhic'), ('Wikisource/מכילתא', 'commentary-halakhic'),
         ('Wikisource/ויקרא רבה', 'homily'), ('Wikisource/', 'commentary'),
         ('Midrash/Aggadah/Midrash Rabbah/Bereshit Rabbah', 'commentary'),   # exegetical midrash, verse by verse
         ('Midrash/Aggadah/Pesikta DeRav Kahana', 'homily'),                 # homiletic midrash
         ('Midrash/Halakhah/', 'commentary-halakhic'),                        # verse-by-verse legal midrash
         ('Mishnah/', 'law-code'), ('Tosefta/', 'law-code'),
         ('Talmud/Bavli/Minor Tractates/Avot DeRabbi Natan', 'other'),
         ('Talmud/', 'talmud')]

# --- Counted and NOT listed -------------------------------------------------------------------------------
# ירמיה 1635: overwhelmingly R. Yirmeyah, the sage (ירמיהו kept). שלמה 474: also "whole". מאי 9333 / מהו 3452:
# general "what". יכול 3393: general "can". קרא 2428 alone: also "read/call" (kept only in phrases). מכלל 786:
# general "from the rule". פשוטו של מקרא: 0. כמו שכתוב, זה שאמר הכתוב, רמז לדבר, דרך משל: 0 (medieval idiom).
# The fourfold PaRDeS (פשט רמז דרש סוד as named levels) is 13th-century; it is NOT a list, it is the control.
