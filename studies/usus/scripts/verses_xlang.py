#!/usr/bin/env python3
"""Which verses each tradition quotes most: Greek, Latin, Syriac, rabbinic Hebrew/Aramaic, Coptic. No tokens.

    python3 -I studies/usus/scripts/verses_xlang.py

Same matching as the usus scripts (word 5-grams against each Bible, >= 2 non-stop words per gram, each
language's own tokenizer and stop rule, imported from those scripts), with one addition: every Bible gram
carries the verse it starts in, read from the Bible's own markup (CTS passage for the Greek, Text-Fabric verse
nodes for the Peshitta OT, <ab type="verse"> for the Syriac NT, Sefaria's chapter/verse arrays, Coptic
Scriptorium's <verse_n> units). Latin uses the canon spine (n-gram stream, authors to 600), in its Vulgate
numbering.

A matched span is credited to the verses of its grams that point to ONE verse only; if every gram in the span is
ambiguous (a phrase found in several verses, e.g. synoptic parallels), the span is credited to the verse most of
its grams share, ties broken by canonical order; a span whose grams together point to more than three verses is a
phrase whose verse cannot be told and is not credited. Formulas found in ONE verse are credited and kept (the
standing rule: liturgical and formulaic uses are counted and tagged, never excluded). In Greek the leaders include
"our Lord Jesus Christ" in the accusative and nominative, unique to Eph 6:24 and 2 Thess 2:16 as 5-grams; the site
tags them. Latin comes from the spine and has its own rules. The measure is the number of distinct works citing a verse,
as on the site's Latin lists, so one long commentary cannot swamp the count.

Psalms: Greek (LXX) and Coptic (Sahidic, LXX order) chapter numbers are converted to Hebrew numbering; verse
numbers inside a psalm are left as each Bible prints them (superscriptions shift them by one or two in the
Hebrew and Syriac). Books are keyed to OSIS-style codes.

Writes studies/usus/census/verses-xlang.tsv  (language, verse, works, rank) and verses-xlang-top.tsv.
"""
import collections, csv, glob, json, os, re, sys, zipfile
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STUDIES = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(HERE, 'scripts'))
sys.path.insert(0, os.path.join(STUDIES, 'sensus', 'scripts'))
OUT = os.path.join(HERE, 'census')
N = 5

BOOKS = {  # normalised name -> code
    'genesis': 'Gen', 'gn': 'Gen', 'exodus': 'Exod', 'ex': 'Exod', 'leviticus': 'Lev', 'lv': 'Lev', 'numbers': 'Num', 'nm': 'Num',
    'deuteronomy': 'Deut', 'dt': 'Deut', 'josue': 'Josh', 'joshua': 'Josh', 'jos': 'Josh', 'judices': 'Judg', 'judges': 'Judg', 'jd': 'Judg',
    'ruth': 'Ruth', 'ru': 'Ruth', 'regnorum1': '1Sam', '1samuel': '1Sam', 'sm1': '1Sam', 'regnorum2': '2Sam', '2samuel': '2Sam', 'sm2': '2Sam',
    'regnorum3': '1Kgs', '1kings': '1Kgs', 'rg1': '1Kgs', 'regnorum4': '2Kgs', '2kings': '2Kgs', 'rg2': '2Kgs',
    'paralipomenon1': '1Chr', '1chronicles': '1Chr', 'chr1': '1Chr', 'paralipomenon2': '2Chr', '2chronicles': '2Chr', 'chr2': '2Chr',
    'esdrasii': 'Ezra', 'ezra': 'Ezra', 'ezr': 'Ezra', 'nehemiah': 'Neh', 'neh': 'Neh', 'esther': 'Esth', 'est': 'Esth',
    'judith': 'Jdt', 'jdt': 'Jdt', 'tobias': 'Tob', 'tobit': 'Tob', 'tb': 'Tob', 'machabaeorumi': '1Macc', 'mc1': '1Macc',
    'machabaeorumii': '2Macc', '2maccabees': '2Macc', 'mc2': '2Macc', 'psalmi': 'Ps', 'psalms': 'Ps', 'ps': 'Ps',
    'proverbia': 'Prov', 'proverbs': 'Prov', 'pr': 'Prov', 'ecclesiastes': 'Eccl', 'ec': 'Eccl', 'canticum': 'Song',
    'songofsongs': 'Song', 'songofsolomon': 'Song', 'ct': 'Song', 'job': 'Job', 'jb': 'Job', 'sapientiasalomonis': 'Wis', 'wisdom': 'Wis',
    'sap': 'Wis', 'ecclesiasticus': 'Sir', 'sirach': 'Sir', 'sir': 'Sir', 'osee': 'Hos', 'hosea': 'Hos', 'hs': 'Hos', 'amos': 'Amos', 'am': 'Amos',
    'michaeas': 'Mic', 'micah': 'Mic', 'mi': 'Mic', 'joel': 'Joel', 'jl': 'Joel', 'abdias': 'Obad', 'obadiah': 'Obad', 'ob': 'Obad',
    'jonas': 'Jonah', 'jonah': 'Jonah', 'jon': 'Jonah', 'nahum': 'Nah', 'na': 'Nah', 'habacuc': 'Hab', 'habakkuk': 'Hab', 'hb': 'Hab',
    'sophonias': 'Zeph', 'zephaniah': 'Zeph', 'zf': 'Zeph', 'aggaeus': 'Hag', 'haggai': 'Hag', 'hg': 'Hag', 'zacharias': 'Zech',
    'zechariah': 'Zech', 'sa': 'Zech', 'malachias': 'Mal', 'malachi': 'Mal', 'ml': 'Mal', 'isaias': 'Isa', 'isaiah': 'Isa', 'is': 'Isa',
    'jeremias': 'Jer', 'jeremiah': 'Jer', 'jr': 'Jer', 'baruch': 'Bar', 'bar': 'Bar', 'threni': 'Lam', 'lamentations': 'Lam', 'thr': 'Lam',
    'ezechiel': 'Ezek', 'ezekiel': 'Ezek', 'ez': 'Ezek', 'daniel': 'Dan', 'dn': 'Dan',
    'matthew': 'Matt', 'mark': 'Mark', 'luke': 'Luke', 'john': 'John', 'acts': 'Acts', 'actsoftheapostles': 'Acts', 'romans': 'Rom',
    '1corinthians': '1Cor', '2corinthians': '2Cor', 'galatians': 'Gal', 'galathians': 'Gal', 'ephesians': 'Eph', 'philippians': 'Phil',
    'colossians': 'Col', '1thessalonians': '1Thess', '2thessalonians': '2Thess', '1timothy': '1Tim', '2timothy': '2Tim', 'titus': 'Titus',
    'philemon': 'Phlm', 'hebrews': 'Heb', 'james': 'Jas', '1peter': '1Pet', '2peter': '2Pet', '1john': '1John', '2john': '2John',
    '3john': '3John', 'jude': 'Jude', 'revelation': 'Rev',
}
ORDER = ['Gen', 'Exod', 'Lev', 'Num', 'Deut', 'Josh', 'Judg', 'Ruth', '1Sam', '2Sam', '1Kgs', '2Kgs', '1Chr', '2Chr', 'Ezra', 'Neh',
         'Tob', 'Jdt', 'Esth', '1Macc', '2Macc', 'Job', 'Ps', 'Prov', 'Eccl', 'Song', 'Wis', 'Sir', 'Isa', 'Jer', 'Lam', 'Bar', 'Ezek',
         'Dan', 'Hos', 'Joel', 'Amos', 'Obad', 'Jonah', 'Mic', 'Nah', 'Hab', 'Zeph', 'Hag', 'Zech', 'Mal', 'Matt', 'Mark', 'Luke',
         'John', 'Acts', 'Rom', '1Cor', '2Cor', 'Gal', 'Eph', 'Phil', 'Col', '1Thess', '2Thess', '1Tim', '2Tim', 'Titus', 'Phlm', 'Heb',
         'Jas', '1Pet', '2Pet', '1John', '2John', '3John', 'Jude', 'Rev']
RANK = {b: i for i, b in enumerate(ORDER)}


def book(name):
    s = name.lower()
    s = re.sub(r'\(.*|gospel of|\bsive\b.*|cod\..*|translatio.*', '', s)
    s = re.sub(r'\biii\b', '3', s); s = re.sub(r'\bii\b', '2', s); s = re.sub(r'\bi\b', '1', s)
    s = re.sub(r'[^a-z0-9]', '', s)
    if s in BOOKS:
        return BOOKS[s]
    for k in ('regnorum', 'paralipomenon'):          # "Regnorum I (Samuelis ...)" -> regnorum1
        if s.startswith(k):
            return BOOKS.get(k + s[len(k):][:1])
    for k, v in BOOKS.items():
        if len(k) > 3 and s.startswith(k):
            return v
    return None


# LXX books by First1KGreek work id (titles are Latin and irregular). Not mapped, so not in the index: 1 Esdras,
# 3-4 Maccabees, Odes, Psalms of Solomon, the Greek additions (Susanna, Bel, Epistle of Jeremiah).
LXX_IDS = {'tlg001': 'Gen', 'tlg002': 'Exod', 'tlg003': 'Lev', 'tlg004': 'Num', 'tlg005': 'Deut', 'tlg006': 'Josh', 'tlg008': 'Judg',
           'tlg010': 'Ruth', 'tlg011': '1Sam', 'tlg012': '2Sam', 'tlg013': '1Kgs', 'tlg014': '2Kgs', 'tlg015': '1Chr', 'tlg016': '2Chr',
           'tlg018': 'Ezra', 'tlg019': 'Esth', 'tlg020': 'Jdt', 'tlg021': 'Tob', 'tlg023': '1Macc', 'tlg024': '2Macc', 'tlg027': 'Ps',
           'tlg029': 'Prov', 'tlg031': 'Song', 'tlg032': 'Job', 'tlg033': 'Wis', 'tlg034': 'Sir', 'tlg036': 'Hos', 'tlg037': 'Amos',
           'tlg038': 'Mic', 'tlg039': 'Joel', 'tlg040': 'Obad', 'tlg041': 'Jonah', 'tlg042': 'Nah', 'tlg043': 'Hab', 'tlg044': 'Zeph',
           'tlg045': 'Hag', 'tlg046': 'Zech', 'tlg047': 'Mal', 'tlg048': 'Isa', 'tlg049': 'Jer', 'tlg050': 'Bar', 'tlg051': 'Lam',
           'tlg053': 'Ezek', 'tlg056': 'Dan', 'tlg057': 'Dan'}


def lxx_psalm(c):
    """LXX chapter -> Hebrew chapter (first of a merged pair)."""
    if c <= 8: return c
    if c in (9,): return 9
    if c <= 112: return c + 1
    if c == 113: return 114
    if c in (114, 115): return 116
    if c <= 145: return c + 1
    return 147


def key(b, c, v):
    return (RANK.get(b, 999), int(c), int(v))


def label(k):
    return f'{ORDER[k[0]] if k[0] < len(ORDER) else "?"} {k[1]}:{k[2]}'


# ---------------------------------------------------------------- generic: index + matching
def index(seqs, stop):
    """seqs: [(tokens, verses)] with one verse key per token. -> {gram: set(verse)}"""
    g2v = collections.defaultdict(set)
    for toks, vs in seqs:
        for i in range(len(toks) - N + 1):
            g = tuple(toks[i:i + N])
            if sum(x not in stop for x in g) >= 2:
                g2v[g].add(vs[i])
    return g2v


def credit(w, g2v, common=frozenset()):
    """verses cited in token list w: spans as in usus (maximal runs covered by matching grams)."""
    hits = [g2v.get(tuple(w[i:i + N])) for i in range(len(w) - N + 1)]
    cov = [False] * len(w)
    for i, h in enumerate(hits):
        if h:
            for j in range(i, i + N): cov[j] = True
    out, i = set(), 0
    while i < len(w):
        if not cov[i]:
            i += 1; continue
        j = i
        while j < len(w) and cov[j]: j += 1
        grams = [h for h in hits[i:max(i, j - N + 1)] if h]
        uni = {next(iter(v)) for v in grams if len(v) == 1}
        if uni:
            out |= uni
        elif grams and len(set().union(*grams)) <= 3:          # parallels (synoptics, Kings/Chronicles): keep;
            c = collections.Counter(x for v in grams for x in v)    # a phrase found in 4+ verses is a stock phrase: drop
            top = max(c.values())
            out.add(min(x for x, n in c.items() if n == top))
        i = j
    return out


def tally(works, g2v, bible_tokens, stop):
    common = frozenset(stop) | {x for x, _ in collections.Counter(bible_tokens).most_common(200)}
    cnt = collections.Counter()
    for w in works:
        cnt.update(credit(w, g2v, common))
    return cnt


# ---------------------------------------------------------------- Greek
def greek_bible(tf=None):
    """LXX + Greek NT as [(tokens, verse keys)], tokens normalised by census_gr._n (and tf, if given, per word)."""
    import census_classical as CC, census_gr as C
    seqs = []
    for f in sorted(glob.glob(os.path.join(CC.ROOT, 'First1KGreek/data/tlg0527/*/*grc*.xml')) +
                    glob.glob(os.path.join(CC.ROOT, 'canonical-greekLit/data/tlg0031/*/*grc*.xml'))):
        tid = f.split('/')[-1].split('.')[1]
        b = LXX_IDS.get(tid) if 'tlg0527' in f else book(CC.meta(f)[1])
        if not b:
            continue
        toks, vs = [], []
        for ref, t in CC.segments(open(f, encoding='utf-8', errors='replace').read()):
            parts = ref.rsplit(':', 1)[-1].split('.')       # ...1st1K-grc1.13.5[.578]: chapter, verse, then milestones
            e = next((i for i, x in enumerate(parts) if 'grc' in x), None)
            p = parts[e + 1:e + 3] if e is not None else []
            if len(p) < 2 or not all(x.isdigit() for x in p):
                continue
            c, v = int(p[0]), int(p[1])
            bb = b
            if b == 'Ps': c = lxx_psalm(c)
            if b == 'Ezra' and c > 10: bb, c = 'Neh', c - 10          # LXX Esdras B = Ezra 1-10 + Nehemiah 1-13
            ws = re.findall(r'[α-ω]+', C._n(t))
            if tf: ws = [tf(x) for x in ws]
            toks += ws; vs += [key(bb, c, v)] * len(ws)
        seqs.append((toks, vs))
    return seqs


def greek():
    """Migne's Greek to about 600 (PG 1-86, the same cut as the Latin), works found from the running heads as in
    usus_pg.py. PG 15-16 (Origen's Hexapla) are Bible text themselves and are left out."""
    import census_gr as C, usus as UG, usus_pg as UP
    seqs = greek_bible()
    g2v = index(seqs, UG.STOP)
    works = []
    for work in sorted(os.listdir(UP.K)):
        m = re.search(r'pg-?(\d{3}(?:-\d)?)$', work)
        if not m or not os.path.isdir(os.path.join(UP.K, work, 'text')):
            continue
        vol = m.group(1)
        if int(vol[:3]) > 86 or vol[:3] in ('015', '016') or not os.path.exists(os.path.join(UP.HEADS, vol + '.tsv')):
            continue
        for _, pages in UP.segments(vol, work).items():
            w = ' '.join(C.norm(open(os.path.join(UP.K, work, 'text', f'p-{p:04d}.txt'), encoding='utf-8', errors='replace').read())
                         for p in pages).split()
            if len(w) >= 1000:
                works.append(w)
    return tally(works, g2v, [t for q, _ in seqs for t in q], UG.STOP), len(works)


# ---------------------------------------------------------------- Latin (canon spine, n-gram stream, to 600)
def latin():
    cnt, works = collections.defaultdict(set), set()
    for r in csv.DictReader(open(os.path.join(STUDIES, 'canon', 'spine', 'spine.tsv'), encoding='utf-8'), delimiter='\t'):
        if 'ngram' not in r['streams'] or not r['author_year'].isdigit() or int(r['author_year']) > 600:
            continue
        m = re.match(r'(\w+)\.(\d+)\.(\d+)$', r['vulg'])      # Vulgate numbering, as the Greek and Coptic keep LXX numbering
        if not m or m.group(1) not in RANK:
            continue
        b, c = m.group(1), int(m.group(2))
        if b == 'Ps': c = lxx_psalm(c)
        cnt[key(b, c, m.group(3))].add(r['idno']); works.add(r['idno'])
    return collections.Counter({k: len(v) for k, v in cnt.items()}), len(works)


# ---------------------------------------------------------------- Syriac
def tf(path):
    """Text-Fabric node feature -> {node: value}"""
    out, n, body = {}, 0, False
    for line in open(path, encoding='utf-8'):
        line = line.rstrip('\n')
        if not body:
            body = line == ''
            continue
        if '\t' in line:
            a, v = line.split('\t', 1)
            n = int(a) if '-' not in a else int(a.split('-')[0])
        else:
            n, v = n + 1, line
        out[n] = v
    return out


def oslots(path):
    out, n, body = {}, 0, False
    for line in open(path, encoding='utf-8'):
        line = line.rstrip('\n')
        if not body:
            body = line == ''
            continue
        if '\t' in line:
            a, v = line.split('\t', 1); n = int(a)
        else:
            n, v = n + 1, line
        out[n] = v
    return out


def syriac():
    import usus_syriac as US
    R = US.RAW
    words, bk, ch, vs = (tf(os.path.join(R, f'peshitta-{x}.tf')) for x in ('word', 'book', 'chapter', 'verse'))
    slots = oslots(os.path.join(R, 'peshitta-oslots.tf'))
    vnode = {}
    for n, rng in slots.items():
        if n in vs:
            for part in rng.split(','):
                a, _, b = part.partition('-')
                for s in range(int(a), int(b or a) + 1):
                    vnode[s] = n
    toks, vv = [], []
    for s in sorted(words):
        n = vnode.get(s)
        b = book(bk.get(n, '')) if n else None
        for t in US.norm(words[s]):
            toks.append(t); vv.append(key(b, ch[n], vs[n]) if b else None)
    seqs = [(toks, vv)]
    docs = [(os.path.basename(f)[:-4], *US.tei(f)) for f in sorted(glob.glob(os.path.join(US.TEI, '*.xml')))]
    for f in sorted(glob.glob(os.path.join(US.TEI, '*.xml'))):
        s = open(f, encoding='utf-8').read()
        if 'New Testament in Syriac' not in s:
            continue
        b = book(re.search(r'<title[^>]*level="a"[^>]*>([^<]*)', s).group(1))
        t2, v2 = [], []
        for cm in re.finditer(r'<div type="chapter" n="(\d+)"[^>]*>(.*?)</div>', s, re.S):
            for vm in re.finditer(r'<ab type="verse" n="(\d+)"[^>]*>(.*?)</ab>', cm.group(2), re.S):
                ws = US.norm(re.sub(r'<[^>]+>', ' ', re.sub(r'<note[\s\S]*?</note>', ' ', vm.group(2))))
                t2 += ws; v2 += [key(b, cm.group(1), vm.group(1))] * len(ws)
        seqs.append((t2, v2))
    stop = {w for w, _ in collections.Counter(toks).most_common(60)}
    g2v = index(seqs, stop)
    g2v = {g: {v for v in s if v} for g, s in g2v.items() if any(s)}
    works = [d[4] for d in docs if not d[5] and len(d[4]) >= 1000]
    return tally(works, g2v, [t for q, _ in seqs for t in q], stop), len(works)


# ---------------------------------------------------------------- rabbinic
def rabbinic():
    import usus_rabbinic as UR
    seqs, allb = [], []
    for f in sorted(glob.glob(UR.R + '/Tanakh/*.json')):
        if f.endswith('licenses.json'):
            continue
        b = book(os.path.basename(f)[:-5])
        d = json.load(open(f, encoding='utf-8'))
        toks, vs = [], []
        for ci, chap in enumerate(d.get('text', [])):
            for vi, verse in enumerate(chap):
                ws = UR.norm(verse if isinstance(verse, str) else ' '.join(UR.flat(verse)))
                toks += ws; vs += [key(b, ci + 1, vi + 1)] * len(ws)
        seqs.append((toks, vs)); allb += toks
    stop = {w for w, _ in collections.Counter(allb).most_common(60)}
    g2v = index(seqs, stop)
    works = [w for k, w in UR.works() if len(w) >= 1000]
    return tally(works, g2v, allb, stop), len(works)


# ---------------------------------------------------------------- Coptic
def coptic():
    import usus_coptic as UC
    seqs, allk = [], []
    VERSE = re.compile(r'<verse_n [^>]*?verse_n="(\d+)"[^>]*>(.*?)</verse_n>', re.S)
    for z in ('sahidic.ot/sahidic.ot_TT.zip', 'sahidica.nt/sahidica.nt_TT.zip', 'bohairic.nt/bohairic.nt_TT.zip'):
        with zipfile.ZipFile(os.path.join(UC.R, z)) as zf:
            for n in sorted(zf.namelist()):
                m = re.match(r'(?:\d+_)?(.+?)_(\d+)\.tt$', n.split('/')[-1])
                if not m:
                    continue
                b, c = book(m.group(1)), int(m.group(2))
                if not b:
                    continue
                if b == 'Ps' and z.startswith('sahidic.ot'): c = lxx_psalm(c)
                s = zf.read(n).decode('utf-8')
                toks, vs = [], []
                for vm in VERSE.finditer(s):
                    ks = [UC.key(g) for g in UC.groups(vm.group(2))]
                    toks += ks; vs += [key(b, c, vm.group(1))] * len(ks)
                seqs.append((toks, vs)); allk += toks
    stop = {w for w, _ in collections.Counter(allk).most_common(60)}
    g2v = index(seqs, stop)
    works = []
    for folder in sorted(os.listdir(UC.R)):
        if UC.NOT_CORPUS.search(folder) or not os.path.isdir(os.path.join(UC.R, folder)):
            continue
        gs = []
        for f in sorted(glob.glob(f'{UC.R}/{folder}/*_TT/*.tt')):
            s = open(f, encoding='utf-8').read()
            if UC.ok(s): gs += UC.groups(s)
        if len(gs) >= 1000:
            works.append([UC.key(g) for g in gs])
    return tally(works, g2v, allk, stop), len(works)


def main():
    res = {}
    for name, fn in (('Greek', greek), ('Latin', latin), ('Syriac', syriac), ('Hebrew', rabbinic), ('Coptic', coptic)):
        cnt, nworks = fn()
        res[name] = (cnt, nworks)
        top = cnt.most_common(12)
        print(f'{name}: {nworks} works, {len(cnt):,} verses cited; top: ' + ', '.join(f'{label(k)} ({n})' for k, n in top), flush=True)
    with open(os.path.join(OUT, 'verses-xlang.tsv'), 'w', encoding='utf-8') as o:
        o.write('language\tworks_in_corpus\tverse\tworks_citing\trank\n')
        for name, (cnt, nw) in res.items():
            for r, (k, n) in enumerate(sorted(cnt.items(), key=lambda x: (-x[1], x[0])), 1):
                o.write(f'{name}\t{nw}\t{label(k)}\t{n}\t{r}\n')


if __name__ == '__main__':
    main()
