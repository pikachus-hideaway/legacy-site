# HISTORICAL - do not run. Kept as a record of how old-ph/ was built in 2026.
# old-ph/ is now edited by hand; paths in this script are no longer valid.
"""Swap the three lost top-site ranking buttons in old-ph for look-alike SVGs (run from the repo root).

usage: python tools/image-recovery/apply_topsite_buttons.py [--dry-run]
Maps each remaining placeholder to its original URL via oldph-placeholder-order.json (minus the
entries round 1 already restored) and checks the surrounding link before swapping.
"""
import csv, json, re, sys, collections
DRY = '--dry-run' in sys.argv
HERE = 'tools/image-recovery'
rec = set(r['url'] for r in csv.DictReader(open(HERE + '/out/combined.tsv', encoding='utf-8'), delimiter='\t') if r['path'].strip())
rec.discard('http://i2.photobucket.com/albums/y32/nickjuly4/Pokemon/nickjuly4.png')
order = json.load(open(HERE + '/oldph-placeholder-order.json', encoding='utf-8'))
BTN = {'http://pichus-world.com/topsite/button.php?u=Pikap0w3r': ('pichusworld-top100.svg', "Pichu's World Top 100", 'pichus-world.com/topsite'),
       'http://ppntop50.com/button.php?id=308': ('ppn-top50.svg', 'PPN Top 50', 'ppntop50.com/in.php?id=308'),
       'http://zapchu.ppntop50.com/button.php?id=558': ('zapchu-top50.svg', "Zapchu's Top 50", 'zapchu.ppntop50.com/in.php?id=558')}
TAG = re.compile(r'<img\b[^>]*layout/placeholder-lost\.svg[^>]*>', re.S | re.I)
stats = collections.Counter(); skipped = []; mism = []
for page, origs in order.items():
    path = 'old-ph/' + page
    try:
        s = open(path, encoding='utf-8').read()
    except FileNotFoundError:
        continue
    left = [u for u in origs if u is None or u not in rec]
    hits = [m.start() for m in re.finditer(re.escape('layout/placeholder-lost.svg'), s)]
    if len(hits) != len(left):
        if any(u in BTN for u in left): skipped.append('%s (%d placeholders, %d expected)' % (page, len(hits), len(left)))
        continue
    out, last, n = [], 0, 0
    for pos, u in zip(hits, left):
        if u not in BTN: continue
        st = s.rfind('<img', 0, pos); en = s.find('>', pos) + 1
        if st < last or '>' in s[st:pos]:
            skipped.append('%s (button placeholder not in an img tag)' % page); continue
        out.append(s[last:st]); t = s[st:en]
        fn, alt, link = BTN[u]
        if link not in s[max(0, st - 300):st]: mism.append('%s: %s' % (page, alt))
        t = re.sub(r'\s+class="lost"', '', t); t = re.sub(r'\s+title="This image was hosted elsewhere and is lost"', '', t)
        t = re.sub(r'\s+alt="[^"]*"', '', t)
        t = t.replace('src="layout/placeholder-lost.svg"', 'src="images/topsite/%s" width="88" height="31" alt="%s"' % (fn, alt.replace("'", '&#39;')))
        n += 1; stats[fn] += 1
        out.append(t); last = en
    out.append(s[last:])
    if n:
        stats['pages'] += 1
        if not DRY: open(path, 'w', encoding='utf-8', newline='').write(''.join(out))
print(dict(stats)); print('skipped', skipped); print('link mismatches', mism)
