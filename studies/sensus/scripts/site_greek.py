#!/usr/bin/env python3
"""The Greek counterparts of the site's Latin findings, over the whole Patrologia Graeca. No tokens.

    python3 -I studies/sensus/scripts/site_greek.py

PG authors carry no dates on disk, so an "age" is a span of Migne's volumes: he printed the Fathers in
roughly the order they wrote. 1-86 (to about 600), 87-117 (about 600-1000), 118-161 (about 1000-1450).
1. Working canon: distinct works quoting each verse (textus cache/canon/grc-runs-clean.tsv).
2. The senses: census_gr.py's frozen term list and formula rule, every Kraken PG volume but the Hexapla.
Writes census/pg-ages.json and census/pg-formulas-all.tsv; numbers and references, no running text in the JSON
beyond the verse openings shown on the page.
"""
import collections, csv, glob, json, os, re, sys
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import census_gr as C  # noqa: E402

TEXTUS = os.path.expanduser('~/textus')
AGES = (('to600', 'To about 600', 1, 86), ('600', 'About 600–1000', 87, 117), ('1000', 'About 1000–1450', 118, 161))
age_of = lambda vol: next((a[0] for a in AGES if a[2] <= vol <= a[3]), None)


def canon():
    works = {r['version']: r['work'] for r in csv.DictReader(open(f'{TEXTUS}/cache/canon/grc-versions.tsv'), delimiter='\t')}
    import pickle
    sys.path.insert(0, f'{TEXTUS}/studies/canon/scripts'); sys.path.insert(0, f'{TEXTUS}/loaders'); sys.path.insert(0, f'{TEXTUS}/tools')
    R = pickle.load(open(f'{TEXTUS}/cache/canon/grc-root.pkl', 'rb'))        # written by our own run.py
    widx = {R.works[w][0]: w for w in range(len(R.works))}
    cites = collections.defaultdict(lambda: collections.defaultdict(set))    # age -> verse -> works
    quoting = collections.defaultdict(set)
    for r in csv.DictReader(open(f'{TEXTUS}/cache/canon/grc-runs-clean.tsv'), delimiter='\t'):
        m = re.match(r'pg[tp]?:(?:origen-pg)?(\d+)', r['passage'])
        a = m and age_of(int(m.group(1)))
        if not a:
            continue
        w = widx[r['root_work']]
        wk = works[r['version']]
        quoting[a].add(wk)
        for u, c in collections.Counter(R.unit_of[w][int(r['r_start']):int(r['r_end'])]).items():
            label, _, s, e = R.units[u]
            if c >= min(5, e - s):
                cites[a][label].add(wk)
    text = {}
    for line in open(f'{TEXTUS}/exports/testimonia-greek-ot/swete-lxx.jsonl', encoding='utf-8'):
        r = json.loads(line); text[r['id']] = r['text']
    d = os.path.expanduser('~/wpb/raw/SBLGNT/data/sblgnt/text')
    for fn in os.listdir(d):
        for line in open(os.path.join(d, fn), encoding='utf-8'):
            if '\t' in line:
                ref, t = line.rstrip('\n').split('\t', 1)
                text[f"gnt:{fn[:-4]}.{ref.split()[-1].replace(':', '.')}"] = ' '.join(re.sub('[⸀-⹿]', '', t).split())
    out = []
    for key, label, lo, hi in AGES:
        top = sorted(cites[key].items(), key=lambda kv: (-len(kv[1]), kv[0]))[:10]
        out.append({'age': key, 'label': label, 'volumes': [lo, hi], 'works': len(quoting[key]),
                    'top': [[v, len(ws), ' '.join(text[v].split()[:6])] for v, ws in top]})
    return out


def one(work):
    return (work, *C.scan(work))


def senses():
    works = sorted(os.path.basename(os.path.dirname(p)) for p in glob.glob(os.path.join(C.K, '*', 'text')))
    works = [w for w in works if re.fullmatch(r'(origen-)?pg-?\d{3}(-\d)?', w) and not re.search(r'(015|016)', w)]
    assert works, 'no PG volumes found'
    with Pool(8) as pool:
        res = pool.map(one, works, chunksize=1)
    ages = {a[0]: {'words': 0, 'terms': collections.Counter(), 'formulas': 0} for a in AGES}
    forms = []
    for work, n, terms, fs in res:
        a = age_of(int(re.search(r'(\d{3})', work).group(1)))
        ages[a]['words'] += n
        ages[a]['terms'].update(terms)
        ages[a]['formulas'] += len(fs)
        forms += fs
    core = {f: [t for t, fam, grade, _ in C.TERMS if grade == 'core' and fam == f] for f in 'LATNS'}
    for a in ages.values():
        a['per_million'] = {f: round(1e6 * sum(a['terms'][t] for t in core[f]) / a['words'], 1) for f in 'LATNS'}
        a['terms'] = dict(a['terms'])
    with open(os.path.join(C.OUT, 'pg-formulas-all.tsv'), 'w', encoding='utf-8') as f:
        f.write('work\tpage\tcol\thead\tfamilies\tterms\tsnippet\n')
        for x in forms:
            f.write('\t'.join(str(v).replace('\t', ' ') for v in x) + '\n')
    return ages, len(works), len(forms)


if __name__ == '__main__':
    ages, nvol, nforms = senses()
    out = {'canon': canon(), 'senses': ages, 'volumes_read': nvol, 'formulas': nforms,
           'words': sum(a['words'] for a in ages.values())}
    json.dump(out, open(os.path.join(C.OUT, 'pg-ages.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(f"{nvol} volumes, {out['words']:,} words, {nforms} places naming three or more senses")
    for c in out['canon']:
        a = ages[c['age']]
        print(c['label'], c['works'], 'works;', 'words', f"{a['words']:,}", 'per million', a['per_million'], 'formulas', a['formulas'])
        print('   ', [(v.split(':')[1], n) for v, n, _ in c['top']])
