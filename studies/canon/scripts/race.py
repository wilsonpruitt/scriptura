#!/usr/bin/env python3
"""Data for the bar-chart race of the most-cited verses in the PL, over time. No tokens.

    python3 -I studies/canon/scripts/race.py      -> site/data/race.json

Source: spine/spine.tsv, rows found by the n-gram or inline stream (fuzzy-only rows dropped), verse-level KJV
references only, dated authors only (author_year >= 150; the year is the author's death or floruit as in the
PL locator). Each frame is the cumulative count of citations by authors dated up to that year; 25-year steps.
Groups of books colour the bars (identity follows the verse's group, never its rank).
"""
import collections, csv, json, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(ROOT, 'studies', 'canon', 'scripts'))
import spine

SPINE = os.path.join(ROOT, 'studies', 'canon', 'spine', 'spine.tsv')
OUT = os.path.join(ROOT, 'site', 'data', 'race.json')
TOP, STEP, START, END = 12, 25, 200, 1225
GROUPS = [
    ('Psalms', 'Ps'),
    ('Gospels', 'Matt Mark Luke John'),
    ('Paul', 'Rom 1Cor 2Cor Gal Eph Phil Col 1Thess 2Thess 1Tim 2Tim Titus Phlm Heb'),
    ('Prophets', 'Isa Jer Lam Bar Ezek Dan Hos Joel Amos Obad Jonah Mic Nah Hab Zeph Hag Zech Mal'),
    ('Law & Histories', 'Gen Exod Lev Num Deut Josh Judg Ruth 1Sam 2Sam 1Kgs 2Kgs 1Chr 2Chr Ezra Neh Esth Tob Jdt 1Macc 2Macc'),
    ('Other', 'Job Prov Eccl Song Wis Sir Acts Jas 1Pet 2Pet 1John 2John 3John Jude Rev'),
]
GROUP_OF = {b: i for i, (_, bs) in enumerate(GROUPS) for b in bs.split()}
NAMES = {'Gen': 'Gen', 'Exod': 'Exod', 'Lev': 'Lev', 'Num': 'Num', 'Deut': 'Deut', 'Ps': 'Ps', 'Matt': 'Matt', 'Rom': 'Rom',
         '1Cor': '1 Cor', '2Cor': '2 Cor', '1Thess': '1 Thess', '2Thess': '2 Thess', '1Tim': '1 Tim', '2Tim': '2 Tim',
         '1Pet': '1 Pet', '2Pet': '2 Pet', '1John': '1 John', '2John': '2 John', '3John': '3 John', '1Sam': '1 Sam',
         '2Sam': '2 Sam', '1Kgs': '1 Kgs', '2Kgs': '2 Kgs', '1Chr': '1 Chr', '2Chr': '2 Chr', '1Macc': '1 Macc', '2Macc': '2 Macc'}


def label(osis):
    b, c, v = osis.split('.')
    return f'{NAMES.get(b, b)} {c}:{v}'


def main():
    per_year = collections.defaultdict(collections.Counter)      # year -> verse(kjv) -> n
    vulg_of = {}
    for r in csv.DictReader(open(SPINE, encoding='utf-8'), delimiter='\t', quoting=csv.QUOTE_NONE):
        if 'ngram' not in r['streams'] and 'inline' not in r['streams']:
            continue
        k = r['kjv']
        if not re.fullmatch(r'[1-3]?[A-Za-z]+\.\d+\.\d+', k or '') or k.split('.')[0] not in GROUP_OF:
            continue
        y = r['author_year']
        if not y.isdigit() or int(y) < 150:
            continue
        per_year[int(y)][k] += 1
        vulg_of.setdefault(k, r['vulg'])
    text = {}
    for line in open(spine.VULG, encoding='utf-8'):
        if '\t' in line:
            ref, t = line.rstrip('\n').split('\t', 1)
            p = spine.parse(ref, scheme='vulg')
            if p and p.v1 is not None:
                text[p.osis] = t
    frames, cum, seen = [], collections.Counter(), set()
    years = sorted(per_year)
    i = 0
    for y in range(START, END + 1, STEP):
        while i < len(years) and years[i] <= y:
            cum.update(per_year[years[i]]); i += 1
        top = cum.most_common(TOP)
        seen.update(k for k, _ in top)
        frames.append({'year': y, 'total': sum(cum.values()), 'top': [[k, n] for k, n in top]})
    verses = {k: {'label': label(k), 'group': GROUP_OF[k.split('.')[0]],
                  'vulg': vulg_of.get(k, ''), 'text': text.get(vulg_of.get(k, ''), '')} for k in sorted(seen)}
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump({'generated': '2026-11-15', 'source': 'Scriptura canon spine (PL, n-gram + inline streams)',
               'groups': [g for g, _ in GROUPS], 'top': TOP, 'verses': verses, 'frames': frames},
              open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print(f'{len(frames)} frames, {len(verses)} verses ever in the top {TOP}, {os.path.getsize(OUT):,} bytes')
    print('final top:', [(label(k), n) for k, n in frames[-1]['top']])


if __name__ == '__main__':
    main()
