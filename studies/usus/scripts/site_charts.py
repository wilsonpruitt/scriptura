#!/usr/bin/env python3
"""Cross-language charts for scriptura.wrootpress.com, computed from the census tables. No tokens.

    python3 -I studies/usus/scripts/site_charts.py

Rewrites the blocks between <!-- chart:NAME --> and <!-- /chart:NAME --> in site/index.html:
  authority  - share of citations introduced as authority (B1+B2), commentary against polemic,
               Greek (clean), Greek (PG, Kraken), Latin (PL), Syriac   [usus census *-genre.tsv]
  rabbinic   - the same share across the rabbinic genres                [usus-rabbinic-genre.tsv]
  loans      - the Greek names of the senses, per 100K words, in Greek (PG 1-25 as read), Latin (works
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
            ('Greek, Migne', 'PG 1–25, read by Kraken', 'usus-pg-genre.tsv'),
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
    # Greek: the PG volumes as read by Kraken (gr-terms.tsv, pg-* and origen-* columns)
    gr = list(csv.reader(open(os.path.join(S, 'gr-terms.tsv'), encoding='utf-8'), delimiter='\t'))
    cols = [i for i, c in enumerate(gr[0]) if c.startswith(('pg-', 'origen-'))]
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
    langs = [('Greek', 'PG 1–25', gw), ('Latin', 'works to 600', lw), ('Syriac', 'to the 13th c.', syw), ('Coptic', 'Sahidic, open texts', cow)]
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


def main():
    page = open(SITE, encoding='utf-8').read()
    for name, fn in (('authority', authority), ('rabbinic', rabbinic), ('loans', loans)):
        rx = re.compile(rf'(<!-- chart:{name} -->).*?(<!-- /chart:{name} -->)', re.S)
        if not rx.search(page):
            raise SystemExit(f'marker chart:{name} missing from {SITE}')
        block = fn()
        page = rx.sub(lambda m: m.group(1) + '\n' + block + '\n' + m.group(2), page)
    open(SITE, 'w', encoding='utf-8').write(page)
    print('charts written:', SITE)


if __name__ == '__main__':
    main()
