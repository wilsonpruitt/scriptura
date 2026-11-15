#!/usr/bin/env python3
"""usus, Greek pilot: how Scripture is cited, introduced and talked about, per work. No tokens.

    python3 -I studies/usus/scripts/usus.py

Corpus: the Christian works of Perseus canonical-greekLit + First1KGreek (selection, editions and author
classes from sensus/scripts/census_classical.py). Bible: LXX (First1KGreek tlg0527) + NT (Perseus tlg0031).
Every list below is FROZEN as of 2026-11-15 (PLAN.md); change it only with a dated note in STUDY.md.
Genre rule v2 (2026-11-15, after the pilot's unplaced-title list, before any result was read): 'prophet' added to
commentary (Cyril, In XII Prophetas); class history-hagiography added; then 'xii prophet' (commentary) and class treatise (titles beginning 'De ').
Formula lists B and C unchanged.

Writes studies/usus/census/
  usus-works.tsv     one row per work, all measures
  usus-genre.tsv     measures pooled by genre
  usus-authors.tsv   measures pooled by author x genre
  usus-sample.tsv    200 citations (fixed seed) with their 12-word lead-in and the class assigned
"""
import collections, glob, os, random, re, sys
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'sensus', 'scripts'))
import census_classical as CC, census_gr as C

OUT = os.path.join(HERE, 'census')
N = 5            # n-gram length for a scriptural match
LEAD = 12        # words before a citation searched for its formula

# --- A: matching. A 5-gram counts only if it has at least 2 words outside this function-word list,
# so stock phrases ("και ειπεν αυτω ο") do not count as Scripture.
STOP = set('και ο η το του τησ τω τη των τοισ ταισ τον την τα οι αι εν εισ εκ εξ απο προσ δια επι κατα μετα περι παρα υπο υπερ '
           'αυτοσ αυτου αυτω αυτον αυτη αυτησ αυτην αυτοι αυτων αυτοισ αυτουσ δε γαρ ουν μεν ουκ ου ουχ μη οτι ινα ωσ καθωσ '
           'εστιν εστι ην ειναι εγω συ ημεισ υμεισ μου σου ημων υμων μοι σοι με σε ημιν υμιν ημασ υμασ τισ τι τουτο ταυτα ουτοσ '
           'εκεινοσ οσ ο αν εαν ει και'.split())

# --- B: introduction formulas, searched in the LEAD words before the citation. Priority B1 > B2 > B4 > B3 > B0.
B1 = re.compile(r'\b(γεγραπται|γεγραμμενον εστι\w*|γραφη|γραφησ|γραφαι|γραφων|γραφαισ|γραφην|θεοπνευστ\w*|λογια|λογιων|λογιοισ)\b')
B2 = re.compile(r'\b(αποστολοσ|αποστολου|προφητησ|προφητου|προφηται|κυριοσ|σωτηρ|χριστοσ|δαυιδ|δαβιδ|μωυσησ|μωσησ|μωυσεωσ|παυλοσ|ησαιασ|'
                r'ιερεμιασ|ιεζεκιηλ|δανιηλ|ευαγγελιστησ|ευαγγελιον|ιωαννησ|ματθαιοσ|λουκασ|ψαλμωδοσ|μελωδοσ|σολομων|πετροσ|ιακωβοσ|'
                r'ψαλμοσ|ψαλμω|ψαλμοισ|νομοσ|νομω|πνευμα)\b')
B4 = re.compile(r'\b(το ειρημενον|το λεγομενον|το ρητον|τα ρητα|το γεγραμμενον|η λεξισ|επαγει|επιφερει|ειτα|προσ το|το δε|το μεν)\b')
B3 = re.compile(r'\b(φησι|φησιν|λεγει|ειπεν|εφη|λεγων|ειρηται|λελεκται|βοα|κραζει)\b')

# --- C: talk about reading, counted over the whole work (per 1,000 words and per citation).
C1 = re.compile('|'.join(rf'(?:\b(?:{rx})\b)' for t, f, g, rx in C.TERMS if g == 'core'))         # sensus core terms
C2 = re.compile(r'\b(νοειν|νοητεον|νοουμεν|νοησαι|εκλαμβαν\w*|εξηγ\w*|ερμην\w*|σημαιν\w*|δηλοι|δηλουται|δηλουσθαι|αινιττ\w*|'
                r'αινισσ\w*|τουτεστι|τουτεστιν|τροπικ\w*|σημαινομεν\w*|διανοια|διανοιαν|διανοιασ)\b')
C3 = re.compile(r'\b(γραφ(?:η|ησ|ην|αι|ων|αισ|ασ)|λεξ(?:ισ|εωσ|ει|ιν)|ρητ(?:ον|ου|ω|α|ων)|γραμμα(?:τοσ|τι)?)\b')

# --- E: genre from the title, first match wins (on the CTS title, lower-cased, accents off).
GENRE = [
    ('commentary', r'comment|commentar|\bin (genesim|exodum|lev|num|deut|ios|iud|reg|psalm|prov|eccl|cant|iob|esai|isai|ier|ezech|dan|'
                   r'prophet|osee|ioel|amos|abd|ion|mich|nah|hab|soph|agg|zach|mal|matt|marc|luc|ioh|ioann|evang|act|rom|cor|gal|eph|phil|col|thess|'
                   r'tim|tit|philem|hebr|iac|pet|apoc)|expositio|explanatio|xii prophet|selecta|scholia|quaestiones in|fragmenta in|catena|interpretatio|'
                   r'υπομνημ|ερμηνει'),
    ('homily', r'homil|sermo|oratio in|orationes in|tractat|ομιλι|λογοσ εισ'),
    ('polemic-dogmatic', r'contra|adversus|adv\.|refutatio|apolog|de trinitate|de fide|de incarnatione|de spiritu|de principiis|'
                         r'elench|haeres|panarion|ancoratus|oratio(nes)? .*arian|demonstratio|praeparatio|protrepticus|ad graecos|'
                         r'ad autolycum|legatio|dialog|κατα |ελεγχ'),
    ('letter', r'epist|ad [a-z]+um$|επιστολ'),
    ('treatise', r'^de |quis di'),
    ('history-hagiography', r'histor|chronic|bellis|vita|vitae|acta|martyr|laudibus|ιστορι|βιοσ'),
]
GENRE = [(g, re.compile(rx)) for g, rx in GENRE]


def genre(title):
    t = C._n(title)
    return next((g for g, rx in GENRE if rx.search(t)), 'other')


def words(path):
    segs = CC.segments(open(path, encoding='utf-8', errors='replace').read())
    return re.findall(r'[α-ω]+', C._n(' '.join(t for _, t in segs)))


def bible_index():
    grams = set()
    files = glob.glob(os.path.join(CC.ROOT, 'First1KGreek/data/tlg0527/*/*grc*.xml')) + \
            glob.glob(os.path.join(CC.ROOT, 'canonical-greekLit/data/tlg0031/*/*grc*.xml'))
    nw = 0
    for f in files:
        w = words(f); nw += len(w)
        for i in range(len(w) - N + 1):
            g = tuple(w[i:i + N])
            if sum(x not in STOP for x in g) >= 2:
                grams.add(g)
    return grams, nw, len(files)


def measure(w, grams):
    cov = [False] * len(w)
    for i in range(len(w) - N + 1):
        if tuple(w[i:i + N]) in grams:
            for j in range(i, i + N): cov[j] = True
    spans, i = [], 0
    while i < len(w):
        if cov[i]:
            j = i
            while j < len(w) and cov[j]: j += 1
            spans.append((i, j)); i = j
        else:
            i += 1
    cls = []
    for a, b in spans:
        lead = ' '.join(w[max(0, a - LEAD):a])
        c = 'B1' if B1.search(lead) else 'B2' if B2.search(lead) else 'B4' if B4.search(lead) else 'B3' if B3.search(lead) else 'B0'
        cls.append((a, b, c, lead))
    text = ' '.join(w)
    return {
        'words': len(w), 'cites': len(spans), 'cited_words': sum(cov),
        'mean_span': (sum(b - a for a, b in spans) / len(spans)) if spans else 0,
        **{k: sum(1 for x in cls if x[2] == k) for k in ('B1', 'B2', 'B3', 'B4', 'B0')},
        'C1': len(C1.findall(text)), 'C2': len(C2.findall(text)), 'C3': len(C3.findall(text)),
    }, cls


def rates(m):
    k = m['words'] / 1000 or 1
    c = m['cites'] or 1
    return {'cites_per_1k': m['cites'] / k, 'scripture_share': m['cited_words'] / (m['words'] or 1),
            'C1_per_1k': m['C1'] / k, 'C2_per_1k': m['C2'] / k, 'C3_per_1k': m['C3'] / k,
            'R_talk_per_cite': (m['C1'] + m['C2']) / c,
            **{f'{b}_share': m[b] / c for b in ('B1', 'B2', 'B3', 'B4', 'B0')}}


def main():
    grams, nw, nf = bible_index()
    print(f'Bible index: {nf} books, {nw:,} words, {len(grams):,} distinct 5-grams', flush=True)
    eds = CC.editions()
    rows, sample_pool = [], []
    for (a, wk), (corpus, f) in sorted(eds.items()):
        if a in ('tlg0527', 'tlg0031'):
            continue
        group, title = CC.meta(f)
        if CC.kind_of(a, group) != 'christian':
            continue
        w = words(f)
        if len(w) < 1000:
            continue
        m, cls = measure(w, grams)
        g = genre(title)
        rows.append({'author': group, 'tlg': a, 'work': title, 'work_id': wk, 'genre': g, **m, **rates(m)})
        sample_pool += [(group, title, g, c, lead, ' '.join(w[x:y])) for x, y, c, lead in cls]
    os.makedirs(OUT, exist_ok=True)
    cols = list(rows[0])
    def write(name, rs, keys):
        with open(os.path.join(OUT, name), 'w', encoding='utf-8') as o:
            o.write('\t'.join(keys) + '\n')
            for r in rs:
                o.write('\t'.join(f'{r[k]:.3f}' if isinstance(r[k], float) else str(r[k]).replace('\t', ' ') for k in keys) + '\n')
    write('usus-works.tsv', sorted(rows, key=lambda r: (r['author'], r['work'])), cols)
    raw = ['words', 'cites', 'cited_words', 'B1', 'B2', 'B3', 'B4', 'B0', 'C1', 'C2', 'C3']
    def pool(key):
        agg = collections.OrderedDict()
        for r in rows:
            k = key(r)
            a = agg.setdefault(k, {**{x: 0 for x in raw}, 'works': 0, 'span_sum': 0.0})
            for x in raw: a[x] += r[x]
            a['works'] += 1; a['span_sum'] += r['mean_span'] * r['cites']
        out = []
        for k, a in agg.items():
            a['mean_span'] = a['span_sum'] / (a['cites'] or 1)
            out.append({'key': ' | '.join(k) if isinstance(k, tuple) else k, 'works': a['works'], **{x: a[x] for x in raw},
                        'mean_span': a['mean_span'], **rates(a)})
        return out
    gkeys = ['key', 'works', 'words', 'cites', 'cites_per_1k', 'scripture_share', 'mean_span', 'B1_share', 'B2_share', 'B3_share',
             'B4_share', 'B0_share', 'C1_per_1k', 'C2_per_1k', 'C3_per_1k', 'R_talk_per_cite']
    gen = sorted(pool(lambda r: r['genre']), key=lambda r: -r['words'])
    write('usus-genre.tsv', gen, gkeys)
    write('usus-authors.tsv', sorted(pool(lambda r: (r['author'], r['genre'])), key=lambda r: (r['key'])), gkeys)
    random.seed(20261115)
    sample = random.sample(sample_pool, min(200, len(sample_pool)))
    with open(os.path.join(OUT, 'usus-sample.tsv'), 'w', encoding='utf-8') as o:
        o.write('author\twork\tgenre\tclass\tlead_in\tmatched\n')
        for s in sample: o.write('\t'.join(s) + '\n')
    print(f'{len(rows)} Christian works, {sum(r["words"] for r in rows):,} words, {sum(r["cites"] for r in rows):,} citations')
    print(f'{"genre":18}{"works":>6}{"words":>11}{"cites/1k":>9}{"share":>7}{"span":>6}{"B1":>6}{"B2":>6}{"B3":>6}{"B4":>6}{"B0":>6}{"C1/1k":>7}{"C2/1k":>7}{"R":>6}')
    for r in gen:
        print(f'{r["key"]:18}{r["works"]:>6}{r["words"]:>11,}{r["cites_per_1k"]:>9.2f}{r["scripture_share"]:>7.1%}{r["mean_span"]:>6.1f}'
              + ''.join(f'{r[b + "_share"]:>6.0%}' for b in ('B1', 'B2', 'B3', 'B4', 'B0'))
              + f'{r["C1_per_1k"]:>7.2f}{r["C2_per_1k"]:>7.2f}{r["R_talk_per_cite"]:>6.2f}')


if __name__ == '__main__':
    main()
