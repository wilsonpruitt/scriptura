#!/usr/bin/env python3
"""usus + sensus for rabbinic Hebrew/Aramaic: Sefaria open-licence texts against the Hebrew Bible. No tokens.

    python3 -I studies/usus/scripts/usus_rabbinic.py

Corpus: ~/patrologia/raw/rabbinic/sefaria (see README there: open licences only) plus the Hebrew Wikisource
midrashim in ~/patrologia/raw/rabbinic/wikisource (CC BY-SA: Bereshit (full), Vayikra, Eikhah, Ruth, Esther,
Shir HaShirim Rabbah;
Sifra, Malbim edition base text; Mekhilta de-R. Yishmael). One Sefaria text
= one work. Tosefta: each tractate once, Lieberman preferred over Vilna. Bible: Tanakh "Tanach with Text Only"
(Public Domain, unpointed). Lists: lists_rabbinic.py (FROZEN 2026-11-15, PROVISIONAL).
Matching as in Greek/Latin/Syriac: word 5-grams of the work against the Bible, >= 2 non-stop words per gram;
STOP = the 60 commonest Tanakh forms (computed). 12-word lead-in; class priority B1 > B2 > B4 > B3 > B0;
phrases matched first and their tokens consumed.

Writes studies/usus/census/usus-rabbinic-{works,genre,sample}.tsv
       studies/sensus/census/rabbinic-terms.tsv  (sense-term counts per work)
"""
import collections, glob, json, os, random, re, sys
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, 'scripts'))
import lists_rabbinic as L

R = os.path.expanduser('~/patrologia/raw/rabbinic/sefaria')
OUT = os.path.join(HERE, 'census')
SENSUS_OUT = os.path.join(os.path.dirname(HERE), 'sensus', 'census', 'rabbinic-terms.tsv')
N, LEAD = 5, 12


def flat(x):
    if isinstance(x, str):
        yield x
    elif isinstance(x, list):
        for y in x:
            yield from flat(y)


def norm(t):
    t = re.sub(r'<[^>]+>', ' ', t)
    t = re.sub(r'[֑-ׇ]', '', t).replace('״', '"').replace('׳', "'")
    t = re.sub(r'\([^)]{0,40}\)', ' ', t)          # editorial references in parentheses
    return re.findall(r'[א-ת]+(?:["\'][א-ת]+)*\'?', t)


def load(f):
    d = json.load(open(f, encoding='utf-8'))
    return norm(' '.join(flat(d.get('text', d.get('chapter', [])))))


def counter(forms, prefix):
    """regex counting whole-form occurrences (forms may be phrases), with an optional proclitic prefix."""
    alt = '|'.join(re.escape(f) for f in sorted(forms, key=len, reverse=True))
    return re.compile(r'(?<!\S)' + prefix + '(?:' + alt + r')(?!\S)')


TERM_RX = [(name, fam, grade, counter(forms, '[ובכלמהשד]{0,2}')) for name, fam, grade, forms in L.TERMS]
DERASH_RX = counter(L.DERASH, 'ו?')
C2_RX, C3_RX = counter(L.C2, 'ו?'), counter(L.C3, '[ובכלמהשד]{0,2}')
PHRASES = sorted(((tuple(p.split()), c) for c, ps in (('B1', L.B1), ('B2', L.B2), ('B4', L.B4), ('B3', L.B3)) for p in ps),
                 key=lambda x: -len(x[0]))


def classify(lead):
    """longest phrase first, tokens consumed; then the class priority."""
    used, found = [False] * len(lead), set()
    for ph, c in PHRASES:
        k = len(ph)
        for i in range(len(lead) - k + 1):
            if any(used[i:i + k]):
                continue
            first = lead[i][1:] if lead[i].startswith('ו') and lead[i][1:] == ph[0] else lead[i]
            if first == ph[0] and tuple(lead[i + 1:i + k]) == ph[1:]:
                found.add(c)
                for j in range(i, i + k): used[j] = True
    return next((c for c in ('B1', 'B2', 'B4', 'B3') if c in found), 'B0')


def genre(k):
    return next((g for p, g in L.GENRE if k.startswith(p)), 'other')


WS = os.path.expanduser('~/patrologia/raw/rabbinic/wikisource')
CRUMBS = [r'<<[^<>]*>>', r'[^·<>\s]{1,20}(?: [^·<>\s]{1,20}){0,3} רבה(?: · [^·<>]{1,20}){1,3} · >>', r'\[ עריכה \]',
          r'פרשה \S+ [^·]{0,30}?פיסקא:(?: [א-ת"]{1,4})+',
          r'(?<!\S)[^·<>\s]{1,12}(?: [^·<>\s]{1,12}){0,3} · [^·<>\s]{1,6} · >>',                                   # Sifra / Mekhilta crumbs
          r'פסוק \S+ עריכה • לפירוש "[^"]*" על כל הפרק • לכל הפירושים על הפסוק •',
          r'מתוך: [^(]{0,60}\( עריכה \)']


def load_ws(f):
    t = ' '.join(json.load(open(f, encoding='utf-8'))['chapters'].values())
    for c in CRUMBS:
        t = re.sub(c, ' ', t)
    return norm(t)


def works():
    for f in sorted(glob.glob(WS + '/*.json')):          # Hebrew Wikisource midrashim (CC BY-SA); full Bereshit Rabbah
        yield 'Wikisource/' + os.path.basename(f)[:-5], load_ws(f)
    files = sorted(f for f in glob.glob(R + '/**/*.json', recursive=True)
                   if '/Tanakh/' not in f and not f.endswith(('licenses.json', 'licence-audit.json'))
                   and 'Bereshit Rabbah' not in f)        # the partial Sefaria/Wikisource copy is replaced by the full one
    lieb = {os.path.basename(f).replace(' (Lieberman)', '') for f in files if 'Lieberman Edition' in f}
    for f in files:
        if 'Vilna Edition' in f and os.path.basename(f) in lieb:
            continue
        yield os.path.relpath(f, R)[:-5], load(f)


def main():
    bible = []
    for f in sorted(glob.glob(R + '/Tanakh/*.json')):
        if not f.endswith('licenses.json'):
            bible += load(f) + ['|']
    stop = {w for w, _ in collections.Counter(bible).most_common(60)}
    grams = {g for i in range(len(bible) - N + 1) for g in [tuple(bible[i:i + N])]
             if '|' not in g and sum(x not in stop for x in g) >= 2}
    print(f'Bible: {len(bible):,} words, {len(grams):,} 5-grams', flush=True)
    rows, sample, terms = [], [], []
    for k, w in works():
        text = ' '.join(w)
        tc = {name: len(r.findall(text)) for name, _, _, r in TERM_RX}
        terms.append((k, len(w), tc, len(DERASH_RX.findall(text))))
        if len(w) < 1000:
            continue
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
        for x, y in spans:
            lead = w[max(0, x - LEAD):x]
            c = classify(lead)
            cls.append(c); sample.append((k, c, ' '.join(lead), ' '.join(w[x:y])))
        kk, n = len(w) / 1000, len(spans) or 1
        c1 = sum(tc[t[0]] for t in L.TERMS if t[2] == 'core')
        c2, c3 = len(C2_RX.findall(text)), len(C3_RX.findall(text))
        rows.append({'work': k, 'genre': genre(k), 'words': len(w), 'cites': len(spans), 'cites_per_1k': len(spans) / kk,
                     'scripture_share': sum(cov) / len(w),
                     **{f'{b}_share': cls.count(b) / n for b in ('B1', 'B2', 'B3', 'B4', 'B0')},
                     'C1_per_1k': c1 / kk, 'C2_per_1k': c2 / kk, 'C3_per_1k': c3 / kk,
                     'C1': c1, 'C2': c2, **{b: cls.count(b) for b in ('B1', 'B2', 'B3', 'B4', 'B0')}})
    os.makedirs(OUT, exist_ok=True)
    def write(path, rs, keys):
        with open(path, 'w', encoding='utf-8') as o:
            o.write('\t'.join(keys) + '\n')
            for r in rs:
                o.write('\t'.join(f'{r[x]:.3f}' if isinstance(r[x], float) else str(r[x]).replace('\t', ' ') for x in keys) + '\n')
    write(os.path.join(OUT, 'usus-rabbinic-works.tsv'), rows, list(rows[0]))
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
    write(os.path.join(OUT, 'usus-rabbinic-genre.tsv'), gen, list(gen[0]))
    random.seed(20261115)
    with open(os.path.join(OUT, 'usus-rabbinic-sample.tsv'), 'w', encoding='utf-8') as o:
        o.write('work\tclass\tlead_in\tmatched\n')
        for s in random.sample(sample, min(200, len(sample))): o.write('\t'.join(s) + '\n')
    with open(SENSUS_OUT, 'w', encoding='utf-8') as o:
        o.write('work\twords\t' + '\t'.join(f'{t[0]} [{t[1]} {t[2]}]' for t in L.TERMS) + '\tderash [D]\n')
        for k, n, tc, d in terms:
            o.write(f'{k}\t{n}\t' + '\t'.join(str(tc[t[0]]) for t in L.TERMS) + f'\t{d}\n')
    tw = sum(t[1] for t in terms)
    print(f'{len(rows)} works of 1,000+ words; {tw:,} words; {sum(r["cites"] for r in rows):,} citations')
    print('sense terms, whole corpus (count, per 100K words):')
    for name, fam, grade, _ in TERM_RX:
        n = sum(t[2][name] for t in terms)
        print(f'  {fam} {grade:5} {name:36} {n:6} ({n / tw * 1e5:6.1f})')
    d = sum(t[3] for t in terms); print(f'  D       derash family {d:27} ({d / tw * 1e5:6.1f})')
    print('genre:')
    for r in gen:
        print(f'  {r["key"]:22}{r["works"]:>5}{r["words"]:>10,} cit/1k {r["cites_per_1k"]:5.2f} auth {r["authority_share"]:4.0%}'
              f' B4 {r["B4_share"]:4.0%} B0 {r["B0_share"]:4.0%} C1 {r["C1_per_1k"]:.2f} C2 {r["C2_per_1k"]:.2f}')


if __name__ == '__main__':
    main()
