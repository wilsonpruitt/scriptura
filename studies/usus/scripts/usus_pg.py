#!/usr/bin/env python3
"""usus over the PG volumes Kraken has read: works found from the running heads. No tokens.

    python3 -I studies/usus/scripts/usus_pg.py

Work segmentation (mechanical): each page has two facing heads (~/patrologia/data/pg-heads). The author's
name repeats across a whole volume, the work title less; so per page the LESS frequent of the two heads (after
OCR variants are merged at difflib ratio >= 0.8) names the work. Runs shorter than 3 pages are absorbed by the
preceding run. Greek text: Kraken, through census_gr.norm (lexicon line filter, accents off). Measures and frozen
lists: usus.py. Genre: pg_genre() on the work head.

Writes studies/usus/census/usus-pg-{works,genre}.tsv
"""
import collections, difflib, glob, os, re, sys
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, 'scripts'))
import usus as U
C = U.C

K = os.path.expanduser('~/patrologia/raw/kraken')
HEADS = os.path.expanduser('~/patrologia/data/pg-heads')
OUT = os.path.join(HERE, 'census')
ROMAN = re.compile(r'^[ivxlcdm]+$')


def key(h):
    t = re.sub(r'[^a-z ]', ' ', h.lower())
    ws = [w for w in t.split() if len(w) >= 3 and not ROMAN.match(w) and w not in ('lib', 'lid', 'cap', 'tom', 'opp', 'pars')]
    return ' '.join(ws[:6])


# PG running heads are Latin, often OCR-garbled, and the shared title rule (usus.GENRE) misses many. These
# patterns apply only to PG segments the shared rule leaves "other" (added 2026-12-13, chosen from the headings
# alone). An author's name by itself stays "other".
PG_GENRE = [(g, re.compile(rx)) for g, rx in (
    ('commentary', r'enarratio|[ek]vangeli|\bpsal|psalm|\bisa(i|l)|isaia|ezechiel|daniel|ecclesiasten|beatum job|glaphyr|jeremia'),
    ('polemic-dogmatic', r'antirrhetic|processione|trinitate liber|fide orthodoxa|principiis fidei'),
    ('history-hagiography', r'annal|chronograph|alexiad|sozomen|\bsocratis|apophthegmata|miracula|callisti|rebus turcicis'),
)]


def pg_genre(title):
    g = U.genre(title)
    if g != 'other':
        return g
    return next((g for g, rx in PG_GENRE if rx.search(title.lower())), 'other')


def segments(vol, work):
    rows = {}
    for l in open(os.path.join(HEADS, vol + '.tsv'), encoding='utf-8').read().splitlines()[1:]:
        c = l.split('\t'); rows[int(c[0])] = key(c[4])
    freq = collections.Counter(k for k in rows.values() if k)
    canon = []
    for k, _ in freq.most_common():
        if not any(difflib.SequenceMatcher(None, k, c).ratio() >= .8 for c in canon):
            canon.append(k)
    def norm(k):
        if not k: return ''
        return max(canon, key=lambda c: difflib.SequenceMatcher(None, k, c).ratio())
    cache = {k: norm(k) for k in set(rows.values())}
    cfreq = collections.Counter(cache[k] for k in rows.values() if k)
    rep = C.repeats(work)                       # re-shot scan pages are dropped before segmentation
    pages = sorted(int(os.path.basename(p)[2:6]) for p in glob.glob(os.path.join(K, work, 'text', 'p-*.txt'))
                   if os.path.basename(p)[:-4] not in rep)
    label = {}
    for p in pages:
        a, b = cache.get(rows.get(p, ''), ''), cache.get(rows.get(p + 1 if p % 2 == 0 else p - 1, ''), '')
        cands = [x for x in (a, b) if x]
        label[p] = min(cands, key=lambda x: cfreq[x]) if cands else ''
    runs = []
    for p in pages:
        if runs and (label[p] == runs[-1][0] or not label[p]):
            runs[-1][1].append(p)
        else:
            runs.append([label[p], [p]])
    merged = []
    for lab, ps in runs:
        if merged and len(ps) < 3:
            merged[-1][1] += ps
        else:
            merged.append([lab, ps])
    out = collections.OrderedDict()             # the same work may recur after an interruption: pool it
    for lab, ps in merged:
        out.setdefault(lab, []).extend(ps)
    return out


def main():
    grams, nw, nf = U.bible_index()
    works = sorted(d for d in os.listdir(K) if re.search(r'pg-?\d{3}', d) and os.path.isdir(os.path.join(K, d, 'text')))
    rows = []
    for work in works:
        vol = re.search(r'pg-?(\d{3}(?:-\d)?)$', work).group(1)
        if not os.path.exists(os.path.join(HEADS, vol + '.tsv')):
            continue
        for lab, ps in segments(vol, work).items():
            text = ' '.join(C.norm(open(os.path.join(K, work, 'text', f'p-{p:04d}.txt'), encoding='utf-8', errors='replace').read())
                            for p in ps)
            w = text.split()
            if len(w) < 1000:
                continue
            m, cls = U.measure(w, grams)
            g = pg_genre(lab)
            rows.append({'vol': vol, 'work': lab, 'pages': f'{ps[0]}-{ps[-1]}', 'n_pages': len(ps), 'genre': g, **m, **U.rates(m)})
        print(f'{work}: done', flush=True)
    os.makedirs(OUT, exist_ok=True)
    def write(name, rs, keys):
        with open(os.path.join(OUT, name), 'w', encoding='utf-8') as o:
            o.write('\t'.join(keys) + '\n')
            for r in rs:
                o.write('\t'.join(f'{r[k]:.3f}' if isinstance(r[k], float) else str(r[k]) for k in keys) + '\n')
    write('usus-pg-works.tsv', rows, list(rows[0]))
    raw = ['words', 'cites', 'cited_words', 'B1', 'B2', 'B3', 'B4', 'B0', 'C1', 'C2', 'C3']
    agg = collections.OrderedDict()
    for r in rows:
        a = agg.setdefault(r['genre'], {**{x: 0 for x in raw}, 'works': 0})
        for x in raw: a[x] += r[x]
        a['works'] += 1
    gen = sorted(({'key': g, 'works': a['works'], **{x: a[x] for x in raw}, **U.rates(a)} for g, a in agg.items()), key=lambda r: -r['words'])
    write('usus-pg-genre.tsv', gen, ['key', 'works', 'words', 'cites', 'cites_per_1k', 'scripture_share', 'B1_share', 'B2_share',
                                     'B3_share', 'B4_share', 'B0_share', 'C1_per_1k', 'C2_per_1k', 'C3_per_1k'])
    print(f'{len(rows)} works, {sum(r["words"] for r in rows):,} Greek words, {sum(r["cites"] for r in rows):,} citations')
    for r in gen:
        print(f'  {r["key"]:20}{r["works"]:>5}{r["words"]:>10,}  cit/1k {r["cites_per_1k"]:5.2f}  auth {r["B1_share"] + r["B2_share"]:.0%}'
              f'  C1/1k {r["C1_per_1k"]:.2f}  C2/1k {r["C2_per_1k"]:.2f}')


if __name__ == '__main__':
    main()
