# HISTORICAL - do not run. Kept as a record of how old-ph/ was built in 2026.
# old-ph/ is now edited by hand; paths in this script are no longer valid.
"""Swap in lost news images recovered from the Wayback copy of pokemonelite2000.com (run from the repo root).

usage: python tools/image-recovery/apply_pe2k.py [--dry-run]
Files come from tools/image-recovery/out/round2/pe2k/ (same names as the originals). Placeholders are matched
by position (oldph-placeholder-order.json minus everything already restored); the dry run prints the text
around each one for review.
"""
import csv, glob, html, json, os, re, shutil, sys
DRY = '--dry-run' in sys.argv
H = 'tools/image-recovery'
SRC = H + '/out/round2/pe2k/'
have = {os.path.basename(f) for f in glob.glob(SRC + 'n0*') if not os.path.basename(f).startswith('n07_')}
rec = set(r['url'] for r in csv.DictReader(open(H + '/out/combined.tsv', encoding='utf-8'), delimiter='\t') if r['path'].strip())
rec.discard('http://i2.photobucket.com/albums/y32/nickjuly4/Pokemon/nickjuly4.png')
done = set(r['lost_url'] for r in csv.DictReader(open(H + '/standins.tsv', encoding='utf-8'), delimiter='\t'))
done |= {'http://img.photobucket.com/albums/v292/Pikap0w3r/n07_0315_logodiamond.gif', 'http://img.photobucket.com/albums/v292/Pikap0w3r/n07_0315_logopearl.gif'}
order = json.load(open(H + '/oldph-placeholder-order.json', encoding='utf-8'))
n = 0; pages = set(); used = set()
for page, origs in order.items():
    path = 'old-ph/' + page
    if not os.path.exists(path): continue
    left = [u for u in origs if (u is None or u not in rec) and 'button.php' not in (u or '') and u not in done]
    if not any(u and u.rsplit('/', 1)[-1] in have for u in left): continue
    s = open(path, encoding='utf-8').read()
    hits = [m.start() for m in re.finditer('layout/placeholder-lost.svg', s)]
    assert len(hits) == len(left), (page, len(hits), len(left))
    out, last = [], 0
    for pos, u in zip(hits, left):
        f = (u or '').rsplit('/', 1)[-1]
        if f not in have: continue
        st = s.rfind('<img', 0, pos); en = s.find('>', pos) + 1
        assert st >= last and '>' not in s[st:pos]
        if DRY:
            b = html.unescape(re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', s[max(0, st - 500):st])))[-90:]
            a = html.unescape(re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', s[en:en + 300])))[:60]
            print('%-22s %-28s | %s || %s' % (page, f, b, a))
        else:
            os.makedirs('old-ph/images/recovered', exist_ok=True); shutil.copyfile(SRC + f, 'old-ph/images/recovered/' + f)
        t = s[st:en]
        t = re.sub(r'\s+class="lost"', '', t); t = re.sub(r'\s+title="This image was hosted elsewhere and is lost"', '', t)
        t = t.replace('src="layout/placeholder-lost.svg"', 'src="images/recovered/%s"' % f)
        out.append(s[last:st]); out.append(t); last = en; n += 1; pages.add(page); used.add(f)
    out.append(s[last:])
    if not DRY: open(path, 'w', encoding='utf-8', newline='').write(''.join(out))
print('swaps', n, 'pages', sorted(pages), 'files used', len(used), 'unused', sorted(have - used))
