#!/usr/bin/env python3
"""usus + sensus for Syriac: the Digital Syriac Corpus against the Peshitta. No tokens.

    python3 -I studies/usus/scripts/usus_syriac.py

Corpus: ~/patrologia/raw/syriac/syriac-corpus/data/tei (Oxford-BYU Digital Syriac Corpus, CC BY 4.0), minus its 27
NT books, which join the Bible index. Bible: Peshitta OT (ETCBC/peshitta tf 0.2 word.tf, MIT) + that NT.
Normalisation: vowel points, seyame and other marks (U+0730-074A, combining) removed; Syriac letters only.
Syriac writes "and, of, in, to" (w-, d-, b-, l-) as prefixes, so every list item may carry up to two of them.

LISTS FROZEN 2026-11-15, PROVISIONAL (Wilson: to be reviewed by a Syriacist). Fixed after one count of candidate
forms over the corpus (no results read). Absent from the corpus and so not listed: the loans allegoria, anagoge,
tropologia, historia (0 hits each); no native tropology or anagogy family is frozen.
STOP (for the 5-gram filter) = the 60 commonest word forms of the Peshitta, computed, not chosen.

Writes studies/usus/census/usus-syriac-{works,authors,genre,sample}.tsv
       studies/sensus/census/syriac-terms.tsv  (sense-term counts per author)
"""
import collections, glob, os, random, re, sys, unicodedata
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, 'scripts'))
from usus import GENRE

RAW = os.path.expanduser('~/patrologia/raw/syriac')
TEI = os.path.join(RAW, 'syriac-corpus', 'data', 'tei')
OUT = os.path.join(HERE, 'census')
SENSUS_OUT = os.path.join(os.path.dirname(HERE), 'sensus', 'census', 'syriac-terms.tsv')
N, LEAD = 5, 12
P = '[ܘܕܒܠ]{0,2}'                      # proclitics


def norm(t):
    t = ''.join(c for c in unicodedata.normalize('NFD', t) if not ('ܰ' <= c <= '݊' or unicodedata.combining(c)))
    return re.findall(r'[ܐ-ܯݍ-ݏ]+', t)


def rx(stems, exact=()):
    parts = [s + r'\S*' for s in stems] + list(exact)
    return re.compile(r'(?<!\S)' + P + '(?:' + '|'.join(parts) + r')(?!\S)')

# --- B: introduction formulas (12 words before the citation)
B1 = rx([], ['ܟܬܝܒ', 'ܟܬܒܐ'])                                                    # "it is written", "Scripture/the book(s)"
B2 = rx([], ['ܫܠܝܚܐ', 'ܢܒܝܐ', 'ܡܪܢ', 'ܡܪܝܐ', 'ܦܪܘܩܢ', 'ܡܫܝܚܐ', 'ܕܘܝܕ', 'ܡܘܫܐ', 'ܦܘܠܘܣ', 'ܐܫܥܝܐ', 'ܐܪܡܝܐ',
            'ܚܙܩܝܐܝܠ', 'ܕܢܝܐܝܠ', 'ܐܘܢܓܠܝܣܛܐ', 'ܐܘܢܓܠܝܘܢ', 'ܝܘܚܢܢ', 'ܡܬܝ', 'ܠܘܩܐ', 'ܫܠܝܡܘܢ', 'ܫܡܥܘܢ', 'ܟܐܦܐ',
            'ܡܙܡܘܪܐ', 'ܢܡܘܣܐ', 'ܐܘܪܝܬܐ', 'ܪܘܚܐ'])                              # named speaker / book
B4 = rx([], ['ܐܡܝܪ', 'ܡܘܣܦ'])                                                    # "(what) is said", "he adds"
B3 = rx([], ['ܐܡܪ', 'ܩܥܐ', 'ܡܟܪܙ'])                                              # "says", "cries", "proclaims"

# --- sensus families (core / broad), as in census_gr: L letter, A figure, S spirit/contemplation
TERMS = [
    ('ܦܓܪܢܐܝܬ bodily, literally', 'L', 'core', rx(['ܦܓܪܢܐܝܬ'])),
    ('ܦܫܝܛܐܝܬ plainly', 'L', 'core', rx(['ܦܫܝܛܐܝܬ'])),
    ('ܓܘܫܡܢܐܝܬ corporeally', 'L', 'core', rx(['ܓܘܫܡܢܐܝܬ'])),
    ('ܬܫܥܝܬܐ narrative, history', 'L', 'core', rx(['ܬܫܥܝܬ'])),
    ('ܣܘܥܪܢܐ event, deed', 'L', 'broad', rx(['ܣܘܥܪܢ'])),
    ('ܐܪܙܢܐܝܬ mystically', 'A', 'core', rx(['ܐܪܙܢܐܝܬ'])),
    ('ܐܪܙܢܝܐ mystical', 'A', 'core', rx(['ܐܪܙܢܝ'])),
    ('ܛܘܦܣܐ type (loan)', 'A', 'core', rx(['ܛܘܦܣ'])),
    ('ܐܪܙܐ mystery, symbol', 'A', 'broad', rx([], ['ܐܪܙܐ', 'ܐܪܙܗ', 'ܐܪܙܘܗܝ', 'ܐܪܙܝܗ', 'ܐܪܙܝܗܘܢ', 'ܐܪܙܝܢ'])),
    ('ܨܘܪܬܐ image, figure', 'A', 'broad', rx(['ܨܘܪܬ'])),
    ('ܡܬܠܐ parable, likeness', 'A', 'broad', rx(['ܡܬܠ'])),
    ('ܪܘܚܢܐܝܬ spiritually', 'S', 'core', rx(['ܪܘܚܢܐܝܬ'])),
    ('ܬܐܘܪܝܐ theoria (loan)', 'S', 'core', rx(['ܬܐܘܪܝ'])),
    ('ܪܘܚܢܐ spiritual', 'S', 'broad', rx(['ܪܘܚܢ'])),
]
C1 = [t[3] for t in TERMS if t[2] == 'core']
C2 = rx(['ܦܘܫܩ', 'ܡܦܫܩ', 'ܡܬܦܫܩ', 'ܣܘܟܠ', 'ܡܣܬܟܠ', 'ܪܡܙ'], ['ܗܢܘ'])               # interpret, sense, hint, "that is"
C3 = rx([], ['ܟܬܒܐ', 'ܡܠܬܐ', 'ܡܠܐ'])                                             # Scripture / word(s) as text

GENRE_SY = [('hymn-verse', re.compile(r'hymn|madrash|memra|memre|metrical|sogith|song|poem|verse'))] + list(GENRE)


def genre(t):
    t = t.lower()
    return next((g for g, r in GENRE_SY if r.search(t)), 'other')


def peshitta():
    words = []
    for line in open(os.path.join(RAW, 'peshitta-word.tf'), encoding='utf-8'):
        if line.startswith('@') or not line.strip():
            continue
        v = line.rstrip('\n').split('\t')[-1]
        words += norm(v)
    return words


def tei(f):
    s = open(f, encoding='utf-8').read()
    ts = s[s.find('<titleStmt'):s.find('</titleStmt>')]
    def grab(pat):
        m = re.search(pat, ts, re.S)
        return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', m.group(1))).strip() if m else ''
    a = grab(r'<author[^>]*>(.*?)</author>') or 'Anonymous'
    ta = grab(r'<title[^>]*level="a"[^>]*>(.*?)</title>')
    tsr = grab(r'<title[^>]*level="s"[^>]*ref[^>]*>(.*?)</title>') or grab(r'<title[^>]*level="m"[^>]*>(.*?)</title>')
    b = s[s.find('<body'):]
    b = re.sub(r'<note[\s\S]*?</note>', ' ', b)
    return a, ta, tsr, norm(re.sub(r'<[^>]+>', ' ', b)), 'New Testament in Syriac' in s


def main():
    files = sorted(glob.glob(os.path.join(TEI, '*.xml')))
    docs = [(os.path.basename(f)[:-4], *tei(f)) for f in files]
    bible = peshitta()
    nt = [w for d in docs if d[5] for w in d[4]]
    freq = collections.Counter(bible)
    stop = {w for w, _ in freq.most_common(60)}
    grams = set()
    for seq in (bible, nt):
        for i in range(len(seq) - N + 1):
            g = tuple(seq[i:i + N])
            if sum(x not in stop for x in g) >= 2:
                grams.add(g)
    print(f'Bible: Peshitta OT {len(bible):,} + NT {len(nt):,} words, {len(grams):,} 5-grams', flush=True)
    rows, sample, term_auth = [], [], collections.defaultdict(collections.Counter)
    words_auth = collections.Counter()
    for idno, a, ta, tsr, w, is_nt in docs:
        if is_nt:
            continue
        text = ' '.join(w)
        words_auth[a] += len(w)
        for name, fam, grade, r in TERMS:
            term_auth[a][name] += len(r.findall(text))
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
            lead = ' '.join(w[max(0, x - LEAD):x])
            c = 'B1' if B1.search(lead) else 'B2' if B2.search(lead) else 'B4' if B4.search(lead) else 'B3' if B3.search(lead) else 'B0'
            cls.append(c); sample.append((a, ta, tsr, c, lead, ' '.join(w[x:y])))
        k, n = len(w) / 1000, len(spans) or 1
        c1 = sum(len(r.findall(text)) for r in C1)
        rows.append({'idno': idno, 'author': a, 'work': ta, 'series': tsr, 'genre': genre(ta + ' ' + tsr), 'words': len(w),
                     'cites': len(spans), 'cites_per_1k': len(spans) / k, 'scripture_share': sum(cov) / len(w),
                     **{f'{b}_share': cls.count(b) / n for b in ('B1', 'B2', 'B3', 'B4', 'B0')},
                     'C1_per_1k': c1 / k, 'C2_per_1k': len(C2.findall(text)) / k, 'C3_per_1k': len(C3.findall(text)) / k,
                     'C1': c1, 'C2': len(C2.findall(text)), **{b: cls.count(b) for b in ('B1', 'B2', 'B3', 'B4', 'B0')}})
    os.makedirs(OUT, exist_ok=True)
    def write(path, rs, keys):
        with open(path, 'w', encoding='utf-8') as o:
            o.write('\t'.join(keys) + '\n')
            for r in rs:
                o.write('\t'.join(f'{r[k]:.3f}' if isinstance(r[k], float) else str(r[k]).replace('\t', ' ') for k in keys) + '\n')
    write(os.path.join(OUT, 'usus-syriac-works.tsv'), rows, list(rows[0]))
    def pool(keyf):
        agg = collections.OrderedDict()
        for r in rows:
            a_ = agg.setdefault(keyf(r), collections.Counter())
            for x in ('words', 'cites', 'C1', 'C2', 'B1', 'B2', 'B3', 'B4', 'B0'): a_[x] += r[x]
            a_['works'] += 1
        out = []
        for kk, a_ in agg.items():
            k, n = a_['words'] / 1000, a_['cites'] or 1
            out.append({'key': kk, 'works': a_['works'], 'words': a_['words'], 'cites_per_1k': a_['cites'] / k,
                        'authority_share': (a_['B1'] + a_['B2']) / n, 'B3_share': a_['B3'] / n, 'B4_share': a_['B4'] / n,
                        'B0_share': a_['B0'] / n, 'C1_per_1k': a_['C1'] / k, 'C2_per_1k': a_['C2'] / k})
        return sorted(out, key=lambda r: -r['words'])
    keys = ['key', 'works', 'words', 'cites_per_1k', 'authority_share', 'B3_share', 'B4_share', 'B0_share', 'C1_per_1k', 'C2_per_1k']
    gen, auth = pool(lambda r: r['genre']), pool(lambda r: r['author'])
    write(os.path.join(OUT, 'usus-syriac-genre.tsv'), gen, keys)
    write(os.path.join(OUT, 'usus-syriac-authors.tsv'), auth, keys)
    random.seed(20261115)
    with open(os.path.join(OUT, 'usus-syriac-sample.tsv'), 'w', encoding='utf-8') as o:
        o.write('author\twork\tseries\tclass\tlead_in\tmatched\n')
        for s in random.sample(sample, min(200, len(sample))): o.write('\t'.join(s) + '\n')
    with open(SENSUS_OUT, 'w', encoding='utf-8') as o:
        o.write('author\twords\t' + '\t'.join(f'{t[0]} [{t[1]} {t[2]}]' for t in TERMS) + '\n')
        for a, n in words_auth.most_common():
            o.write(f'{a}\t{n}\t' + '\t'.join(str(term_auth[a][t[0]]) for t in TERMS) + '\n')
    tw = sum(words_auth.values())
    print(f'{len(rows)} works of 1,000+ words; {tw:,} words; {sum(r["cites"] for r in rows):,} citations')
    print('sense terms over the whole corpus (per 100K words):')
    for t in TERMS:
        n = sum(term_auth[a][t[0]] for a in term_auth)
        print(f'  {t[1]} {t[2]:5} {t[0]:28} {n:6} ({n / tw * 1e5:6.1f})')
    print(f'{"author":34}{"works":>6}{"words":>9}{"cit/1k":>8}{"auth":>6}{"C1/1k":>7}{"C2/1k":>7}')
    for r in auth[:16]:
        print(f'{r["key"][:33]:34}{r["works"]:>6}{r["words"]:>9,}{r["cites_per_1k"]:>8.2f}{r["authority_share"]:>6.0%}{r["C1_per_1k"]:>7.2f}{r["C2_per_1k"]:>7.2f}')
    print('genre:')
    for r in gen:
        print(f'  {r["key"]:20}{r["works"]:>5}{r["words"]:>9,} cit/1k {r["cites_per_1k"]:5.2f} auth {r["authority_share"]:.0%} C1 {r["C1_per_1k"]:.2f} C2 {r["C2_per_1k"]:.2f}')


if __name__ == '__main__':
    main()
