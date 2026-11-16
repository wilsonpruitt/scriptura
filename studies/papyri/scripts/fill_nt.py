"""Contents of Greek NT manuscripts from Wikipedia's lists (CC BY-SA 4.0), keyed by Gregory-Aland number.

Rule: PLAN.md, "Layer A fill" (2026-11-16). Lists saved in ~/patrologia/raw/papyri/wikipedia/:
List_of_New_Testament_papyri.wiki (rev 1366826565), List_of_New_Testament_uncials.wiki (rev 1354573610).
"""
import os, re

WP = os.path.expanduser('~/patrologia/raw/papyri/wikipedia')


def unwiki(s):
    s = re.sub(r'<ref[^>]*/>', '', s)
    s = re.sub(r'<ref[^>]*>.*?</ref>', '', s, flags=re.S)
    s = re.sub(r'<br\s*/?>', ' ; ', s, flags=re.I)
    s = re.sub(r'\{\{[^{}]*\}\}', '', s)
    s = re.sub(r'\[\[(?:[^\]|]*\|)?([^\]]*)\]\]', r'\1', s)
    s = re.sub(r'\[https?://\S+\s*([^\]]*)\]', r'\1', s)
    s = re.sub(r"'''?|<[^>]+>", '', s)
    return s.strip().lstrip('|').strip()


# English names the LDAB-built parser lacks, and "to the end of the book" (span() stops at the book's end)
ENGLISH = [(r'\bTimothy\b', 'Timotheus'), (r'\bRevelation\b', 'Apocalypsis'), (r'\bJude\b', 'Judas')]


def normalise(s):
    for a, b in ENGLISH:
        s = re.sub(a, b, s)
    return re.sub(r'(\d+:\d+[a-c]?)\s*[-–]\s*end\b', r'\1-999:999', s)


def cells(row):
    """Cells of one wikitable row: lines beginning '|' (attributes before a single '|' dropped)."""
    out = []
    for line in row.split('\n'):
        if not line.startswith('|') or line.startswith('|-') or line.startswith('|}'):
            continue
        for c in re.split(r'\|\|', line[1:]):
            m = re.match(r'(?i)\s*[a-z]+\s*=\s*("[^"]*"|\S+)(?:\s+[a-z]+\s*=\s*("[^"]*"|\S+))*\s*\|(?!\|)(.*)', c, re.S)
            out.append(m.group(3) if m else c)
    return out


def rows(text):
    return re.split(r'\n\|-[^\n]*', text)


def ga_contents(has_book):
    """-> {GA number: contents string}. has_book(str) says whether the parser finds a biblical book in a string;
    the contents cell is the first cell after the number that does."""
    res = {}
    t = open(os.path.join(WP, 'List_of_New_Testament_papyri.wiki'), encoding='utf-8').read()
    for row in rows(t):
        cs = cells(row)
        for i, c in enumerate(cs):
            m = re.search(r'\{\{Papyrus link\|(\d+[a-z]?)\}\}', c)
            if m:
                for x in cs[i + 1:i + 4]:
                    u = normalise(unwiki(x))
                    if has_book(u):
                        res['P' + m.group(1)] = u; break
                break
    t = open(os.path.join(WP, 'List_of_New_Testament_uncials.wiki'), encoding='utf-8').read()
    for row in rows(t):
        cs = cells(row)
        for i, c in enumerate(cs):
            u = unwiki(c)
            if re.fullmatch(r'0\d{1,3}', u):
                for x in cs[i + 1:i + 6]:
                    v = normalise(unwiki(x))
                    if has_book(v):
                        res[u] = v; break
                break
    return res


def ga_of(xml_text):
    """Gregory-Aland number of a DCLP record: Repertorium I NT number (a papyrus), else the CSNTM link."""
    m = re.search(r'Repertorium I\. Neues Testament (\d+[a-z]?)', xml_text)
    if m:
        return 'P' + m.group(1)
    m = re.search(r'csntm\.org/Manuscript/View/GA_([0-9A-Za-z]+)', xml_text)
    if m:
        g = m.group(1)
        return g[:-1] if g.endswith('p') else g
    return None
