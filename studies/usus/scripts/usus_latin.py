#!/usr/bin/env python3
"""usus, Latin: the Greek pilot's measures over the whole PL (TEI). No tokens.

    python3 -I studies/usus/scripts/usus_latin.py

Same design as usus.py (PLAN.md): a 5-gram match against the Clementine Vulgate (the canon spine's text
and word normalisation), the introducing formula in the 12 words before each citation, and talk about
reading counted over the whole work. Lists FROZEN 2026-11-15; each Latin class answers the Greek class of
the same letter.

Writes studies/usus/census/usus-latin-{works,genre,authors,century,sample}.tsv
"""
import collections, glob, os, random, re, sys
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STUDIES = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(STUDIES, 'canon', 'scripts'))
sys.path.insert(0, os.path.join(STUDIES, 'sensus', 'scripts'))
sys.path.insert(0, os.path.join(HERE, 'scripts'))
import spine, census as LC
from usus import GENRE, genre as _genre

TEI = os.path.expanduser('~/patrologia/sources/pl/tei')
OUT = os.path.join(HERE, 'census')
N, LEAD = 5, 12

# spine.norm_words: lower, j>i, v>u, ae/oe>e, mihi>mi, nihil>nil; the lists below are in that spelling.
STOP = set('et in non est ad cum ut quod qui que quae quia sed si de a ab ex e per autem enim uel aut sicut nec neque '
           'hoc hic haec illud ille illa eius eum eis eos ei ipse ipsa ipsum se sibi suo sua suum nos uos me te mi tibi '
           'nobis uobis meus tuus noster uester ego tu sum es sunt erat esse fuit quis quid omnis omnia omnes ne tunc iam '
           'sic ita etiam quoque dum ubi'.split())

B1 = re.compile(r'\b(scriptum|scriptura|scripture|scripturam|scripturis|scripturarum|eloquium|eloquia|eloquio|eloquiis|'
                r'diuine|diuina|sacra|sacre|pagina|testamento|testamentum)\b')
B2 = re.compile(r'\b(apostolus|apostoli|propheta|prophete|dominus|saluator|christus|dauid|moyses|moses|paulus|isaias|esaias|'
                r'ieremias|ezechiel|daniel|euangelista|euangelium|iohannes|ioannes|mattheus|matheus|lucas|psalmista|salomon|'
                r'petrus|iacobus|psalmus|psalmo|lex|lege|spiritus)\b')
B4 = re.compile(r'\b(quod dicitur|quod dictum est|quod ait|uerba|sequitur|subiungit|subdit|addit|deinde|illud|hoc quod)\b')
B3 = re.compile(r'\b(ait|inquit|dicit|dixit|dicens|dicitur|dictum est|clamat)\b')

# C on a lighter normalisation (lower, j>i, v>u) so the sensus Latin TERMS match as written.
C1 = [re.compile(rf'\b(?:{rx})\b') for t, f, g, rx in LC.TERMS if g == 'core']
C2 = re.compile(r'\b(intel+[ei]g\w*|expon\w*|exposit\w*|interpret\w*|signific\w*|designat\w*|innuit|insinuat\w*|'
                r'id est|hoc est|sensu[ms]?|sensibus)\b')
C3 = re.compile(r'\b(scriptur\w*|lit+er(?:a|ae|am|is)|uerb(?:a|orum|is)|textu[ms]?|lectio\w*)\b')


def light(s):
    return re.sub(r'[^a-z ]+', ' ', s.lower().replace('j', 'i').replace('v', 'u'))


def bible():
    grams = set()
    nw = 0
    for _, w in spine.vulgate():
        nw += len(w)
        for i in range(len(w) - N + 1):
            g = tuple(w[i:i + N])
            if sum(x not in STOP for x in g) >= 2:
                grams.add(g)
    return grams, nw


def genre(title):
    return _genre(title)


def one(args):
    f, grams = args
    body = re.sub(r'\x01[^\x01]*\x01', ' ', spine.body_text(f))
    w = spine.norm_words(body)
    if len(w) < 1000:
        return None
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
        cls.append((c, lead, ' '.join(w[a:b])))
    lt = light(body)
    m = {'words': len(w), 'cites': len(spans), 'cited_words': sum(cov),
         'mean_span': (sum(b - a for a, b in spans) / len(spans)) if spans else 0,
         **{k: sum(1 for x in cls if x[0] == k) for k in ('B1', 'B2', 'B3', 'B4', 'B0')},
         'C1': sum(len(rx.findall(lt)) for rx in C1), 'C2': len(C2.findall(lt)), 'C3': len(C3.findall(lt))}
    random.seed(os.path.basename(f))
    return os.path.basename(f)[:-4], m, random.sample(cls, min(3, len(cls)))


def rates(m):
    k = m['words'] / 1000 or 1
    c = m['cites'] or 1
    return {'cites_per_1k': m['cites'] / k, 'scripture_share': m['cited_words'] / (m['words'] or 1),
            'C1_per_1k': m['C1'] / k, 'C2_per_1k': m['C2'] / k, 'C3_per_1k': m['C3'] / k,
            **{f'{b}_share': m[b] / c for b in ('B1', 'B2', 'B3', 'B4', 'B0')}}


_G = None
def _init(g):
    global _G; _G = g
def _one(f):
    return one((f, _G))


def main():
    grams, nw = bible()
    print(f'Vulgate: {nw:,} words, {len(grams):,} 5-grams', flush=True)
    meta = spine.meta()
    files = sorted(glob.glob(os.path.join(TEI, '*.xml')))
    from concurrent.futures import ProcessPoolExecutor
    rows, pool_s = [], []
    with ProcessPoolExecutor(6, initializer=_init, initargs=(grams,)) as ex:
        for k, r in enumerate(ex.map(_one, files, chunksize=8)):
            if k % 500 == 0: print(f'  {k}/{len(files)}', flush=True)
            if not r: continue
            idno, m, samp = r
            md = meta.get(idno, {})
            title = md.get('title', ''); g = genre(title)
            yr = md.get('author_year', '')
            cen = f'{(int(yr) - 1) // 100 + 1:02d}' if yr.isdigit() else '?'
            rows.append({'idno': idno, 'author': md.get('author', ''), 'year': yr, 'century': cen, 'work': title,
                         'vol': md.get('volume', ''), 'genre': g, **m, **rates(m)})
            pool_s += [(md.get('author', ''), title, g, *s) for s in samp]
    os.makedirs(OUT, exist_ok=True)
    raw = ['words', 'cites', 'cited_words', 'B1', 'B2', 'B3', 'B4', 'B0', 'C1', 'C2', 'C3']
    def write(name, rs, keys):
        with open(os.path.join(OUT, name), 'w', encoding='utf-8') as o:
            o.write('\t'.join(keys) + '\n')
            for r in rs:
                o.write('\t'.join(f'{r[k]:.3f}' if isinstance(r[k], float) else str(r[k]).replace('\t', ' ') for k in keys) + '\n')
    write('usus-latin-works.tsv', sorted(rows, key=lambda r: (r['author'], r['work'])), list(rows[0]))
    def pool(key):
        agg = collections.OrderedDict()
        for r in rows:
            a = agg.setdefault(key(r), {**{x: 0 for x in raw}, 'works': 0, 'span_sum': 0.0})
            for x in raw: a[x] += r[x]
            a['works'] += 1; a['span_sum'] += r['mean_span'] * r['cites']
        return [{'key': ' | '.join(k) if isinstance(k, tuple) else k, 'works': a['works'], **{x: a[x] for x in raw},
                 'mean_span': a['span_sum'] / (a['cites'] or 1), **rates(a)} for k, a in agg.items()]
    gk = ['key', 'works', 'words', 'cites', 'cites_per_1k', 'scripture_share', 'mean_span', 'B1_share', 'B2_share', 'B3_share',
          'B4_share', 'B0_share', 'C1_per_1k', 'C2_per_1k', 'C3_per_1k']
    gen = sorted(pool(lambda r: r['genre']), key=lambda r: -r['words'])
    write('usus-latin-genre.tsv', gen, gk)
    write('usus-latin-authors.tsv', sorted(pool(lambda r: (r['author'], r['genre'])), key=lambda r: r['key']), gk)
    write('usus-latin-century.tsv', sorted(pool(lambda r: (r['century'], r['genre'])), key=lambda r: r['key']), gk)
    random.seed(20261115)
    with open(os.path.join(OUT, 'usus-latin-sample.tsv'), 'w', encoding='utf-8') as o:
        o.write('author\twork\tgenre\tclass\tlead_in\tmatched\n')
        for s in random.sample(pool_s, min(200, len(pool_s))): o.write('\t'.join(s) + '\n')
    print(f'{len(rows)} works, {sum(r["words"] for r in rows):,} words, {sum(r["cites"] for r in rows):,} citations')
    print(f'{"genre":20}{"works":>6}{"words":>12}{"cit/1k":>7}{"share":>7}{"auth":>6}{"B3":>5}{"B4":>5}{"B0":>5}{"C1/1k":>7}{"C2/1k":>7}')
    for r in gen:
        print(f'{r["key"]:20}{r["works"]:>6}{r["words"]:>12,}{r["cites_per_1k"]:>7.2f}{r["scripture_share"]:>7.1%}'
              f'{r["B1_share"] + r["B2_share"]:>6.0%}{r["B3_share"]:>5.0%}{r["B4_share"]:>5.0%}{r["B0_share"]:>5.0%}'
              f'{r["C1_per_1k"]:>7.2f}{r["C2_per_1k"]:>7.2f}')


if __name__ == '__main__':
    main()
