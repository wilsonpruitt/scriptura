#!/usr/bin/env python3
"""site/greek.html from census/pg-ages.json, in the landing page's head and styles.

    python3 -I studies/sensus/scripts/site_greek.py && python3 -I studies/sensus/scripts/site_greek_page.py
"""
import html, json, os, re

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(os.path.dirname(os.path.dirname(HERE)), 'site')
D = json.load(open(os.path.join(HERE, 'census', 'pg-ages.json'), encoding='utf-8'))
assert D['formulas'] == 15, 'the fifteen passages were read by hand; reread them before changing the prose'

NAMES = {'Matt': 'Matthew', 'Rom': 'Romans', 'Col': 'Colossians', 'Eph': 'Ephesians', '1Cor': '1 Corinthians',
         'Phil': 'Philippians', 'Titus': 'Titus', 'John': 'John', 'Gen': 'Genesis', 'Luke': 'Luke'}


def ref(v):
    b, c, n = v.split(':')[1].split('.')
    return f'{NAMES.get(b, b)} {c}:{n}'


index = open(os.path.join(SITE, 'index.html'), encoding='utf-8').read()
head = index[:index.index('<body>')]
title = 'Scriptura — what the Greek Fathers quoted'
desc = ('The Bible in Migne’s Patrologia Graeca: which verses each age quoted most, how rarely Greek writers set the '
        'senses of Scripture side by side, and how de Lubac’s Greek citations hold up.')
head = re.sub(r'<title>.*?</title>', f'<title>{title}</title>', head)
for prop in ('name="description"', 'property="og:title"', 'property="og:description"', 'property="og:url"'):
    value = {'name="description"': desc, 'property="og:title"': title, 'property="og:description"': desc,
             'property="og:url"': 'https://scriptura.wrootpress.com/greek'}[prop]
    head, n = re.subn(rf'<meta {prop} content="[^"]*">', f'<meta {prop} content="{html.escape(value)}">', head)
    assert n == 1, prop

ages = []
for a in D['canon']:
    items = ''.join(f'\n      <li><span class="ct">{n}</span><span class="ref">{ref(v)}</span><span class="la" lang="grc">{html.escape(t)}</span></li>'
                    for v, n, t in a['top'])
    ages.append(f'    <div class="age"><h3>{a["label"]}</h3><div class="n">{a["works"]:,} works · PG {a["volumes"][0]}–{a["volumes"][1]}</div><ol>{items}\n    </ol></div>')

S = D['senses']
keys = [a['age'] for a in D['canon']]
rows = []
for label, terms in (('allegory (<i lang="grc">ἀλληγορία</i>)', ['αλληγορ-']), ('tropology (<i lang="grc">τροπολογία</i>)', ['τροπολογ-']),
                     ('anagogy (<i lang="grc">ἀναγωγή</i>)', ['αναγωγ-']), ('contemplation (<i lang="grc">θεωρία</i>)', ['θεωρια']),
                     ('the letter or history (<i lang="grc">ἱστορία</i>)', ['ιστορια'])):
    cells = ''.join(f'<td class="r">{1e6 * sum(S[k]["terms"].get(t, 0) for t in terms) / S[k]["words"]:.0f}</td>' for k in keys)
    rows.append(f'      <tr><td>{label}</td>{cells}</tr>')
heads = ''.join(f'<th class="r">{a["label"]}</th>' for a in D['canon'])
words = ''.join(f'<td class="r">{S[k]["words"] / 1e6:.1f}M</td>' for k in keys)

body = f'''<body>
<header class="top"><div class="wrap"><a href="https://wrootpress.com"><img src="/wordmark.svg" alt="Wroot Press" width="136" height="34"></a><span>Preliminary findings</span></div></header>
<main class="wrap">

<div class="hero">
  <p class="eyebrow">Scriptura · <a href="/">The Latin Fathers</a> · The Greek Fathers</p>
  <h1>What the Greek Fathers quoted</h1>
  <p class="sub">The same questions put to Migne’s <span style="font-style:normal">Patrologia Graeca</span>, {D['volumes_read']} volumes and {D['words'] / 1e6:.1f} million words of Greek read from page scans by machine.</p>
  <div class="stats">
    <div><span class="big">18,196</span>of 35,728 verses of the Greek Bible quoted word for word outside their own commentaries</div>
    <div><span class="big">{D['formulas']}</span>places where a writer names three or more senses of Scripture within a few lines; the Latin has 269</div>
    <div><span class="big">43</span>of de Lubac’s Greek references that could be tested and hold on the Greek, out of 57</div>
  </div>
</div>

<section>
  <p class="eyebrow">1 · The working canon</p>
  <h2>Each age leaned on different verses</h2>
  <p class="lead">Count the distinct works that quote each verse of the Greek Bible, word for word, six words or more.</p>
  <div class="ages">
{chr(10).join(ages)}
  </div>
  <p>The baptismal words of Matthew 28:19 lead every age: they were prayed and argued over as much as studied. To 600 the list reads much like the Latin one: the prologue of John, the self-emptying of Philippians 2, “I and the Father are one,” “let us make man.” After 600 Titus 2:13, “our great God and Saviour,” climbs to second place. From 1000 John 15:26, the Spirit “who proceeds from the Father,” enters the list: it is the verse at the centre of the quarrel with the Latins over the <em>filioque</em>.</p>
  <div class="card note">Migne’s Greek authors carry no dates in our files, so an “age” here is a run of his volumes, which follow the order of time only roughly; spurious and late works sit among early ones. A commentary does not count for the book it comments on. New Testament quotations are matched against the Byzantine text these writers mostly read (Robinson–Pierpont) as well as the modern SBL text. These are quotations found by matching, not citations printed by editors as in the Latin lists, so the two sets of numbers are not comparable. The verses and every place they are quoted can be read in <a href="https://textus.wrootpress.com/greek">the cited Bible in Greek</a>.</div>
</section>

<section>
  <p class="eyebrow">2 · The four senses</p>
  <h2>Greek writers rarely set the senses side by side</h2>
  <p class="lead">The names of the senses are Greek words. Yet a search of the whole <span style="font-style:normal">Patrologia Graeca</span> for places naming three or more of them together, by the rule used on the Latin, finds {D['formulas']}. The Latin search finds 269, in about two and a half times as much text.</p>
  <p>All {D['formulas']} are few enough to read. Thirteen concern the reading of Scripture; the other two concern pagan myth. Nine set out how Scripture is to be read, and two of those lay the senses side by side as a scheme.</p>
  <table>
    <thead><tr><th>The nine, in Migne’s order</th><th>PG</th></tr></thead>
    <tbody>
      <tr><td>Origen, on Matthew: the history is kept while one rises to the spiritual</td><td>13</td></tr>
      <tr><td>Origen, on John: Moses saw “the anagogical allegories of the histories”</td><td>14</td></tr>
      <tr><td>Maximus’ scholia on Dionysius: anagogy and allegory must be applied</td><td>4</td></tr>
      <tr><td>Origen, <em>Against Celsus</em>: a defence of allegory in Scripture</td><td>11</td></tr>
      <tr><td>Gregory of Nyssa, <em>Life of Moses</em>: turn to the higher sense where the history offends</td><td>44</td></tr>
      <tr><td>Gregory of Nyssa, on the Song of Songs: call it anagogy, tropology or allegory, the name does not matter</td><td>44</td></tr>
      <tr><td>A sermon on the bronze serpent, under Chrysostom’s name: flee forced allegories</td><td>61</td></tr>
      <tr><td><strong>Andreas of Caesarea</strong>, on the Apocalypse: history, tropology and anagogy, as body, soul and spirit</td><td>106</td></tr>
      <tr><td><strong>Euthymius Zigabenus</strong>, on the Psalms: history, prophecy, allegory and moral teaching</td><td>128</td></tr>
    </tbody>
  </table>
  <h3>The words themselves, age by age</h3>
  <table>
    <thead><tr><th>per million words</th>{heads}</tr></thead>
    <tbody>
{chr(10).join(rows)}
      <tr><td class="note">words of Greek</td>{words}</tr>
    </tbody>
  </table>
  <p>Allegory fades: it is about a quarter as frequent after 1000 as before 600, and tropology all but goes. Anagogy holds steady and after 600 is commoner than allegory, where in Latin it is barely named at all. <em>Theōria</em> and history are far the commonest of these words, but both often mean something else: contemplation in general, or simply a story.</p>
  <div class="card note">The counts are of word stems in machine-read Greek, not of readings. The list mirrors the frozen Latin list. A passage that teaches several senses through a figure, or in other words, is not found: Origen’s body, soul and spirit of Scripture is one.</div>
</section>

<section>
  <p class="eyebrow">3 · Machine and reader</p>
  <h2>Testing de Lubac’s Greek references</h2>
  <p class="lead">De Lubac cites the <span style="font-style:normal">Patrologia Graeca</span> 322 times. Where his reference falls on a page that prints Greek beside the Latin, was the point he drew there in the Greek, or only in Migne’s translation?</p>
  <table>
    <thead><tr><th>De Lubac’s point, for references that could be tested</th><th class="r">references</th></tr></thead>
    <tbody>
      <tr><td>holds on the Greek</td><td class="r">43</td></tr>
      <tr><td>holds partly</td><td class="r">7</td></tr>
      <tr><td>holds only on Migne’s Latin</td><td class="r">2</td></tr>
      <tr><td>not found at the column cited (a garbled or slipped reference)</td><td class="r">5</td></tr>
    </tbody>
  </table>
  <p>He is mostly right. The two that stand only on the Latin are the kind of thing a count cannot find: a reader has to hold both columns at once.</p>
  <div class="card note">Read by a language model from machine-read pages in November 2026, when only part of the Greek had been read; not yet checked by a person. Eleven further references had no point that could be tested.</div>
</section>

<section>
  <p class="eyebrow">More on the Greek</p>
  <p>The Latin page sets the Greek beside the Latin, Syriac, Coptic and rabbinic texts on three more questions: <a href="/#origen">what Origen’s translators did with his words</a>, <a href="/#use">whether commentary or polemic quotes Scripture as authority</a>, and <a href="/#loans">whether the Greek names of the senses travelled east</a>.</p>
  <p class="note">These are preliminary findings. The Greek is machine-read and not checked against the page. Numbers will move.</p>
</section>
</main>
'''
foot = index[index.index('<footer>'):]
foot = foot.replace('</div></footer>', ' Greek verse openings: Swete’s Septuagint as transcribed by the Open Greek and Latin Project, with Wroot Press corrections (CC BY-SA 4.0), and the SBL Greek New Testament, © 2010 Society of Biblical Literature and Logos Bible Software (CC BY 4.0); quotations also matched against the Robinson–Pierpont Byzantine text (2018, public domain).</div></footer>', 1)
open(os.path.join(SITE, 'greek.html'), 'w', encoding='utf-8').write(head + body + '\n' + foot)
print('wrote site/greek.html')
