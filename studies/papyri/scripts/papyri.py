#!/usr/bin/env python3
"""papyri: which verses the papyri copied, and which they used. Rules frozen in ../PLAN.md. No tokens.

    python3 -I studies/papyri/scripts/papyri.py

Data: ~/patrologia/raw/papyri/idp.data (papyri.info; DDbDP, HGV, DCLP/LDAB; CC BY 3.0).
Layer A  copied: DCLP biblical manuscripts, passages parsed from the LDAB overview.
Layer B  used:   B-meta = passages named in the overview of DCLP uses (amulets, liturgy, ...);
                 B-match = 5-gram matches of transcribed Greek (DDbDP + DCLP uses) against LXX + NT.
Writes studies/papyri/census/*.tsv
"""
import collections, glob, os, random, re, sys
import xml.etree.ElementTree as ET
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STUDIES = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(STUDIES, 'usus', 'scripts'))
sys.path.insert(0, os.path.join(STUDIES, 'sensus', 'scripts'))
import verses_xlang as V
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fill_nt as F                                         # noqa: E402
import census_gr as C                                       # noqa: E402
import usus as U                                            # noqa: E402

IDP = os.path.expanduser('~/patrologia/raw/papyri/idp.data')
OUT = os.path.join(HERE, 'census')
TEI = '{http://www.tei-c.org/ns/1.0}'
N = 5
BRK = '|'


# ------------------------------------------------------------------ normalisation (PLAN: B-match)
def itac(w):
    w = w.replace('ου', '\x01')
    for a, b in (('ει', 'ι'), ('οι', 'ι'), ('αι', 'ε'), ('η', 'ι'), ('υ', 'ι'), ('ω', 'ο')):
        w = w.replace(a, b)
    return w.replace('\x01', 'ου')


STOP = {itac(w) for w in U.STOP}


# ------------------------------------------------------------------ dates
def year(v):
    m = re.match(r'(-?)0*(\d{1,4})', v or '')
    if not m:
        return None
    y = int(m.group(2))
    return -y if m.group(1) else y


def cent(y):
    return (y - 1) // 100 + 1 if y > 0 else -((-y - 1) // 100 + 1)


def centuries(nb, na):
    """centuries a date range touches, each with weight 1/n (no century 0)."""
    if nb is None and na is None:
        return []
    nb = nb if nb is not None else na
    na = na if na is not None else nb
    if na < nb:
        nb, na = na, nb
    cs = [c for c in range(cent(nb), cent(na) + 1) if c != 0]
    return [(c, 1 / len(cs)) for c in cs]


def odate(root):
    for d in root.iter(TEI + 'origDate'):
        nb, na, wh = d.get('notBefore'), d.get('notAfter'), d.get('when')
        if nb or na or wh:
            return year(nb or wh), year(na or wh)
    return None, None


# ------------------------------------------------------------------ book names (PLAN: Layer A parse)
NAMES = {
    'genesis': 'Gen', 'genesin': 'Gen', 'exodus': 'Exod', 'leviticus': 'Lev', 'levit': 'Lev', 'lev': 'Lev',
    'numeri': 'Num', 'numbers': 'Num', 'deuteronomium': 'Deut', 'deuteronomy': 'Deut', 'joshua': 'Josh',
    'josue': 'Josh', 'iosue': 'Josh', 'iudices': 'Judg', 'judices': 'Judg', 'judges': 'Judg', 'ruth': 'Ruth',
    'samuel': 'SAM', 'sam': 'SAM', 'kings': 'KGDMS', 'kingdoms': 'KGDMS', 'regnorum': 'KGDMS',
    'chronicles': 'CHR', 'paralipomenon': 'CHR', 'nehemias': 'Neh', 'nehemiah': 'Neh', 'esther': 'Esth',
    'iudith': 'Jdt', 'judith': 'Jdt', 'tobias': 'Tob', 'tobit': 'Tob', 'maccabaei': 'MACC', 'iob': 'Job', 'job': 'Job',
    'psalm': 'Ps', 'psalms': 'Ps', 'psalmi': 'Ps', 'psalmus': 'Ps', 'proverbs': 'Prov', 'proverbia': 'Prov',
    'ecclesiastes': 'Eccl', 'canticum': 'Song', 'sapientia': 'Wis', 'wisdom': 'Wis', 'sirach': 'Sir',
    'ecclesiasticus': 'Sir', 'oseas': 'Hos', 'hosea': 'Hos', 'hoseah': 'Hos', 'os': 'Hos', 'amos': 'Amos',
    'michaeas': 'Mic', 'micah': 'Mic', 'joel': 'Joel', 'abdias': 'Obad', 'obadiah': 'Obad', 'jonas': 'Jonah',
    'jonah': 'Jonah', 'jon': 'Jonah', 'nahum': 'Nah', 'habakuk': 'Hab', 'habakkuk': 'Hab', 'habacuc': 'Hab',
    'sophonias': 'Zeph', 'zephanias': 'Zeph', 'zephaniah': 'Zeph', 'haggai': 'Hag', 'aggaeus': 'Hag',
    'aggaeum': 'Hag', 'zacharias': 'Zech', 'zechariah': 'Zech', 'malachias': 'Mal', 'malachi': 'Mal',
    'isaias': 'Isa', 'isaiah': 'Isa', 'jesaiah': 'Isa', 'is': 'Isa', 'jeremias': 'Jer', 'jeremiah': 'Jer',
    'baruch': 'Bar', 'lamentationes': 'Lam', 'lamentations': 'Lam', 'threni': 'Lam', 'ezechiel': 'Ezek',
    'ezekiel': 'Ezek', 'daniel': 'Dan', 'dan': 'Dan', 'ode': 'ODES', 'odes': 'ODES',
    'mattheus': 'Matt', 'matthew': 'Matt', 'matth': 'Matt', 'mt': 'Matt', 'marcus': 'Mark', 'mark': 'Mark',
    'mc': 'Mark', 'mk': 'Mark', 'lucas': 'Luke', 'luke': 'Luke', 'lc': 'Luke', 'johannes': 'JOH', 'joh': 'JOH',
    'jh': 'JOH', 'jo': 'JOH', 'john': 'JOH', 'acta apostolorum': 'Acts', 'acta apostol': 'Acts',
    'acta apost': 'Acts', 'acts': 'Acts', 'act': 'Acts', 'ac': 'Acts', 'romans': 'Rom', 'rom': 'Rom',
    'corinthians': 'COR', 'corinth': 'COR', 'cor': 'COR', 'kor': 'COR', 'galatians': 'Gal', 'galat': 'Gal',
    'gal': 'Gal', 'ephesians': 'Eph', 'ephesans': 'Eph', 'ephes': 'Eph', 'eph': 'Eph', 'philippians': 'Phil',
    'philippenses': 'Phil', 'philippans': 'Phil', 'philip': 'Phil', 'phil': 'Phil', 'colossians': 'Col',
    'coloss': 'Col', 'colos': 'Col', 'col': 'Col', 'thessalonians': 'THESS', 'thessalonian': 'THESS',
    'thessal': 'THESS', 'thess': 'THESS', 'timotheus': 'TIM', 'timoth': 'TIM', 'tim': 'TIM', 'titus': 'Titus',
    'tit': 'Titus', 'philemon': 'Phlm', 'philem': 'Phlm', 'hebrews': 'Heb', 'hebr': 'Heb', 'heb': 'Heb',
    'jacobus': 'Jas', 'jac': 'Jas', 'jc': 'Jas', 'james': 'Jas', 'petrus': 'PET', 'petr': 'PET', 'pet': 'PET',
    'pt': 'PET', 'peter': 'PET', 'petri': 'PET', 'judas': 'Jude', 'jd': 'Jude', 'apocalypse': 'Rev',
    'apocalypsis': 'Rev', 'apocalyps': 'Rev', 'aposcalypsis': 'Rev',
}
NUMBERED = {'SAM': {1: '1Sam', 2: '2Sam'}, 'KGDMS': {1: '1Sam', 2: '2Sam', 3: '1Kgs', 4: '2Kgs'},
            'CHR': {1: '1Chr', 2: '2Chr'}, 'MACC': {1: '1Macc', 2: '2Macc'}, 'JOH': {1: '1John', 2: '2John', 3: '3John'},
            'COR': {1: '1Cor', 2: '2Cor'}, 'THESS': {1: '1Thess', 2: '2Thess'}, 'TIM': {1: '1Tim', 2: '2Tim'},
            'PET': {1: '1Pet', 2: '2Pet'}}
UNNUMBERED = {'JOH': 'John'}                     # "Joh" alone is the gospel; other numbered books need their ordinal
NAME_RX = '|'.join(re.escape(k).replace(r'\ ', r'\s+') for k in sorted(NAMES, key=len, reverse=True))
TOK = re.compile(r'(?P<ord>\b0?[1-4]\s*(?=(?:' + NAME_RX + r')\b))?(?P<book>(?:\b|(?<=\d))(?:' + NAME_RX + r'))\b\.?'
                 r'(?:\s*evang\.?|\s*ev\.)?(?P<ord2>\s+0[1-4]\b(?!\s*[\.,]\d))?'
                 r'|(?P<ref>\b\d{1,4}(?:\s?[\.:]\s?\d{1,3}|,\d{1,3})?[a-c]?(?:\s?[-–]\s?\d{1,4}(?:\s?[\.:]\s?\d{1,3}|,\d{1,3})?[a-c]?)?)'
                 r'|(?P<sep>[;,+()]|\band\b)'
                 r'|(?P<word>\b[A-Za-z]{3,}\b)', re.I)
FILLER = {'gospel', 'gospels', 'letter', 'letters', 'evang', 'with', 'title', 'titles', 'end', 'the', 'see', 'also',
          'old', 'new', 'testament', 'paulus', 'apost', 'epistles', 'epistle', 'copt', 'greek', 'extracts', 'beginning',
          'beginnings', 'verses', 'verse', 'chapter', 'chapters', 'version', 'translation', 'recension'}
ONE_CHAPTER = {'Obad', 'Phlm', '2John', '3John', 'Jude'}


class Bible:
    def __init__(self, seqs):
        self.verses = collections.defaultdict(set)
        for _, vs in seqs:
            for k in vs:
                self.verses[(k[0], k[1])].add(k[2])
        self.nchap = collections.Counter()
        for (r, c) in self.verses:
            self.nchap[V.ORDER[r]] = max(self.nchap[V.ORDER[r]], c)

    def has(self, b, c):
        return (V.RANK.get(b, -1), c) in self.verses

    def span(self, b, c1, v1, c2, v2):
        r, out = V.RANK.get(b, -1), []
        for c in range(c1, c2 + 1):
            vs = sorted(self.verses.get((r, c), ()))
            out += [(r, c, v) for v in vs if (c > c1 or v >= v1) and (c < c2 or v <= v2)]
        return out


def parse_ref(r):
    """'3.13-17' -> ((3,13),(3,17)); '14-18' -> ((14,None),(18,None)); '40.3 - 47.1' -> ((40,3),(47,1))."""
    r = re.sub(r'\s', '', r)
    parts = re.split(r'[-–]', r)
    def one(x):
        x = re.sub(r'[^\d\.:,]', '', x)
        m = re.match(r'(\d+)[\.:,](\d+)', x)
        return (int(m.group(1)), int(m.group(2))) if m else (int(x), None)
    a = one(parts[0])
    b = one(parts[1]) if len(parts) > 1 and parts[1] else a
    if a[1] is not None and b[1] is None:                    # 3.13-17: same chapter
        b = (a[0], b[0])
    return a, b, len(parts[0].split('.')[0]) == 3 and parts[0].startswith('0')


def resolve(book, ordinal):
    if book in NUMBERED:
        if ordinal in NUMBERED[book]:
            return NUMBERED[book][ordinal]
        return UNNUMBERED.get(book)
    return book


COMMA_RUN = re.compile(r'\d{1,3},\d{1,3}[a-c]?(?:[-–.]\d{1,3}(?:,\d{1,3})?[a-c]?)*')


def comma_dots(o):
    """German comma notation (fix of 2026-11-16, STUDY §3): in 'Joh 6,8-12.17-22' the dot separates verse
    ranges of the same chapter. Inside a run that begins 'c,v', a dot is a separator, except after a range
    whose end is lower than its start ('Mt 8,25-9.2' = 8:25-9:2), where it is chapter.verse."""
    def fix(m):
        t, out, i = m.group(0), '', 0
        for d in re.finditer(r'(\d+)[a-c]?[-–](\d+)\.(\d+)|\.', t):
            if d.group(0) == '.':
                out += t[i:d.start()] + ', '
            elif int(d.group(2)) < int(d.group(1)):
                out += t[i:d.start()] + d.group(0).replace('.', ',')
            else:
                out += t[i:d.start()] + d.group(0).replace('.', ', ')
            i = d.end()
        return out + t[i:]
    return COMMA_RUN.sub(fix, o)


def parse_overview(o, bible):
    """-> (verse keys, chapter keys, books, unparsed fragments). Rules: PLAN Layer A, detail of 2026-11-16."""
    o = re.sub(r'\b(\d{2,3})\s*\((\d{2,3})\)', lambda m: str(min(int(m.group(1)), int(m.group(2))))
               if abs(int(m.group(1)) - int(m.group(2))) == 1 else m.group(0), o)
    o = re.sub(r'\b(passim|partim|fragm\.?|\?)', ' ', o)
    o = comma_dots(o)
    verses, chaps, books, unparsed = set(), set(), set(), []
    book, mode, chap, padded = None, 'chap', None, False
    pending_sep, depth, ode_open = None, 0, False
    for m in TOK.finditer(o):
        if m.group('sep') in ('(', ')'):
            if m.group('sep') == '(':
                depth += 1
            else:
                depth = max(0, depth - 1)
                if ode_open and depth == 0:              # "Ode 1 (Exodus 15.1-19) + 3": back to the Odes
                    book, ode_open, mode, chap = 'ODES', False, 'chap', None
            continue
        if m.group('book'):
            name = re.sub(r'\s+', ' ', m.group('book').lower())
            code = NAMES[name]
            ordn = m.group('ord') or m.group('ord2')
            book = resolve(code, int(ordn) if ordn else None)
            if code == 'ODES':
                book = 'ODES'
            elif depth and 'ODES' in books and not ode_open:
                ode_open = True
            if book:
                books.add(book)
            elif code in NUMBERED:
                unparsed.append(m.group(0).strip())
            mode, chap, padded, pending_sep = 'chap', None, False, None
            continue
        if m.group('sep'):
            pending_sep = ',' if m.group('sep').lower() == 'and' else m.group('sep')
            if pending_sep == ';':
                mode, padded = 'chap', False
            continue
        if m.group('word'):
            if m.group('word').lower() not in FILLER:         # a name outside the book table ends the current book
                book, mode, chap = None, 'chap', None
            continue
        if not book or book == 'ODES' or m.group('ref') is None:
            continue
        a, b, pad = parse_ref(m.group('ref'))
        bb = book
        conv = (lambda c: V.lxx_psalm(c)) if bb == 'Ps' else (lambda c: c)
        if a[1] is None and bb in ONE_CHAPTER:                # Jd 3-5: verses of the only chapter
            verses |= set(bible.span(bb, 1, a[0], 1, b[0]))
            pending_sep = None
            continue
        if a[1] is not None:                                 # chapter.verse
            c1, c2 = conv(a[0]), conv(b[0])
            vs = bible.span(bb, c1, a[1], c2, b[1])
            verses |= set(vs)
            if not vs: unparsed.append(f'{bb} {m.group("ref")}')
            mode, chap, padded = 'verse', a[0], False
        elif mode == 'verse' and pending_sep == ',':          # 42.18, 19 (and 1,24, 25-2,2: into the next chapter)
            vs = (bible.span(bb, conv(chap), a[0], conv(b[0]), b[1]) if b[1] is not None
                  else bible.span(bb, conv(chap), a[0], conv(chap), b[0]))
            if b[1] is not None: chap = b[0]
            verses |= set(vs)
        elif padded and pending_sep == ',':                   # Psalm 047, 12-13
            vs = bible.span(bb, conv(chap), a[0], conv(chap), b[0])
            verses |= set(vs)
            chaps.discard((V.RANK.get(bb, 999), conv(chap)))
            mode = 'verse'
        elif (chap is not None and pending_sep == ',' and mode == 'chap'
              and max(a[0], b[0]) > bible.nchap.get(bb, 999)):  # Lc 4, 24-25
            vs = bible.span(bb, conv(chap), a[0], conv(chap), b[0])
            verses |= set(vs)
            chaps.discard((V.RANK.get(bb, 999), conv(chap)))
            mode = 'verse'
        else:                                                  # bare chapters
            for c in range(a[0], b[0] + 1):
                cc = conv(c)
                if bible.has(bb, cc): chaps.add((V.RANK.get(bb, 999), cc))
                else: unparsed.append(f'{bb} {c}')
            chap, padded, mode = a[0], pad, 'chap'
        pending_sep = None
    return verses, chaps, books, unparsed


# ------------------------------------------------------------------ EpiDoc text (PLAN: B-match extraction)
SKIP = {'del', 'note', 'certainty', 'figure', 'desc', 'head', 'handShift', 'surplus', 'rdg', 'orig', 'sic', 'abbr', 'reg2'}
SPACE = {'g', 'milestone', 'cb', 'pb'}


def flatten(el, edited, out):
    tag = el.tag.replace(TEI, '')
    if tag == 'choice':
        kids = {k.tag.replace(TEI, ''): k for k in el}
        pick = next((kids[t] for t in ('reg', 'corr', 'expan') if t in kids), next(iter(el), None))
        if pick is not None: flatten_inner(pick, edited, out)
    elif tag == 'app':
        lem = el.find(TEI + 'lem')
        if lem is not None: flatten_inner(lem, edited, out)
    elif tag == 'subst':
        add = el.find(TEI + 'add')
        if add is not None: flatten_inner(add, edited, out)
    elif tag in ('gap', 'space'):
        out.append(' ' + BRK + ' ')
    elif tag == 'supplied':
        if edited: flatten_inner(el, edited, out)
        else: out.append(' ' + BRK + ' ')
    elif tag == 'lb':
        out.append('' if el.get('break') == 'no' else ' ')
    elif tag in SPACE:
        out.append(' ')
    elif tag in SKIP:
        pass
    else:
        flatten_inner(el, edited, out)
    if el.tail: out.append(el.tail)


def flatten_inner(el, edited, out):
    if el.text: out.append(el.text)
    for k in el: flatten(k, edited, out)


def tokens(edition, edited):
    out = []
    flatten_inner(edition, edited, out)
    t = C._n(''.join(out))
    return [w if w == BRK else itac(w) for w in re.findall(r'[α-ω]+|\|', t)]


def edition_of(root):
    for d in root.iter(TEI + 'div'):
        if d.get('type') == 'edition':
            return d
    return None


# ------------------------------------------------------------------ v3 marks (PLAN: v3 rule)
MARK_G = {'stauros', 'rho-cross', 'chirho'}
MARK_WORD = re.compile(r'(?<![α-ω])(χριστ|θεοτοκ|τριαδ|μοναχ|μοναστηρ)')
MARK_META = re.compile(r'christlich|kirche|bischof|kloster|diakon|mönch|\bapa\b|jüdisch|\bjude|synagoge', re.I)


def text_marked(ed):
    if any(g.get('type') in MARK_G for g in ed.iter(TEI + 'g')):
        return True
    out = []
    flatten_inner(ed, True, out)
    return MARK_WORD.search(C._n(''.join(out))) is not None


# ------------------------------------------------------------------ matching
def spans(w, g2v):
    hits = [g2v.get(tuple(w[i:i + N])) for i in range(len(w) - N + 1)]
    cov = [False] * len(w)
    for i, h in enumerate(hits):
        if h:
            for j in range(i, i + N): cov[j] = True
    out, i = [], 0
    while i < len(w):
        if not cov[i]:
            i += 1; continue
        j = i
        while j < len(w) and cov[j]: j += 1
        grams = [h for h in hits[i:max(i, j - N + 1)] if h]
        uni = {next(iter(v)) for v in grams if len(v) == 1}
        if uni:
            out.append((i, j, uni))
        elif grams and len(set().union(*grams)) <= 3:
            c = collections.Counter(x for v in grams for x in v)
            top = max(c.values())
            out.append((i, j, {min(x for x, n in c.items() if n == top)}))
        i = j
    return out


# ------------------------------------------------------------------ document types (PLAN: B-match type rule)
HGV_TYPES = [('amulet/prayer', r'amulett|amulet|phylakter|zauber|magisch|magic|spell|gebet|prayer|fluch|curse'),
             ('letter', r'brief|letter|epistul'),
             ('liturgy/hymn', r'liturg|hymn|lection|lektion'),
             ('school', r'schul|school|übung|exercise'),
             ('legal/administrative', r'vertrag|contract|kauf|sale|pacht|lease|darlehen|loan|quittung|receipt|eingabe|petition|testament|will\b|urkunde'),
             ('list/account', r'liste|\blist\b|abrechnung|account|konto')]
DCLP_TYPES = [('amulet/prayer', r'amulet|phylakter|magic|spell|incantation|prayer'),
              ('liturgy/hymn', r'liturgy|hymn|lectionar'),
              ('school', r'school|writing exercise'),
              ('letter', r'\bletter'),
              ('Christian literature', r'homily|sermon|theology|hagiography|commentary|florilegium')]
USE_RX = re.compile(r'amulet|phylakter|magic|spell|incantation|prayer|liturgy|hymn|school|writing exercise|letter|'
                    r'homily|sermon|theology|hagiography|commentary|florilegium|lectionar', re.I)


def first_type(text, rules):
    for name, rx in rules:
        if re.search(rx, text, re.I):
            return name
    return 'other'


# ------------------------------------------------------------------ main
def label(k):
    return V.label(k)


def run_b(g2v, suffix, rule, toks, cstr, tag, v3=False):
    matches, denom = [], collections.Counter()
    random.seed(20261116)
    for rec, w, we in toks:
        if sum(x != BRK for x in w) < N:
            continue
        for c, wt in centuries(rec['nb'], rec['na']):
            denom[(rec['type'], c)] += wt
        denom[(rec['type'], 'all')] += 1
        found = set()
        for i, j, vs in spans(w, g2v):
            found |= vs
            st = 'strict'
            if v3:
                st = 'strict' if (rec['marked'] or j - i >= 8) else 'shared-language'
            matches.append((rec, st, sorted(vs), ' '.join(w[i:j]), ' '.join(w[max(0, i - 8):i]), ' '.join(w[j:j + 8])))
        for i, j, vs in spans(we, g2v):
            if not vs & found:
                matches.append((rec, 'edited-only', sorted(vs), ' '.join(we[i:j]), ' '.join(we[max(0, i - 8):i]), ' '.join(we[j:j + 8])))
    with open(os.path.join(OUT, f'used-matches{suffix}.tsv'), 'w', encoding='utf-8') as o:
        o.write('id\ttype\tnot_before\tnot_after\tcenturies\tstatus\tverses\ttag\tmatched\tbefore\tafter\ttitle\n')
        for rec, st, vs, mt, bf, af in matches:
            o.write(f"{rec['id']}\t{rec['type']}\t{rec['nb']}\t{rec['na']}\t{cstr(rec)}\t{st}\t{' '.join(label(k) for k in vs)}\t"
                    f"{' '.join(t for t in (tag(k) for k in vs) if t)}\t{mt}\t{bf}\t{af}\t{rec['title']}\n")
    ui, users, seen = collections.defaultdict(set), collections.Counter(), set()
    for rec, st, vs, *_ in matches:
        if st != 'strict': continue
        for k in vs: ui[k].add(rec['id'])
        if rec['id'] not in seen:
            seen.add(rec['id'])
            for c, wt in centuries(rec['nb'], rec['na']): users[(rec['type'], c)] += wt
            users[(rec['type'], 'all')] += 1
    with open(os.path.join(OUT, f'used-verses{suffix}.tsv'), 'w', encoding='utf-8') as o:
        o.write('verse\titems_strict\ttag\n')
        for k, s in sorted(ui.items(), key=lambda x: (-len(x[1]), x[0])):
            o.write(f'{label(k)}\t{len(s)}\t{tag(k)}\n')
    types = sorted({t for t, _ in denom})
    cs = sorted({c for _, c in denom if c != 'all'})
    with open(os.path.join(OUT, f'used-types-century{suffix}.tsv'), 'w', encoding='utf-8') as o:
        o.write('type\tcentury\titems\titems_using_scripture\tshare\n')
        for t in types:
            for c in ['all'] + cs:
                d = denom[(t, c)]
                if d: o.write(f'{t}\t{c}\t{d:.1f}\t{users[(t, c)]:.1f}\t{users[(t, c)] / d:.4f}\n')
    strict = [m for m in matches if m[1] == 'strict']
    with open(os.path.join(OUT, f'sample{suffix}.tsv'), 'w', encoding='utf-8') as o:
        o.write('id\ttype\tverses\tbefore\tmatched\tafter\n')
        for rec, st, vs, mt, bf, af in random.sample(strict, min(100, len(strict))):
            o.write(f"{rec['id']}\t{rec['type']}\t{' '.join(label(k) for k in vs)}\t{bf}\t{mt}\t{af}\n")
    if v3:
        print(f'  v3 tagged shared-language: {sum(m[1] == "shared-language" for m in matches)} spans')
    print(f'B-match {rule}: {len(toks)} transcribed uses; {len(strict)} strict spans in {len(seen)} items; '
          f'{sum(m[1] == "edited-only" for m in matches)} spans only with restorations')
    print('  most-used verses:', ', '.join(f'{label(k)} ({len(s)})' for k, s in sorted(ui.items(), key=lambda x: -len(x[1]))[:20]))
    for t in types:
        d = denom[(t, 'all')]
        print(f'  {t:22} {d:8.0f} items  {users[(t, "all")]:6.0f} use Scripture ({users[(t, "all")] / d:.2%})')



def main():
    seqs = V.greek_bible(itac)
    bible = Bible(V.greek_bible())
    g2v = V.index(seqs, STOP)
    print(f'Bible: {sum(len(t) for t, _ in seqs):,} words, {len(g2v):,} 5-grams', flush=True)
    os.makedirs(OUT, exist_ok=True)

    # ---- DCLP: copies (A), catalogue uses (B-meta), transcribed uses (B-match)
    A, Bmeta, unparsed, items = [], [], collections.Counter(), []
    for f in sorted(glob.glob(os.path.join(IDP, 'DCLP', '*', '*.xml'))):
        try:
            root = ET.parse(f).getroot()
        except ET.ParseError:
            unparsed['(xml error) ' + os.path.basename(f)] += 1; continue
        terms = [(t.get('type') or '', (t.text or '').strip()) for t in root.iter(TEI + 'term')]
        allterms = ' '.join(v for _, v in terms)
        ov = ' ; '.join(v for t, v in terms if t == 'overview')
        rel = ' '.join(v for t, v in terms if t == 'religion').lower()
        nb, na = odate(root)
        tid = os.path.basename(f)[:-4]
        title = (root.find(f'.//{TEI}title').text or '').strip() if root.find(f'.//{TEI}title') is not None else ''
        biblical = re.match(r'\s*(Old|New) Testament', ov) is not None
        religious = re.search(r'christian|jewish|gnostic|manich', rel) is not None
        # fix of 2026-11-16 (STUDY §3): on a biblical record "letter" names the genre of the book (an epistle),
        # not a use; such a record is a use only if another use keyword applies
        is_use = USE_RX.search(re.sub(r'(?i)letters?', ' ', allterms) if biblical else allterms) is not None
        vers, chs, bks, un = (set(), set(), set(), [])
        if ov and (biblical or religious):
            # fix of 2026-11-16 (STUDY §3): the header before the first ';' names authors ("Lucas" for Acts,
            # "Johannes evang." for 1-3 John); it counts as books only if the rest names no book
            head, _, rest = ov.partition(';')
            vers, chs, bks, un = parse_overview(rest, bible) if rest.strip() else (set(), set(), set(), [])
            if not bks:
                vers, chs, bks, un = parse_overview(ov, bible)
            for u in un: unparsed[u] += 1
        lang = 'grc'
        lo = ov.lower()
        if re.search(r'peshitta|harql|harcl|syro|syriac|paulus of tella', lo): lang = 'syr'
        elif re.search(r'vetus latina|latin|vulgat|psalterium romanum', lo): lang = 'lat'
        elif re.search(r'coptic', lo): lang = 'cop'
        else:
            langs = {l.get('ident') for l in root.iter(TEI + 'language')}
            if 'grc' not in langs:
                lang = next((x for x in ('cop', 'la', 'lat', 'syc', 'arc', 'he') if x in langs), 'unknown')
        rec = dict(id='dclp:' + tid, title=title, nb=nb, na=na, lang=lang, verses=vers, chaps=chs, books=bks, overview=ov)
        if is_use:
            rec['type'] = first_type(re.sub(r'(?i)letters?', ' ', allterms) if biblical else allterms, DCLP_TYPES)
            rec['marked'] = re.search(r'christian|jewish', rel) is not None
            if vers or chs or bks: Bmeta.append(rec)
            ed = edition_of(root)
            if ed is not None: items.append((rec, ed))
        elif biblical and (vers or chs or bks):
            rec['ga'] = F.ga_of(open(f, encoding='utf-8').read())
            A.append(rec)
    print(f'DCLP: {len(A)} copies, {len(Bmeta)} catalogued uses, {len(items)} uses with an edition', flush=True)

    # ---- HGV metadata for DDbDP
    hgv = {}
    for f in glob.glob(os.path.join(IDP, 'HGV_meta_EpiDoc', '*', '*.xml')):
        try:
            root = ET.parse(f).getroot()
        except ET.ParseError:
            continue
        t = root.find(f'.//{TEI}title')
        kw = ' '.join((x.text or '') for x in root.iter(TEI + 'term'))
        hgv[os.path.basename(f)[:-4]] = ((t.text or '') if t is not None else '', kw, *odate(root))
    nd = 0
    for f in sorted(glob.glob(os.path.join(IDP, 'DDbDP', '*', '*.xml'))):
        try:
            root = ET.parse(f).getroot()
        except ET.ParseError:
            continue
        ids = [i.text for i in root.iter(TEI + 'idno') if i.get('type') == 'HGV' and i.text]
        meta = next((hgv[x] for i in ids for x in i.split() if x in hgv), ('', '', None, None))
        ed = edition_of(root)
        if ed is None:
            continue
        t = root.find(f'.//{TEI}title')
        rec = dict(id='ddb:' + ((t.text or '').strip() if t is not None else os.path.basename(f)), title=meta[0],
                   nb=meta[2], na=meta[3], lang='grc', type=first_type(meta[0], HGV_TYPES) if first_type(meta[0], HGV_TYPES) != 'other'
                   else first_type(meta[1], HGV_TYPES))
        rec['marked'] = MARK_META.search(meta[0] + ' ' + meta[1]) is not None
        items.append((rec, ed)); nd += 1
    print(f'DDbDP: {nd} documents with an edition', flush=True)

    # ---- outputs
    def cstr(rec):
        return ' '.join(f'{c}' for c, _ in centuries(rec['nb'], rec['na']))

    def tag(k):
        return 'formula' if k == V.key('Matt', 28, 19) else ''

    with open(os.path.join(OUT, 'copied-items.tsv'), 'w', encoding='utf-8') as o:
        o.write('id\ttitle\tnot_before\tnot_after\tcenturies\tlang\tn_verses\tn_chapters\tbooks\toverview\n')
        for r in A:
            o.write(f"{r['id']}\t{r['title']}\t{r['nb']}\t{r['na']}\t{cstr(r)}\t{r['lang']}\t{len(r['verses'])}\t{len(r['chaps'])}\t"
                    f"{' '.join(sorted(r['books']))}\t{r['overview']}\n")

    def per_verse(recs, name):
        tot, early, byc = collections.Counter(), collections.Counter(), collections.defaultdict(float)
        for r in recs:
            for k in r['verses']:
                tot[(r['lang'], k)] += 1
                if r['na'] is not None and r['na'] <= 400: early[(r['lang'], k)] += 1
                for c, wt in centuries(r['nb'], r['na']): byc[(r['lang'], k, c)] += wt
        cs = sorted({c for (_, _, c) in byc})
        with open(os.path.join(OUT, name), 'w', encoding='utf-8') as o:
            o.write('lang\tverse\titems\tcertainly_before_400\t' + '\t'.join(f'c{c}' for c in cs) + '\ttag\n')
            for (lang, k), n in sorted(tot.items(), key=lambda x: (x[0][0], -x[1], x[0][1])):
                o.write(f'{lang}\t{label(k)}\t{n}\t{early[(lang, k)]}\t' + '\t'.join(f'{byc[(lang, k, c)]:.2f}' for c in cs) + f'\t{tag(k)}\n')
        return tot, early

    ctot, cearly = per_verse(A, 'copied-verses.tsv')
    mtot, mearly = per_verse(Bmeta, 'used-catalogue-verses.tsv')

    # coverage per book and century (Greek copies, verse level)
    nverses = collections.Counter(r for (r, c) in bible.verses for _ in bible.verses[(r, c)])

    def coverage(recs, name):
        cov = collections.defaultdict(set)
        for r in recs:
            if r['lang'] != 'grc': continue
            for c, _ in centuries(r['nb'], r['na']):
                for k in r['verses']: cov[(k[0], c)].add(k)
            for k in r['verses']: cov[(k[0], 'all')].add(k)
        cs = sorted({c for (_, c) in cov if c != 'all'})
        with open(os.path.join(OUT, name), 'w', encoding='utf-8') as o:
            o.write('book\tverses_in_book\tattested_all\tshare_all\t' + '\t'.join(f'c{c}' for c in cs) + '\n')
            for i, b in enumerate(V.ORDER):
                n = nverses[i]
                if not n: continue
                a = len(cov[(i, 'all')])
                o.write(f'{b}\t{n}\t{a}\t{a / n:.3f}\t' + '\t'.join(f'{len(cov[(i, c)]) / n:.3f}' for c in cs) + '\n')

    coverage(A, 'copied-books-century.tsv')

    # Layer A fill (PLAN, 2026-11-16): Greek NT copies take the contents of Wikipedia's lists, by GA number
    contents = F.ga_contents(lambda x: bool(parse_overview(x, bible)[2]))
    Af, nfill = [], 0
    with open(os.path.join(OUT, 'filled-items.tsv'), 'w', encoding='utf-8') as o:
        o.write('id\ttitle\tga\tcenturies\tcatalogue_verses\tfilled_verses\tlist_contents\tunparsed\n')
        for r in A:
            g = r.get('ga')
            if r['lang'] == 'grc' and g and g in contents:
                v, c, b, u = parse_overview(contents[g], bible)
                for x in u: unparsed['(list) ' + x] += 1
                f2 = dict(r, verses=r['verses'] | v, chaps=r['chaps'] | c, books=r['books'] | b)
                o.write(f"{r['id']}\t{r['title']}\t{g}\t{cstr(r)}\t{len(r['verses'])}\t{len(f2['verses'])}\t{contents[g]}\t{' | '.join(u)}\n")
                Af.append(f2); nfill += 1
            else:
                Af.append(r)
    per_verse(Af, 'copied-verses-filled.tsv')
    coverage(Af, 'copied-books-century-filled.tsv')
    print(f'A fill: {len(contents)} list rows; {nfill} Greek copies matched by GA number '
          f'({sum(1 for r in A if r.get("ga"))} carry one)', flush=True)

    with open(os.path.join(OUT, 'unparsed.tsv'), 'w', encoding='utf-8') as o:
        o.write('fragment\tcount\n')
        for u, n in unparsed.most_common(): o.write(f'{u}\t{n}\n')

    # ---- console summary
    print(f'A copied: {len(A)} items ({sum(r["lang"] == "grc" for r in A)} Greek); verse-level '
          f'{sum(bool(r["verses"]) for r in A)}, chapter-only {sum(bool(r["chaps"]) and not r["verses"] for r in A)}; '
          f'unparsed fragments {sum(unparsed.values())}')
    print('  most-copied verses (Greek):', ', '.join(f'{label(k)} ({n})' for (l, k), n in [x for x in ctot.most_common() if x[0][0] == 'grc'][:15]))
    print(f'B-meta: {len(Bmeta)} items;', ', '.join(f'{label(k)} ({n})' for (l, k), n in mtot.most_common(12)))
    # ---- B-match, two rules: v1 as frozen; v2 (2026-11-16, after v1 was seen: see STUDY.md) adds to the stop
    # list the 100 commonest normalised word forms of the documentary corpus, computed, as for the rabbinic STOP
    for rec, ed in items:
        rec['marked'] = rec.get('marked') or text_marked(ed)
    print(f"marked Christian/Jewish: {sum(r['marked'] for r, _ in items)} of {len(items)}", flush=True)
    toks = [(rec, tokens(ed, False), tokens(ed, True)) for rec, ed in items]
    freq = collections.Counter(x for rec, w, _ in toks if rec['id'].startswith('ddb:') for x in w if x != BRK)
    doc_stop = {x for x, _ in freq.most_common(100)}
    with open(os.path.join(OUT, 'documentary-stop-v2.tsv'), 'w', encoding='utf-8') as o:
        o.write('form\tcount\n')
        for x, n in freq.most_common(100): o.write(f'{x}\t{n}\n')
    for g, suffix, rule in ((g2v, '', 'v1 (frozen)'), (V.index(seqs, STOP | doc_stop), '-v2', 'v2 (documentary stop list)'),
                            (g2v, '-v3', 'v3 (marked document or 8+ words)')):
        run_b(g, suffix, rule, toks, cstr, tag, v3=suffix == '-v3')


if __name__ == '__main__':
    main()
