#!/usr/bin/env python3
"""Cross-language charts for scriptura.wrootpress.com, computed from the census tables. No tokens.

    python3 -I studies/usus/scripts/site_charts.py

Rewrites the blocks between <!-- chart:NAME --> and <!-- /chart:NAME --> in site/index.html:
  authority  - share of citations introduced as authority (B1+B2), commentary against polemic,
               Greek (clean), Greek (PG, Kraken), Latin (PL), Syriac   [usus census *-genre.tsv]
  rabbinic   - the same share across the rabbinic genres                [usus-rabbinic-genre.tsv]
  loans      - the Greek names of the senses, per 100K words, in Greek (the PG volumes as read), Latin (works
               dated to 600), Syriac and Coptic                         [sensus census]
Palette (validated with the dataviz validator on parchment #F7F3EC, all checks pass):
  commentary #2A6CA3, polemic #B5792A.
"""
import csv, html, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
U = os.path.join(ROOT, 'studies', 'usus', 'census')
S = os.path.join(ROOT, 'studies', 'sensus', 'census')
SITE = os.path.join(ROOT, 'site', 'index.html')
BLUE, OCHRE, INK, MUTED, GRID, SURF = '#2A6CA3', '#B5792A', '#1A2128', '#54595E', '#E7E2D7', '#F7F3EC'
FONT = 'font-family="Inter, system-ui, sans-serif"'


def _pg_last():
    """highest PG volume in the usus PG table, so chart labels follow the Kraken run."""
    with open(os.path.join(U, 'usus-pg-works.tsv'), encoding='utf-8') as f:
        return max(int(r['vol'][:3]) for r in csv.DictReader(f, delimiter='\t'))


PG = f'PG 1–{_pg_last()}'


def tsv(path):
    return list(csv.DictReader(open(path, encoding='utf-8'), delimiter='\t'))


def auth(row):
    if 'authority_share' in row:
        return float(row['authority_share'])
    return float(row['B1_share']) + float(row['B2_share'])


def genre_share(f, g):
    return next(auth(r) for r in tsv(os.path.join(U, f)) if r['key'] == g)


def esc(s):
    return html.escape(s, quote=True)


# ---------------------------------------------------------------- authority: commentary vs polemic
def authority():
    rows = [('Greek', 'Perseus, First1KGreek', 'usus-genre.tsv'),
            ('Greek, Migne', f'{PG}, read by Kraken', 'usus-pg-genre.tsv'),
            ('Latin', 'Patrologia Latina', 'usus-latin-genre.tsv'),
            ('Syriac', 'Digital Syriac Corpus', 'usus-syriac-genre.tsv')]
    data = [(a, b, genre_share(f, 'commentary'), genre_share(f, 'polemic-dogmatic')) for a, b, f in rows]
    W, L, R, top, step = 760, 200, 730, 56, 52
    x = lambda v: L + v / 0.6 * (R - L)
    H = top + step * len(data) + 20
    o = [f'<svg viewBox="0 0 {W} {H}" width="100%" role="img" aria-labelledby="ch-auth-t" {FONT}>',
         '<title id="ch-auth-t">Share of citations introduced as authority: commentary against polemic, in four corpora</title>']
    # legend
    o.append(f'<circle cx="{L + 6}" cy="14" r="6" fill="{BLUE}"/><text x="{L + 18}" y="18" font-size="13" fill="{INK}">Commentary</text>')
    o.append(f'<circle cx="{L + 126}" cy="14" r="6" fill="{OCHRE}"/><text x="{L + 138}" y="18" font-size="13" fill="{INK}">Polemic and dogmatic</text>')
    for t in range(0, 61, 10):
        o.append(f'<line x1="{x(t / 100):.1f}" x2="{x(t / 100):.1f}" y1="{top - 14}" y2="{H - 22}" stroke="{GRID}" stroke-width="1"/>')
        o.append(f'<text x="{x(t / 100):.1f}" y="{H - 4}" font-size="12" fill="{MUTED}" text-anchor="middle">{t}%</text>')
    for i, (a, b, c, p) in enumerate(data):
        y = top + i * step + 8
        o.append(f'<text x="0" y="{y - 2}" font-size="15" font-weight="600" fill="{INK}">{esc(a)}</text>')
        o.append(f'<text x="0" y="{y + 15}" font-size="12" fill="{MUTED}">{esc(b)}</text>')
        o.append(f'<line x1="{x(c):.1f}" x2="{x(p):.1f}" y1="{y}" y2="{y}" stroke="#D6D0C2" stroke-width="2" stroke-linecap="round"/>')
        for v, col, name, anchor, dx in ((c, BLUE, 'commentary', 'end', -12), (p, OCHRE, 'polemic and dogmatic', 'start', 12)):
            o.append(f'<g><title>{esc(a)}, {name}: {v:.0%} of citations introduced as authority</title>'
                     f'<circle cx="{x(v):.1f}" cy="{y}" r="12" fill="transparent"/>'
                     f'<circle cx="{x(v):.1f}" cy="{y}" r="6" fill="{col}" stroke="{SURF}" stroke-width="2"/></g>')
            o.append(f'<text x="{x(v) + dx:.1f}" y="{y + 4}" font-size="13" fill="{INK}" text-anchor="{anchor}">{v:.0%}</text>')
    o.append('</svg>')
    tab = ['<details class="tv"><summary>Table</summary><table><thead><tr><th>Corpus</th><th class="r">Commentary</th>'
           '<th class="r">Polemic and dogmatic</th></tr></thead><tbody>']
    tab += [f'<tr><td>{esc(a)} ({esc(b)})</td><td class="r">{c:.0%}</td><td class="r">{p:.0%}</td></tr>' for a, b, c, p in data]
    tab.append('</tbody></table></details>')
    return '\n'.join(o + tab)


# ---------------------------------------------------------------- rabbinic gradient
def rabbinic():
    order = [('talmud', 'Talmud', 'Bavli, Yerushalmi'), ('commentary-halakhic', 'Halakhic midrash', 'Mekhilta, Sifra, Sifre'),
             ('law-code', 'Law codes', 'Mishnah, Tosefta'), ('commentary', 'Exegetical midrash', 'Bereshit Rabbah and others'),
             ('homily', 'Homiletic midrash', 'Vayikra Rabbah, Pesikta')]
    g = {r['key']: r for r in tsv(os.path.join(U, 'usus-rabbinic-genre.tsv'))}
    W, L, R, top, step, bh = 760, 200, 730, 8, 40, 20
    x = lambda v: L + v / 0.6 * (R - L)
    H = top + step * len(order) + 22
    o = [f'<svg viewBox="0 0 {W} {H}" width="100%" role="img" aria-labelledby="ch-rab-t" {FONT}>',
         '<title id="ch-rab-t">Share of citations introduced as authority across the rabbinic genres</title>']
    for t in range(0, 61, 10):
        o.append(f'<line x1="{x(t / 100):.1f}" x2="{x(t / 100):.1f}" y1="{top}" y2="{H - 22}" stroke="{GRID}" stroke-width="1"/>')
        o.append(f'<text x="{x(t / 100):.1f}" y="{H - 4}" font-size="12" fill="{MUTED}" text-anchor="middle">{t}%</text>')
    for i, (k, name, sub) in enumerate(order):
        v, y = auth(g[k]), top + i * step
        w = x(v) - L
        o.append(f'<text x="0" y="{y + 9}" font-size="14" font-weight="600" fill="{INK}">{esc(name)}</text>')
        o.append(f'<text x="0" y="{y + 24}" font-size="11.5" fill="{MUTED}">{esc(sub)}</text>')
        o.append(f'<g><title>{esc(name)}: {v:.0%} of {int(float(g[k]["words"])):,} words’ citations introduced as authority</title>'
                 f'<path d="M{L},{y + 4} h{w - 4:.1f} a4,4 0 0 1 4,4 v{bh - 8} a4,4 0 0 1 -4,4 h-{w - 4:.1f} z" fill="#2C3E4A"/></g>')
        o.append(f'<text x="{x(v) + 8:.1f}" y="{y + 19}" font-size="13" fill="{INK}">{v:.0%}</text>')
    o.append('</svg>')
    tab = ['<details class="tv"><summary>Table</summary><table><thead><tr><th>Genre</th><th class="r">Words</th>'
           '<th class="r">Citations per 1,000 words</th><th class="r">Introduced as authority</th><th class="r">No formula</th></tr></thead><tbody>']
    tab += [f'<tr><td>{esc(n)}</td><td class="r">{int(float(g[k]["words"])):,}</td><td class="r">{float(g[k]["cites_per_1k"]):.1f}</td>'
            f'<td class="r">{auth(g[k]):.0%}</td><td class="r">{float(g[k]["B0_share"]):.0%}</td></tr>' for k, n, _ in order]
    tab.append('</tbody></table></details>')
    return '\n'.join(o + tab)


# ---------------------------------------------------------------- which Greek names crossed over
def loans():
    # Greek: PG 1-86 as read by Kraken (gr-terms.tsv, pg-* and origen-* columns). Migne runs roughly by date and PG 86
    # ends near 600, the cut used for the Latin; later volumes reach the fifteenth century.
    gr = list(csv.reader(open(os.path.join(S, 'gr-terms.tsv'), encoding='utf-8'), delimiter='\t'))
    cols = [i for i, c in enumerate(gr[0]) if c.startswith('origen-') or (c.startswith('pg-') and int(c[3:6]) <= 86)]
    gw = sum(int(gr[1][i]) for i in cols)
    gn = {r[0]: sum(int(r[i] or 0) for i in cols) for r in gr[2:]}
    # Latin: works dated to the 6th century or before (terms-by-century.tsv)
    lw, ln = {}, {}
    for r in tsv(os.path.join(S, 'terms-by-century.tsv')):
        if r['century'].isdigit() and int(r['century']) <= 6:
            lw[r['century']] = int(r['words']); ln[r['term']] = ln.get(r['term'], 0) + int(r['n'])
    lw = sum(lw.values())
    # Syriac and Coptic: per-work term tables
    def total(f, col):
        rs = tsv(os.path.join(S, f)); return sum(int(r[col]) for r in rs), sum(int(r['words']) for r in rs)
    sy = lambda c: total('syriac-terms.tsv', c)
    co = lambda c: total('coptic-terms.tsv', c)
    syw = sy('words')[1]
    cow = co('words')[1]
    SYZERO = (0, syw)    # searched in every spelling, 0 hits (sensus section 15); not a column of the table
    terms = [
        ('allēgoria', 'allegory', gn['αλληγορ-'], sum(ln.get(t, 0) for t in ('allegoria', 'allegorice', 'allegoricus', 'allegorizare')),
         SYZERO, co('ⲁⲗⲗⲏⲅⲟⲣⲓⲁ allegory (loan) [A core]')),
        ('tropologia', 'tropology', gn['τροπολογ-'], sum(ln.get(t, 0) for t in ('tropologia', 'tropologice', 'tropologicus')),
         SYZERO, co('ⲧⲣⲟⲡⲟⲗⲟⲅⲓⲁ tropology (loan) [S core]')),
        ('anagōgē', 'anagogy', gn['αναγωγ-'], sum(ln.get(t, 0) for t in ('anagoge', 'anagogice', 'anagogicus')),
         SYZERO, co('ⲁⲛⲁⲅⲱⲅⲏ anagogy (loan) [S core]')),
        ('historia', 'history', gn['ιστορια'], ln.get('historia', 0), SYZERO, co('ⲓⲥⲧⲟⲣⲓⲁ history (loan) [L core]')),
        ('theōria', 'contemplation', gn['θεωρια'], sum(ln.get(t, 0) for t in ('theoria', 'theorice')),
         sy('ܬܐܘܪܝܐ theoria (loan) [S core]'), co('ⲑⲉⲱⲣⲓⲁ contemplation [S core]')),
        ('typos', 'type', gn['τυποσ'] + gn['τυπικωσ/τυπικοσ'], sum(ln.get(t, 0) for t in ('typus', 'typice', 'typicus')),
         sy('ܛܘܦܣܐ type (loan) [A core]'), co('ⲧⲩⲡⲟⲥ type [A core]')),
    ]
    langs = [('Greek', 'PG 1–86', gw), ('Latin', 'works to 600', lw), ('Syriac', 'to the 13th c.', syw), ('Coptic', 'Sahidic, open texts', cow)]
    cells = [[(g, gw), (l, lw), s, c] for _, _, g, l, s, c in terms]
    rate = lambda n, w: n / w * 1e5
    mx = max(rate(*c) for row in cells for c in row)
    W, L, cw, top, step = 760, 170, 140, 52, 50
    H = top + step * len(terms) + 4
    cx = lambda j: L + cw * j + cw / 2
    o = [f'<svg viewBox="0 0 {W} {H}" width="100%" role="img" aria-labelledby="ch-loan-t" {FONT}>',
         '<title id="ch-loan-t">The Greek names of the senses, per 100,000 words, in Greek, Latin, Syriac and Coptic</title>']
    for j, (a, b, _) in enumerate(langs):
        o.append(f'<text x="{cx(j):.1f}" y="16" font-size="14" font-weight="600" fill="{INK}" text-anchor="middle">{a}</text>')
        o.append(f'<text x="{cx(j):.1f}" y="32" font-size="11.5" fill="{MUTED}" text-anchor="middle">{b}</text>')
    for i, (gk, en, *_r) in enumerate(terms):
        y = top + i * step + 16
        o.append(f'<line x1="0" x2="{W}" y1="{y + 25}" y2="{y + 25}" stroke="{GRID}" stroke-width="1"/>')
        o.append(f'<text x="0" y="{y - 1}" font-size="16" font-style="italic" fill="{INK}" font-family="EB Garamond, Georgia, serif">{gk}</text>')
        o.append(f'<text x="0" y="{y + 15}" font-size="11.5" fill="{MUTED}">{en}</text>')
        for j, (n, w) in enumerate(cells[i]):
            v, xx = rate(n, w), cx(j)
            tip = f'{gk} in {langs[j][0]}: {n:,} hits, {v:.1f} per 100,000 words'
            if n == 0:
                o.append(f'<g><title>{esc(tip)}</title><circle cx="{xx - 22:.1f}" cy="{y}" r="5" fill="none" stroke="#B9B2A3" stroke-width="1.5"/></g>')
                o.append(f'<text x="{xx - 10:.1f}" y="{y + 4}" font-size="13" fill="{MUTED}">none</text>')
            else:
                r = max(3.5, 18 * (v / mx) ** 0.5)
                o.append(f'<g><title>{esc(tip)}</title><circle cx="{xx - 22:.1f}" cy="{y}" r="{max(r, 12):.1f}" fill="transparent"/>'
                         f'<circle cx="{xx - 22:.1f}" cy="{y}" r="{r:.1f}" fill="{BLUE}" stroke="{SURF}" stroke-width="2"/></g>')
                o.append(f'<text x="{xx + 2:.1f}" y="{y + 4}" font-size="13" fill="{INK}">{v:.1f}</text>')
    o.append('</svg>')
    tab = ['<details class="tv"><summary>Table</summary><table><thead><tr><th>Word</th>'
           + ''.join(f'<th class="r">{a}</th>' for a, _, _ in langs) + '</tr></thead><tbody>']
    for (gk, en, *_r), row in zip(terms, cells):
        tab.append(f'<tr><td><em>{gk}</em> ({en})</td>' + ''.join(f'<td class="r">{rate(n, w):.1f} <span class="note">({n:,})</span></td>' for n, w in row) + '</tr>')
    tab.append(f'</tbody></table><p class="note">Hits per 100,000 words (raw count in brackets). Words: Greek {gw:,}; Latin {lw:,}; '
               f'Syriac {syw:,}; Coptic {cow:,}.</p></details>')
    return '\n'.join(o + tab)


# ---------------------------------------------------------------- Greek works: quoting against naming the senses
MAP_LABELS = {  # (source, match) -> label, anchor
    ('clean', 'Oratio II contra Arianos'): ('Athanasius, Orations against the Arians', 'below'),
    ('clean', 'Commentarii In Evangelium Joannis'): ('Origen, on John', 'above'),
    ('clean', 'Contra Celsum'): ('Origen, Against Celsus', 'right'),
    ('clean', 'Dialogus cum Tryphone'): ('Justin, Dialogue with Trypho', 'below'),
    ('clean', 'Stromata'): ('Clement, Stromata', 'right'),
    ('pg', 'coelesti hierarchia'): ('Ps.-Dionysius, Celestial Hierarchy', 'right'),
    ('pg', 'eccles hierarch'): ('Ecclesiastical Hierarchy', 'right'),
    ('pg', 'decretis nicaenje synodi'): ('Athanasius, De decretis', 'above'),
}


def greekmap():
    pts = []
    for r in tsv(os.path.join(U, 'usus-works.tsv')):
        if int(r['words']) >= 5000:
            pts.append(('clean', r['author'] + ', ' + r['work'], r['work'], r['genre'], float(r['cites_per_1k']), float(r['C1_per_1k']), int(r['words'])))
    for r in tsv(os.path.join(U, 'usus-pg-works.tsv')):
        if r['work'] in ('coelesti hierarchia', 'eccles hierarch', 'divinis nominibus', 'decretis nicaenje synodi'):
            pts.append(('pg', f'PG {int(r["vol"])}, {r["work"]} (Kraken)', r['work'], r['genre'], float(r['cites_per_1k']), float(r['C1_per_1k']), int(r['words'])))
    W, L, R, T, B = 760, 52, 740, 40, 384
    XM, YM = 25, 4.2
    x = lambda v: L + min(v, XM) / XM * (R - L)
    y = lambda v: B - min(v, YM) / YM * (B - T)
    H = B + 44
    o = [f'<svg viewBox="0 0 {W} {H}" width="100%" role="img" aria-labelledby="ch-map-t" {FONT}>',
         '<title id="ch-map-t">Greek Christian works: citations of Scripture per 1,000 words against sense terms per 1,000 words</title>']
    for t in range(0, 26, 5):
        o.append(f'<line x1="{x(t):.1f}" x2="{x(t):.1f}" y1="{T}" y2="{B}" stroke="{GRID}" stroke-width="1"/>')
        o.append(f'<text x="{x(t):.1f}" y="{B + 17}" font-size="12" fill="{MUTED}" text-anchor="middle">{t}</text>')
    for t in range(0, 5):
        o.append(f'<line x1="{L}" x2="{R}" y1="{y(t):.1f}" y2="{y(t):.1f}" stroke="{GRID}" stroke-width="1"/>')
        o.append(f'<text x="{L - 8}" y="{y(t) + 4:.1f}" font-size="12" fill="{MUTED}" text-anchor="end">{t}</text>')
    o.append(f'<text x="{(L + R) / 2}" y="{B + 38}" font-size="12.5" fill="{MUTED}" text-anchor="middle">Quotations of Scripture per 1,000 words</text>')
    o.append(f'<text x="14" y="{(T + B) / 2}" font-size="12.5" fill="{MUTED}" text-anchor="middle" transform="rotate(-90 14 {(T + B) / 2})">Sense terms per 1,000 words</text>')
    o.append(f'<text x="{x(12):.1f}" y="{y(3.3):.1f}" font-size="12.5" font-style="italic" fill="{MUTED}">Up and left: talks about how to read, barely quotes</text>')
    o.append(f'<text x="{x(12):.1f}" y="{y(3.3) + 17:.1f}" font-size="12.5" font-style="italic" fill="{MUTED}">Down and right: argues from Scripture, names no sense</text>')
    col = {'commentary': BLUE, 'polemic-dogmatic': OCHRE}
    for src, name, wk, g, cx, cy, n in sorted(pts, key=lambda p: p[3] in col):
        c = col.get(g, '#A39D90')
        tip = f'{name}: {cx:.1f} quotations, {cy:.2f} sense terms per 1,000 words ({n:,} words; genre {g})'
        mark = (f'<circle cx="{x(cx):.1f}" cy="{y(cy):.1f}" r="4.5" fill="{SURF}" stroke="{c}" stroke-width="2"/>' if src == 'pg' else
                f'<circle cx="{x(cx):.1f}" cy="{y(cy):.1f}" r="4.5" fill="{c}" stroke="{SURF}" stroke-width="1.5"/>')
        o.append(f'<g><title>{esc(tip)}</title><circle cx="{x(cx):.1f}" cy="{y(cy):.1f}" r="9" fill="transparent"/>{mark}</g>')
    for (src, m), (lab, pos) in MAP_LABELS.items():
        p = next((p for p in pts if p[0] == src and p[2] == m), None)
        if not p:
            continue
        px, py = x(p[4]), y(p[5])
        dx, dy, anc = {'right': (9, 4, 'start'), 'above': (0, -10, 'middle'), 'below': (0, 18, 'middle')}[pos]
        o.append(f'<text x="{px + dx:.1f}" y="{py + dy:.1f}" font-size="12" fill="{INK}" text-anchor="{anc}">{esc(lab)}</text>')
    # legend
    lx = L + 8
    for i, (lab, c, hollow) in enumerate((('Commentary', BLUE, 0), ('Polemic and dogmatic', OCHRE, 0), ('Other genres', '#A39D90', 0),
                                          ('Read from Migne by Kraken', MUTED, 1))):
        xx = lx + [0, 110, 270, 380][i]
        o.append(f'<circle cx="{xx}" cy="10" r="4.5" fill="{SURF if hollow else c}" stroke="{c if hollow else SURF}" stroke-width="{2 if hollow else 1.5}"/>'
                 f'<text x="{xx + 10}" y="14" font-size="12" fill="{INK}">{lab}</text>')
    o.append('</svg>')
    tab = ['<details class="tv"><summary>Table</summary><table><thead><tr><th>Work</th><th>Genre</th><th class="r">Words</th>'
           '<th class="r">Quotations /1k</th><th class="r">Sense terms /1k</th></tr></thead><tbody>']
    tab += [f'<tr><td>{esc(name)}</td><td>{g}</td><td class="r">{n:,}</td><td class="r">{cx:.1f}</td><td class="r">{cy:.2f}</td></tr>'
            for src, name, wk, g, cx, cy, n in sorted(pts, key=lambda p: -p[5])]
    tab.append('</tbody></table></details>')
    return '\n'.join(o + tab)


# ---------------------------------------------------------------- Latin: the senses named, century by century
FAMS = [('L', 'Letter', 'historialiter, ad litteram, litteralis'), ('A', 'Allegory', 'allegoria, mystice, typice, figuraliter'),
        ('T', 'Tropology', 'tropologia, moraliter'), ('N', 'Anagogy', 'anagoge, anagogice'),
        ('S', 'Spiritual', 'spiritualiter, spiritualis intelligentia')]


def centuries():
    W_, F = {}, {}
    for r in tsv(os.path.join(S, 'terms-by-century.tsv')):
        if r['grade'] != 'core' or not r['century'].isdigit():
            continue
        c = int(r['century'])
        if 3 <= c <= 13:
            W_[c] = int(r['words']); F.setdefault(c, {}); F[c][r['family']] = F[c].get(r['family'], 0) + int(r['n'])
    cs = sorted(W_)
    rate = {f: [F[c].get(f, 0) / W_[c] * 1e6 for c in cs] for f, _, _ in FAMS}
    mx = 400
    W, L, R, rh, gap = 760, 250, 740, 62, 14
    H = len(FAMS) * (rh + gap) + 30
    x = lambda i: L + i / (len(cs) - 1) * (R - L)
    o = [f'<svg viewBox="0 0 {W} {H}" width="100%" role="img" aria-labelledby="ch-cent-t" {FONT}>',
         '<title id="ch-cent-t">The senses of Scripture named in the Patrologia Latina, per million words, by century, 3rd to 13th</title>']
    for k, (f, name, ex) in enumerate(FAMS):
        top = k * (rh + gap) + 4
        base = top + rh
        yv = lambda v: base - v / mx * rh
        o.append(f'<text x="0" y="{top + 26}" font-size="14" font-weight="600" fill="{INK}">{name}</text>')
        o.append(f'<text x="0" y="{top + 42}" font-size="11" fill="{MUTED}">{esc(ex)}</text>')
        o.append(f'<line x1="{L}" x2="{R}" y1="{base}" y2="{base}" stroke="#D6D0C2" stroke-width="1"/>')
        o.append(f'<line x1="{L}" x2="{R}" y1="{yv(200):.1f}" y2="{yv(200):.1f}" stroke="{GRID}" stroke-width="1"/>')
        if k == 0:
            o.append(f'<text x="{R + 4}" y="{yv(200) + 4:.1f}" font-size="10.5" fill="{MUTED}">200</text>')
        pts = ' '.join(f'{x(i):.1f},{yv(v):.1f}' for i, v in enumerate(rate[f]))
        o.append(f'<polygon points="{L},{base} {pts} {R},{base}" fill="{BLUE}" fill-opacity="0.10"/>')
        o.append(f'<polyline points="{pts}" fill="none" stroke="{BLUE}" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"/>')
        pk = max(range(len(cs)), key=lambda i: rate[f][i])
        for i, v in enumerate(rate[f]):
            o.append(f'<g><title>{name}, {cs[i]}{'rd' if cs[i] == 3 else 'th'} century: {v:.0f} per million words ({W_[cs[i]] / 1e6:.1f}M words)</title>'
                     f'<rect x="{x(i) - 14:.1f}" y="{top}" width="28" height="{rh}" fill="transparent"/></g>')
        o.append(f'<circle cx="{x(pk):.1f}" cy="{yv(rate[f][pk]):.1f}" r="4" fill="{BLUE}" stroke="{SURF}" stroke-width="2"/>')
        o.append(f'<text x="{x(pk) + 8:.1f}" y="{yv(rate[f][pk]) + 4:.1f}" font-size="12" fill="{INK}">{rate[f][pk]:.0f}</text>')
    yb = len(FAMS) * (rh + gap) + 14
    for i, c in enumerate(cs):
        o.append(f'<text x="{x(i):.1f}" y="{yb}" font-size="12" fill="{MUTED}" text-anchor="middle">{c}{"rd" if c == 3 else "th"}</text>')
    o.append('</svg>')
    tab = ['<details class="tv"><summary>Table</summary><table><thead><tr><th>Century</th><th class="r">Words</th>'
           + ''.join(f'<th class="r">{n}</th>' for _, n, _ in FAMS) + '</tr></thead><tbody>']
    tab += [f'<tr><td>{c}{"rd" if c == 3 else "th"}</td><td class="r">{W_[c] / 1e6:.1f}M</td>' + ''.join(f'<td class="r">{rate[f][i]:.0f}</td>' for f, _, _ in FAMS) + '</tr>'
            for i, c in enumerate(cs)]
    tab.append('</tbody></table><p class="note">Core terms per million words of works dated to each century.</p></details>')
    return '\n'.join(o + tab)


# ---------------------------------------------------------------- the most-quoted verses, five languages
GLOSS = {
    'Matt 28:19': 'baptizing them in the name of the Father…',
    'John 1:1': 'In the beginning was the Word', 'John 1:3': 'All things were made through him',
    'John 1:14': 'The Word became flesh', 'Phil 2:6': 'who, being in the form of God',
    '1Cor 2:9': 'Eye has not seen, nor ear heard', 'Gen 49:10': 'The sceptre shall not depart from Judah',
    'Matt 5:45': 'his sun rises on the evil and the good', '1Cor 9:27': 'I discipline my body',
    'Eph 3:18': 'the breadth and length and height and depth', 'Matt 10:42': 'a cup of cold water',
    'Heb 10:31': 'a fearful thing, the hands of the living God',
    'Eph 6:24': '…all who love our Lord Jesus Christ (formula)',
    '1Pet 4:11': 'to whom be glory and dominion for ever (doxology)',
    '2Thess 2:16': 'our Lord Jesus Christ himself (formula)',
    'Ps 51:13': 'Take not thy holy spirit from me (Eng. 51:11)',
    'Deut 13:18': 'Let nothing banned cling to your hand (Eng. 13:17)',
    'Exod 20:13': 'You shall not murder… (four commandments)',
    'Gen 9:6': 'Whoever sheds the blood of man', 'Exod 20:3': 'You shall have no other gods',
    'Exod 23:19': 'Do not boil a kid in its mother’s milk', 'Deut 19:19': 'Do to him as he meant to do to his brother',
    'Lev 16:30': 'On this day atonement shall be made for you', 'Prov 3:18': 'She is a tree of life to those who hold her',
}
NT = {'Matt', 'Mark', 'Luke', 'John', 'Acts', 'Rom', '1Cor', '2Cor', 'Gal', 'Eph', 'Phil', 'Col', '1Thess', '2Thess', '1Tim', '2Tim',
      'Titus', 'Phlm', 'Heb', 'Jas', '1Pet', '2Pet', '1John', '2John', '3John', 'Jude', 'Rev'}


def verses():
    LANGS = ['Greek', 'Latin', 'Syriac', 'Coptic', 'Hebrew']
    SUB = {'Greek': 'PG, to 600', 'Latin': 'PL, to 600', 'Syriac': 'DSC', 'Coptic': 'open texts', 'Hebrew': 'rabbinic'}
    d, nw = {l: {} for l in LANGS}, {}
    for r in tsv(os.path.join(U, 'verses-xlang.tsv')):
        d[r['language']][r['verse']] = int(r['works_citing']); nw[r['language']] = int(r['works_in_corpus'])
    pick, heb = [], []
    for l in LANGS:
        top = [v for v, n in sorted(d[l].items(), key=lambda x: -x[1]) if l != 'Coptic' or n >= 3][:6]
        for v in top:
            if l == 'Hebrew' and v not in pick: heb.append(v)
            elif v not in pick: pick.append(v)
    share = lambda l, v: d[l].get(v, 0) / nw[l]
    reach = lambda v: sum(share(l, v) >= 0.01 for l in LANGS[:4])
    pick.sort(key=lambda v: (-reach(v), -(share('Greek', v) + share('Latin', v))))
    heb = [v for v in heb if v not in pick]
    rows = [('h', 'Quoted in three or more Christian languages')] + [('v', v) for v in pick if reach(v) >= 3] + \
           [('h', 'Quoted mainly in one or two')] + [('v', v) for v in pick if reach(v) < 3] + \
           [('h', 'The rabbis’ most-quoted verses')] + [('v', v) for v in heb]
    mx = max(share(l, v) for l in LANGS for _, v in rows if _ == 'v')
    W, L, cw, step, hstep = 760, 320, 88, 34, 34
    cx = lambda j: L + cw * j + cw / 2 - 10
    H = 48 + sum(hstep if t == 'h' else step for t, _ in rows) + 6
    o = [f'<svg viewBox="0 0 {W} {H}" width="100%" role="img" aria-labelledby="ch-vs-t" {FONT}>',
         '<title id="ch-vs-t">The most-quoted verses in five languages: share of each corpus’s works that quote the verse</title>']
    for j, l in enumerate(LANGS):
        o.append(f'<text x="{cx(j):.1f}" y="15" font-size="14" font-weight="600" fill="{INK}" text-anchor="middle">{l}</text>')
        o.append(f'<text x="{cx(j):.1f}" y="31" font-size="11" fill="{MUTED}" text-anchor="middle">{nw[l]:,} works</text>')
    y = 48
    for t, v in rows:
        if t == 'h':
            o.append(f'<text x="0" y="{y + 22}" font-size="11.5" letter-spacing="1" fill="{MUTED}">{esc(v.upper())}</text>')
            o.append(f'<line x1="0" x2="{W}" y1="{y + 29}" y2="{y + 29}" stroke="#D6D0C2" stroke-width="1"/>')
            y += hstep; continue
        yy = y + step / 2 + 2
        ref = re.sub(r'^([1-3])(?=[A-Z])', r'\1 ', v)
        o.append(f'<text x="0" y="{yy - 3}" font-size="13.5" font-weight="600" fill="{INK}">{esc(ref)}</text>')
        o.append(f'<text x="0" y="{yy + 11}" font-size="11" fill="{MUTED}">{esc(GLOSS.get(v, ""))}</text>')
        b = v.split()[0]
        for j, l in enumerate(LANGS):
            n, sh = d[l].get(v, 0), share(l, v)
            if l == 'Hebrew' and b in NT:
                o.append(f'<text x="{cx(j):.1f}" y="{yy + 4}" font-size="12" fill="#B9B2A3" text-anchor="middle">–</text>'); continue
            tip = f'{ref} in {l}: {n} of {nw[l]:,} works ({sh:.1%})'
            if n == 0:
                o.append(f'<g><title>{esc(tip)}</title><circle cx="{cx(j):.1f}" cy="{yy}" r="2.5" fill="#CFC8B9"/></g>'); continue
            r = max(2.5, 13 * (sh / mx) ** 0.5)
            o.append(f'<g><title>{esc(tip)}</title><circle cx="{cx(j):.1f}" cy="{yy}" r="13" fill="transparent"/>'
                     f'<circle cx="{cx(j):.1f}" cy="{yy}" r="{r:.1f}" fill="{BLUE}" stroke="{SURF}" stroke-width="1.5"/></g>')
            if sh >= 0.01:
                o.append(f'<text x="{cx(j) + 17:.1f}" y="{yy + 4}" font-size="11.5" fill="{INK}">{sh * 100:.0f}%</text>')
        o.append(f'<line x1="0" x2="{W}" y1="{y + step}" y2="{y + step}" stroke="{GRID}" stroke-width="1"/>')
        y += step
    o.append('</svg>')
    tab = ['<details class="tv"><summary>Table</summary><table><thead><tr><th>Verse</th>'
           + ''.join(f'<th class="r">{l}</th>' for l in LANGS) + '</tr></thead><tbody>']
    for t, v in rows:
        if t == 'v':
            tab.append(f'<tr><td>{esc(v)}</td>' + ''.join(f'<td class="r">{d[l].get(v, 0)} <span class="note">({share(l, v):.1%})</span></td>' for l in LANGS) + '</tr>')
    tab.append('</tbody></table><p class="note">Works quoting the verse (share of the corpus’s works of 1,000+ words).</p></details>')
    return '\n'.join(o + tab)


def main():
    page = open(SITE, encoding='utf-8').read()
    for name, fn in (('authority', authority), ('rabbinic', rabbinic), ('loans', loans), ('greekmap', greekmap), ('centuries', centuries), ('verses', verses)):
        rx = re.compile(rf'(<!-- chart:{name} -->).*?(<!-- /chart:{name} -->)', re.S)
        if not rx.search(page):
            raise SystemExit(f'marker chart:{name} missing from {SITE}')
        block = fn()
        page = rx.sub(lambda m: m.group(1) + '\n' + block + '\n' + m.group(2), page)
    open(SITE, 'w', encoding='utf-8').write(page)
    print('charts written:', SITE)


if __name__ == '__main__':
    main()
