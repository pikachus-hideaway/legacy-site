# HISTORICAL - do not run. Kept as a record of how old-ph/ was built in 2026.
# old-ph/ is now edited by hand; paths in this script are no longer valid.
"""Round 3 (run from the repo root): trainer-sprite stand-ins on the gym/Elite Four guides and the original
Diamond/Pearl logos (recovered from the Wayback copy of pokemonelite2000.com) on gdnp.html.

usage: python tools/image-recovery/apply_round3.py [--dry-run]
Placeholders are matched by position (oldph-placeholder-order.json minus everything already restored) and
checked against the trainer name written just before each one.
"""
import csv, json, os, re, shutil, sys, html
DRY = '--dry-run' in sys.argv
H = 'tools/image-recovery'
S = 'https://www.serebii.net/pokearth/trainers/'
TITLE = 'Official image used in place of the lost original'
rec = set(r['url'] for r in csv.DictReader(open(H + '/out/combined.tsv', encoding='utf-8'), delimiter='\t') if r['path'].strip())
rec.discard('http://i2.photobucket.com/albums/y32/nickjuly4/Pokemon/nickjuly4.png')
done = set(r['lost_url'] for r in csv.DictReader(open(H + '/standins.tsv', encoding='utf-8'), delimiter='\t'))
order = json.load(open(H + '/oldph-placeholder-order.json', encoding='utf-8'))
# lost file -> (check text before it, serebii path or None for an original, local source file)
T = {
 'frlgemtr026cs2.png': ('Roxanne', 'rse/30'), 'frlgemtr027pe1.png': ('Brawly', 'rse/31'), 'frlgemtr075ec8.png': ('Wattson', 'rse/32'),
 'frlgemtr076tm2.png': ('Flannery', 'rse/33'), 'frlgemtr077uo0.png': ('Norman', 'rse/34'), 'frlgemtr078ai7.png': ('Winona', 'rse/35'),
 'frlgemtr028nx3.png': ('Tate and Liza', 'rse/36'), 'frlgemtrex006fi5.png': ('Juan', 'rse/38'),
 'frlgemtr116fs1.png': ('Brock', 'frlg/30'), 'frlgemtr117rt5.png': ('Misty', 'frlg/31'), 'frlgemtr118ir7.png': ('Lt. Surge', 'frlg/32'),
 'frlgemtr119as2.png': ('Erika', 'frlg/33'), 'frlgemtr120nk1.png': ('Koga', 'frlg/34'), 'frlgemtr122ez5.png': ('Sabrina', 'frlg/35'),
 'frlgemtr121at1.png': ('Blaine', 'frlg/36'), 'frlgemtr108fg5.png': ('Giovanni', 'frlg/37'),
 'rstrainer79ro0.png': ('Sidney', 'rse/20'), 'rstrainer80wo1.png': ('Phoebe', 'rse/21'), 'frlgemtr080zv0.png': ('Glacia', 'rse/22'),
 'frlgemtr081zk2.png': ('Drake', 'rse/23'), 'frlgemtr079eo1.png': ('Wallace', 'rse/37'),
 'n07_0315_logodiamond.gif': ('Diamond/Pearl Index', None), 'n07_0315_logopearl.gif': ('Diamond/Pearl Index', None),
}
rows = []; n = {'standin': 0, 'original': 0}; pages = set()
for page in ('gymleadersguide4.html', 'gymleadersguide5.html', 'elitefouremerald.html', 'gdnp.html'):
    path = 'old-ph/' + page
    s = open(path, encoding='utf-8').read()
    left = [u for u in order[page] if (u is None or u not in rec) and 'button.php' not in (u or '') and u not in done]
    hits = [m.start() for m in re.finditer('layout/placeholder-lost.svg', s)]
    assert len(hits) == len(left), (page, len(hits), len(left))
    out, last = [], 0
    for pos, u in zip(hits, left):
        f = (u or '').rsplit('/', 1)[-1]
        if f not in T: continue
        check, ser = T[f]
        st = s.rfind('<img', 0, pos); en = s.find('>', pos) + 1
        before = html.unescape(re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', s[max(0, st - 400):st])))
        assert check in before[-120:], (page, f, before[-120:])
        if ser:
            src_file = H + '/out/round2/public/trainers_%s.png' % ser.replace('/', '_')
            name = 'trainer-%s-%s.png' % ({'rse': 'emerald', 'frlg': 'fireredleafgreen'}[ser.split('/')[0]], ser.split('/')[1])
            dest = 'old-ph/images/standins/' + name; kind = 'standin'
        else:
            src_file = H + '/out/round2/pe2k/' + f
            dest = 'old-ph/images/recovered/' + f; kind = 'original'
        if not DRY:
            os.makedirs(os.path.dirname(dest), exist_ok=True); shutil.copyfile(src_file, dest)
        t = s[st:en]
        t = re.sub(r'\s+class="lost"', '', t)
        t = re.sub(r'\s+title="This image was hosted elsewhere and is lost"', '', t)
        rel = dest[len('old-ph/'):]
        t = t.replace('src="layout/placeholder-lost.svg"', ('src="%s" title="%s"' % (rel, TITLE)) if ser else 'src="%s"' % rel)
        if ' alt=' not in t: t = t.replace('<img', '<img alt="%s"' % (check if ser else ('Pokemon Diamond' if 'diamond' in f else 'Pokemon Pearl')), 1)
        out.append(s[last:st]); out.append(t); last = en
        n[kind] += 1; pages.add(page)
        rows.append(['old-ph', path, u, dest, (S + ser + '.png') if ser else 'https://web.archive.org/web/2007/http://www.pokemonelite2000.com/' + f, check, kind])
    out.append(s[last:])
    if not DRY: open(path, 'w', encoding='utf-8', newline='').write(''.join(out))
if not DRY:
    with open(H + '/standins.tsv', 'a', encoding='utf-8', newline='\n') as o:
        for r in rows:
            if r[6] == 'standin': o.write('\t'.join([r[0], r[1], '', r[2], r[3], r[4], r[5]]) + '\n')
print(n, sorted(pages))
