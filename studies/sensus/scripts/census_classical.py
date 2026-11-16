#!/usr/bin/env python3
"""The Greek sense-term census over classical and early Greek outside Migne. No tokens.

    python3 -I studies/sensus/scripts/census_classical.py

Corpora (git clones, CC BY-SA 4.0, under ~/patrologia/raw/greek-classical/):
  canonical-greekLit  (Perseus)          Homer to late antiquity, the canon
  First1KGreek        (OGL / Leipzig)    Greek to c. 250 CE that Perseus lacks
Texts are clean TEI, so the OCR line filter of census_gr.py is not applied; the frozen lexicon (TERMS),
the formula rule (core terms of 3+ of L/A/T/N within 60 words) and the normalisation are census_gr's.
One edition per work (the largest Greek file), Perseus preferred where both corpora have it.

Writes census/classical-authors.tsv  author, tlg id, Greek words, core-term counts
       census/classical-formulas.tsv author, work, passage, families, terms, snippet
       census/classical-kwic.tsv     every αλληγορ- / τροπολογ- / αναγωγ- / υπονοι- hit with context
Christian authors in First1KGreek are kept and flagged (`christian` column) rather than dropped, so the
pagan / Jewish / Christian split can be read off the table.
"""
import collections, glob, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import census_gr as C

ROOT = os.path.expanduser('~/patrologia/raw/greek-classical')
OUT = C.OUT
# First1KGreek and Perseus carry some Christian and Jewish authors; flag them (tlg author numbers)
CHRISTIAN = {'tlg0555': 'Clement of Alexandria', 'tlg2042': 'Origen', 'tlg0645': 'Justin', 'tlg1447': 'Irenaeus',
             'tlg2018': 'Eusebius', 'tlg1622': 'Tatian', 'tlg1205': 'Athenagoras', 'tlg1725': 'Theophilus',
             'tlg2115': 'Hippolytus', 'tlg1766': 'Ps.-Clementines', 'tlg2035': 'Athanasius', 'tlg1443': 'Ignatius',
             'tlg1271': 'Clement of Rome', 'tlg1216': 'Barnabas', 'tlg1419': 'Hermas', 'tlg0031': 'New Testament',
             'tlg0527': 'Septuagint', 'tlg2074': 'Apollinaris', 'tlg2102': 'Didymus', 'tlg2062': 'John Chrysostom',
             'tlg2040': 'Basil', 'tlg4102': 'Catenae (NT)', 'tlg2021': 'Epiphanius', 'tlg4089': 'Theodoret?', 'tlg2017': 'Gregory of Nyssa', 'tlg2022': 'Gregory of Nazianzus'}
# Byzantine-era compilations of older (pagan) learning: scholia, lexica; kept apart from dated pagan authors
LATE = ('Scholia', 'Suda', 'Catenae', 'Etymologicum', 'Lexicon', 'Hesychius')
JEWISH = {'tlg0018': 'Philo', 'tlg0526': 'Josephus', 'tlg1157': 'Aristobulus'}

CHRISTIAN_RX = re.compile(r'Saint|Acta |Martyr|Catenae|Epiphanius|Socrates Scholasticus|Sozomen|Philostorgius|Evagrius|'
    r'Gelasius|Marcus Diaconus|Methodius|Marcellus of Ankara|Theodoret|Cyril of|John of Damascus|Philoponus|David the Invincible|'
    r'Elias Neoplatonicus|Stephanus of Alexandria|Agathias|^Procopius|Hegemonius|Pinytus|Pseudo-Justin|Cataphrygas|Seniores|'
    r'Polycrates|Chronicon Paschale|Hippolytus|Clement|Clemens|Origen|Eusebius of Caesarea|Justin|Irenaeus|Tatian|Athenagoras|'
    r'Theophilus|Ignatius|Barnabas|Hermas|Athanasius|Basil|Gregory of|Didymus Caecus|Apollinaris|John Chrysostom|Joannes Chrysostomus|Martyrium|'
    r'Hermias|Diognetum|Papias|Aristides of Athens|Aristides Apologeta|Quadratus|Melito|Dionysius Alexandrinus|Gregorius Thaumaturgus|Peter of Alexandria|'
    r'Alexander of Alexandria|Arius(?! Didymus)|Novum Testamentum|New Testament|Septuaginta|Septuagint')
JEWISH_RX = re.compile(r'Philo Judaeus|Josephus|Testamentum Abrahae|Liber Enoch|Aristobulus|Oracula Sibyllina|Vitae Prophetarum|'
    r'Ezechiel|Demetrius Chronographus|Artapanus|Eupolemus|Joseph and Aseneth|Testamenta XII')
BYZ_RX = re.compile(r'^Scholia|Suda|Etymologicum|Anna Comnena|Zonaras|Syntipas|Theophylactus|Sophonias|Eustratius|'
    r'Michael of Ephesus|Gregory II|Appendix Proverbiorum|Lexicon|Hesychius')


def kind_of(a, group):
    if a in CHRISTIAN or CHRISTIAN_RX.search(group or ''): return 'christian'
    if a in JEWISH or JEWISH_RX.search(group or ''): return 'jewish'
    if BYZ_RX.search(group or ''): return 'byzantine'
    return 'pagan'

KWIC = re.compile(r'\b(αλληγορ\w*|τροπολογ\w*|αναγωγ\w*|υπονοι\w*)\b')


def meta(path):
    """(groupname, title) from the CTS metadata beside a text."""
    d = os.path.dirname(path)
    def grab(f, tag):
        try:
            s = open(f, encoding='utf-8').read()
        except OSError:
            return ''
        m = re.search(rf'<ti:{tag}[^>]*xml:lang="(?:eng|lat)"[^>]*>(.*?)</ti:{tag}>', s, re.S) or \
            re.search(rf'<ti:{tag}[^>]*>(.*?)</ti:{tag}>', s, re.S)
        return re.sub(r'\s+', ' ', m.group(1)).strip() if m else ''
    return grab(os.path.join(os.path.dirname(d), '__cts__.xml'), 'groupname'), grab(os.path.join(d, '__cts__.xml'), 'title')


def editions():
    """One Greek file per (author, work): the largest; Perseus first."""
    best = {}
    for corpus in ('canonical-greekLit', 'First1KGreek'):
        for f in glob.glob(os.path.join(ROOT, corpus, 'data', '*', '*', '*grc*.xml')):
            a, w = f.split(os.sep)[-3:-1]
            key = (a, w)
            if key in best and best[key][0] == 'canonical-greekLit' and corpus != 'canonical-greekLit':
                continue
            if key not in best or best[key][0] == corpus and os.path.getsize(f) > os.path.getsize(best[key][1]):
                best[key] = (corpus, f)
    return best


TAG = re.compile(r'<(/?)([a-zA-Z:]+)([^>]*)>|([^<]+)')
NATTR = re.compile(r'\bn="([^"]*)"')


def segments(xml):
    """[(passage, text)] from the TEI body; notes, apparatus and bibliography dropped. passage = the
    current div n's joined with the last milestone/line/section n."""
    b = xml.find('<body')
    xml = xml[b:] if b >= 0 else xml
    divs, sub, skip, out = [], '', 0, []
    for m in TAG.finditer(xml):
        close, tag, attrs, text = m.groups()
        if text is not None:
            if not skip and text.strip():
                out.append(('.'.join(x for x in divs if x) + ('.' + sub if sub else ''), text))
            continue
        t = tag.split(':')[-1]
        if t in ('note', 'bibl', 'app', 'rdg', 'head', 'ref') :
            if attrs.endswith('/'):
                continue
            skip += -1 if close else 1
            skip = max(skip, 0)
            continue
        n = NATTR.search(attrs or '')
        if t == 'div' or re.match(r'div\d', t):
            if close:
                if divs: divs.pop()
            elif not (attrs or '').endswith('/'):
                divs.append(n.group(1) if n else ''); sub = ''
        elif t in ('milestone', 'l', 'lb', 'pb', 'cb', 'seg') and n and not close:
            sub = n.group(1)
    return out


def scan(path):
    segs = segments(open(path, encoding='utf-8', errors='replace').read())
    text, starts, off = [], [], 0
    for loc, t in segs:
        t = ' '.join(re.findall(r'[α-ω]+', C._n(t))) + ' '
        starts.append((off, loc)); text.append(t); off += len(t)
    text = ''.join(text)
    import bisect
    keys = [s for s, _ in starts]
    loc = lambda o: starts[bisect.bisect_right(keys, o) - 1][1] if starts else ''
    hits = [(m.start(), int(next(g for g, v in m.groupdict().items() if v)[1:])) for m in C.RX.finditer(text)]
    wpos = [m.start() for m in re.finditer(r'\S+', text)]
    widx = lambda o: bisect.bisect_right(wpos, o) - 1
    fh = [(widx(o), o, k) for o, k in hits if C.TERMS[k][0] in C.FORMULA]
    forms, i = [], 0
    while i < len(fh):
        j, fams = i, set()
        while j < len(fh) and fh[j][0] - fh[i][0] <= C.WIN:
            fams.add(C.TERMS[fh[j][2]][1]); j += 1
        if len(fams) >= 3:
            while j < len(fh) and fh[j][0] - fh[j - 1][0] <= C.WIN:
                fams.add(C.TERMS[fh[j][2]][1]); j += 1
            a, b = fh[i][1], fh[j - 1][1]
            forms.append((loc(a), ''.join(x for x in 'LATN' if x in fams),
                          ' '.join(C.TERMS[h[2]][0].replace(' ', '_') for h in fh[i:j]), text[max(0, a - 160):b + 200]))
            i = j
        else:
            i += 1
    kwic = [(loc(m.start()), m.group(1), text[max(0, m.start() - 160):m.end() + 160]) for m in KWIC.finditer(text)]
    return len(wpos), collections.Counter(C.TERMS[k][0] for _, k in hits), forms, kwic


def main():
    eds = editions()
    authors = collections.defaultdict(lambda: [None, '', 0, collections.Counter()])
    allforms, allkwic = [], []
    for (a, w), (corpus, f) in sorted(eds.items()):
        group, title = meta(f)
        n, cnt, forms, kwic = scan(f)
        rec = authors[a]; rec[0] = group or a; rec[1] = corpus; rec[2] += n; rec[3].update(cnt)
        kind = kind_of(a, group)
        allforms += [(group, a, title, kind, *x) for x in forms]
        allkwic += [(group, a, title, kind, *x) for x in kwic]
    core = [t for t, f, g, _ in C.TERMS if g == 'core']
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, 'classical-authors.tsv'), 'w', encoding='utf-8') as o:
        o.write('author\ttlg\tkind\tcorpus\twords\t' + '\t'.join(core) + '\n')
        for a, (g, corpus, n, cnt) in sorted(authors.items(), key=lambda x: -x[1][2]):
            kind = kind_of(a, g)
            o.write(f'{g}\t{a}\t{kind}\t{corpus}\t{n}\t' + '\t'.join(str(cnt[t]) for t in core) + '\n')
    with open(os.path.join(OUT, 'classical-formulas.tsv'), 'w', encoding='utf-8') as o:
        o.write('author\ttlg\twork\tkind\tpassage\tfamilies\tterms\tsnippet\n')
        for r in allforms: o.write('\t'.join(str(x).replace('\t', ' ') for x in r) + '\n')
    with open(os.path.join(OUT, 'classical-kwic.tsv'), 'w', encoding='utf-8') as o:
        o.write('author\ttlg\twork\tkind\tpassage\tform\tcontext\n')
        for r in allkwic: o.write('\t'.join(str(x).replace('\t', ' ') for x in r) + '\n')
    tot = collections.Counter(); words = collections.Counter()
    for a, (g, corpus, n, cnt) in authors.items():
        kind = kind_of(a, g)
        words[kind] += n
        for t in core: tot[(kind, t)] += cnt[t]
    print(f'{len(eds)} works, {len(authors)} authors; Greek words: ' + ', '.join(f'{k} {v:,}' for k, v in words.items()))
    for t in ('αλληγορ-', 'τροπολογ-', 'αναγωγ-', 'συμβολικωσ', 'τροπικωσ/τροπικωτερον', 'κατα/προσ την λεξιν', 'θεωρια'):
        print(f'  {t:24}' + '  '.join(f'{k} {tot[(k, t)]:5} ({tot[(k, t)] / max(words[k], 1) * 1e5:5.1f})' for k in ('pagan', 'jewish', 'christian', 'byzantine')))
    print(f'formula windows: {len(allforms)} ({collections.Counter(r[3] for r in allforms)})')


if __name__ == '__main__':
    main()
