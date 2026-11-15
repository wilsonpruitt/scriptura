#!/usr/bin/env python3
"""usus + sensus for Coptic: Coptic Scriptorium open-licence documents against the Coptic Bible. No tokens.

    python3 -I studies/usus/scripts/usus_coptic.py

Corpus: ~/patrologia/raw/coptic/corpora (see README there). Documents with an NC, "academic use only" or missing
licence are skipped; Bible folders and treebanks are not corpus. One corpus folder = one work (Coptic Scriptorium
documents are mostly manuscript leaves of one work). Word = bound group (norm_group); each unit carries a lemma.
Bible: Sahidic OT (CC BY-SA) + Sahidic NT + Bohairic NT (CC BY-SA), on LEMMA 5-grams of bound groups, >= 2 non-stop groups;
STOP = the 60 commonest group lemma-keys of that Bible (computed). Lists: lists_coptic.py (FROZEN 2026-11-15,
PROVISIONAL). Sahidic NT = "Sahidica - A New Edition of the New Testament in Sahidic Coptic", Copyright (c)2000-2006
by J Warren Wells (www.sahidica.org), from Coptic Scriptorium's annotated release; used ONLY as a private matching
index (Wilson's ruling 2026-11-15), never redistributed - this repo publishes counts and verse matches from the corpus
texts, not Sahidica's text. 12-group lead-in, priority B1 > B2 > B4 > B3 > B0, phrases first.

Writes studies/usus/census/usus-coptic-{works,genre,sample}.tsv
       studies/sensus/census/coptic-terms.tsv
"""
import collections, glob, html, os, random, re, sys, zipfile
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, 'scripts'))
import lists_coptic as L

R = os.path.expanduser('~/patrologia/raw/coptic/corpora')
OUT = os.path.join(HERE, 'census')
SENSUS_OUT = os.path.join(os.path.dirname(HERE), 'sensus', 'census', 'coptic-terms.tsv')
N, LEAD = 5, 12
NOT_CORPUS = re.compile(r'^(sahidic|sahidica|bohairic)\.|^bible$|treebank')
GROUP = re.compile(r'<norm_group [^>]*>(.*?)</norm_group>', re.S)
UNIT = re.compile(r'<norm ([^>]*)>')
LEM, NOR = re.compile(r'\blemma="([^"]*)"'), re.compile(r'\bnorm="([^"]*)"')


def groups(s):
    """list of bound groups, each a list of (lemma, norm). Attribute order varies between corpora."""
    out = []
    for b in GROUP.findall(s):
        g = []
        for m in UNIT.finditer(b):
            a = m.group(1); l, n = LEM.search(a), NOR.search(a)
            if n: g.append((l.group(1) if l else n.group(1), n.group(1)))
        if g: out.append(g)
    return out


def ok(s):
    l = html.unescape((re.findall(r'license="([^"]*)"', s) or [''])[0]).lower().replace(' ', '-')
    return bool(l) and 'by-nc' not in l and 'academic' not in l


def key(g):
    return '+'.join(u[0] for u in g)


def bible():
    seq = []
    for z in ('sahidic.ot/sahidic.ot_TT.zip', 'sahidica.nt/sahidica.nt_TT.zip', 'bohairic.nt/bohairic.nt_TT.zip'):
        with zipfile.ZipFile(os.path.join(R, z)) as zf:
            for n in sorted(zf.namelist()):
                if n.endswith('.tt'):
                    seq += [key(g) for g in groups(zf.read(n).decode('utf-8'))] + ['|']
    return seq


def genre(folder):
    return next((g for p, g in L.GENRE if re.search(p, folder)), 'other')


def lead_class(gs):
    lem = [u[0] for g in gs for u in g]
    nor = ' '.join(u[1] for g in gs for u in g)
    found = set()
    for p in L.B4['phrase']:
        if re.search(r'(?<!\S)' + re.escape(p) + r'(?!\S)', nor): found.add('B4')
    if any(u[1] in L.B1['norm'] for g in gs for u in g) or any(x in L.B1['lemma'] for x in lem): found.add('B1')
    if any(x in L.B2['lemma'] for x in lem): found.add('B2')
    if any(x in L.B3['lemma'] for x in lem): found.add('B3')
    return next((c for c in ('B1', 'B2', 'B4', 'B3') if c in found), 'B0')


def count(spec, lem, nor):
    n = sum(lem[x] for x in spec.get('lemma', []))
    n += sum(len(re.findall(r'(?<!\S)' + re.escape(p) + r'(?!\S)', nor)) for p in spec.get('phrase', []))
    return n


def main():
    b = bible()
    stop = {w for w, _ in collections.Counter(x for x in b if x != '|').most_common(60)}
    grams = {g for i in range(len(b) - N + 1) for g in [tuple(b[i:i + N])] if '|' not in g and sum(x not in stop for x in g) >= 2}
    print(f'Bible: {len(b):,} groups, {len(grams):,} 5-grams', flush=True)
    rows, sample, terms = [], [], []
    for folder in sorted(os.listdir(R)):
        if NOT_CORPUS.search(folder) or not os.path.isdir(os.path.join(R, folder)):
            continue
        gs, authors, skipped = [], collections.Counter(), 0
        for f in sorted(glob.glob(f'{R}/{folder}/*_TT/*.tt')):
            s = open(f, encoding='utf-8').read()
            if not ok(s):
                skipped += 1; continue
            g = groups(s); gs += g
            authors[(re.findall(r' author="([^"]*)"', s) or ['unknown'])[0]] += len(g)
        if not gs:
            continue
        lem = collections.Counter(u[0] for g in gs for u in g)
        nor = ' '.join(u[1] for g in gs for u in g)
        tc = {t[0]: count(t[3], lem, nor) for t in L.TERMS}
        author = authors.most_common(1)[0][0]
        terms.append((folder, author, len(gs), tc))
        if len(gs) < 1000:
            continue
        w = [key(g) for g in gs]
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
        cls, n = [], len(spans) or 1
        for x, y in spans:
            c = lead_class(gs[max(0, x - LEAD):x]); cls.append(c)
            sample.append((folder, c, ' '.join(''.join(u[1] for u in g) for g in gs[max(0, x - LEAD):x]),
                           ' '.join(''.join(u[1] for u in g) for g in gs[x:y])))
        kk, n = len(w) / 1000, len(spans) or 1
        c1 = sum(tc[t[0]] for t in L.TERMS if t[2] == 'core')
        c2, c3 = count(L.C2, lem, nor), count(L.C3, lem, nor)
        rows.append({'work': folder, 'author': author, 'genre': genre(folder), 'words': len(w), 'skipped_docs': skipped,
                     'cites': len(spans), 'cites_per_1k': len(spans) / kk, 'scripture_share': sum(cov) / len(w), 'authority_share': (cls.count('B1') + cls.count('B2')) / n,
                     **{f'{c}_share': cls.count(c) / n for c in ('B1', 'B2', 'B3', 'B4', 'B0')},
                     'C1_per_1k': c1 / kk, 'C2_per_1k': c2 / kk, 'C3_per_1k': c3 / kk,
                     'C1': c1, 'C2': c2, **{c: cls.count(c) for c in ('B1', 'B2', 'B3', 'B4', 'B0')}})
    os.makedirs(OUT, exist_ok=True)
    def write(path, rs, keys):
        with open(path, 'w', encoding='utf-8') as o:
            o.write('\t'.join(keys) + '\n')
            for r in rs:
                o.write('\t'.join(f'{r[x]:.3f}' if isinstance(r[x], float) else str(r[x]).replace('\t', ' ') for x in keys) + '\n')
    write(os.path.join(OUT, 'usus-coptic-works.tsv'), rows, list(rows[0]))
    agg = collections.OrderedDict()
    for r in rows:
        a = agg.setdefault(r['genre'], collections.Counter())
        for x in ('words', 'cites', 'C1', 'C2', 'B1', 'B2', 'B3', 'B4', 'B0'): a[x] += r[x]
        a['works'] += 1
    gen = []
    for g, a in agg.items():
        kk, n = a['words'] / 1000, a['cites'] or 1
        gen.append({'key': g, 'works': a['works'], 'words': a['words'], 'cites_per_1k': a['cites'] / kk,
                    'authority_share': (a['B1'] + a['B2']) / n, 'B1_share': a['B1'] / n, 'B3_share': a['B3'] / n,
                    'B4_share': a['B4'] / n, 'B0_share': a['B0'] / n, 'C1_per_1k': a['C1'] / kk, 'C2_per_1k': a['C2'] / kk})
    gen.sort(key=lambda r: -r['words'])
    write(os.path.join(OUT, 'usus-coptic-genre.tsv'), gen, list(gen[0]))
    random.seed(20261115)
    with open(os.path.join(OUT, 'usus-coptic-sample.tsv'), 'w', encoding='utf-8') as o:
        o.write('work\tclass\tlead_in\tmatched\n')
        for s in random.sample(sample, min(200, len(sample))): o.write('\t'.join(s) + '\n')
    with open(SENSUS_OUT, 'w', encoding='utf-8') as o:
        o.write('work\tauthor\twords\t' + '\t'.join(f'{t[0]} [{t[1]} {t[2]}]' for t in L.TERMS) + '\n')
        for folder, a, n, tc in terms:
            o.write(f'{folder}\t{a}\t{n}\t' + '\t'.join(str(tc[t[0]]) for t in L.TERMS) + '\n')
    tw = sum(t[2] for t in terms)
    print(f'{len(rows)} works of 1,000+ words; {tw:,} words; {sum(r["cites"] for r in rows):,} citations')
    print('sense terms, whole corpus (count, per 100K words):')
    for t in L.TERMS:
        n = sum(x[3][t[0]] for x in terms)
        print(f'  {t[1]} {t[2]:5} {t[0]:34} {n:6} ({n / tw * 1e5:7.1f})')
    print('genre:')
    for r in gen:
        print(f'  {r["key"]:22}{r["works"]:>5}{r["words"]:>9,} cit/1k {r["cites_per_1k"]:5.2f} auth {r["authority_share"]:4.0%}'
              f' B0 {r["B0_share"]:4.0%} C1 {r["C1_per_1k"]:.2f} C2 {r["C2_per_1k"]:.2f}')
    print('works:')
    for r in sorted(rows, key=lambda r: -r['words']):
        print(f'  {r["work"][:28]:29}{r["genre"][:14]:15}{r["words"]:>7,} cit/1k {r["cites_per_1k"]:5.2f} auth {r["authority_share"]:4.0%} C1 {r["C1_per_1k"]:.2f}')


if __name__ == '__main__':
    main()
