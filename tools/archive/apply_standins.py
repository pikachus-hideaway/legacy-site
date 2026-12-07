# HISTORICAL - do not run. Kept as a record of how old-ph/ was built in 2026.
# old-ph/ is now edited by hand; paths in this script are no longer valid.
"""Swap lost placeholders for official Serebii stand-ins (run from the repo root).

usage: python tools/image-recovery/apply_standins.py [--dry-run]
Reads tools/image-recovery/out/round2/standin_items.json (one entry per placeholder: page, index among the
page's remaining placeholders, lost URL, chosen Serebii URL; built by out/round2/standin_scan.py and reviewed
on a contact sheet) and the downloaded files in out/round2/public/. Copies the images to images/standins/ and
old-ph/images/standins/, swaps the tags and writes tools/image-recovery/standins.tsv.
"""
import json, os, re, shutil, sys, collections
DRY = '--dry-run' in sys.argv
H = 'tools/image-recovery'
items = json.load(open(H + '/out/round2/standin_items.json'))
TITLE = 'Official image used in place of the lost original'


def dl(u): return u.split('serebii.net/')[1].replace('/', '_').replace('pokearth_sprites_', '')


def nice(u):
    p = u.split('serebii.net/')[1]
    m = re.match(r'dungeon2/pokemon/(\d+)\.png', p)
    if m: return 'pmd-%s.png' % m.group(1)
    m = re.match(r'pokearth/sprites/(\w+)/(\d+)\.png', p)
    if m: return '%s-%s.png' % ({'em': 'emerald', 'rs': 'rubysapphire', 'gold': 'gold', 'frlg': 'fireredleafgreen'}[m.group(1)], m.group(2))
    return 'box-' + {'rb/redbox.jpg': 'red', 'rb/bluebox.jpg': 'blue', 'gs/goldbox.jpg': 'gold', 'gs/silverbox.jpg': 'silver',
                     'rubysapphire/ruby.jpg': 'ruby', 'rubysapphire/sapphire.jpg': 'sapphire', 'fireredleafgreen/red.jpg': 'firered',
                     'fireredleafgreen/green.jpg': 'leafgreen', 'games/emerald.jpg': 'emerald', 'games/diamond.jpg': 'diamond',
                     'games/pearl.jpg': 'pearl'}[p] + '.jpg'


bypage = collections.defaultdict(list)
for x in items: bypage[(x['site'], x['page'])].append(x)
stats = collections.Counter(); tsv = []
for (site, page), xs in bypage.items():
    path = ('old-ph/' + page) if site == 'old-ph' else page
    s = open(path, encoding='utf-8').read()
    ph = 'layout/placeholder-lost.svg' if site == 'old-ph' else '../../images/placeholder-lost.svg'
    hits = [m.start() for m in re.finditer(re.escape(ph), s)]
    want = {x['idx']: x for x in xs}
    out, last = [], 0
    for i, pos in enumerate(hits):
        x = want.get(i)
        if not x: continue
        st = s.rfind('<img', 0, pos); en = s.find('>', pos) + 1
        assert st >= last and '>' not in s[st:pos], (page, i)
        t = s[st:en]
        if site == 'main':
            assert x['url'] in t, (page, i, x['url'])
        name = nice(x['cand'])
        dest_dir = 'old-ph/images/standins' if site == 'old-ph' else 'images/standins'
        if not DRY:
            os.makedirs(dest_dir, exist_ok=True); shutil.copyfile(H + '/out/round2/public/' + dl(x['cand']), dest_dir + '/' + name)
        rel = ('images/standins/' if site == 'old-ph' else '../../images/standins/') + name
        t = re.sub(r'\s+class="lost"', '', t)
        t = re.sub(r'\s+title="This image was hosted elsewhere and (?:is|has been) lost[^"]*"', '', t)
        t = t.replace(' alt="Image lost to time"', ' alt=""')
        t = t.replace('src="%s"' % ph, 'src="%s" title="%s"' % (rel, TITLE))
        out.append(s[last:st]); out.append(t); last = en
        stats[site] += 1
        tsv.append([site, path, str(i), x['url'], dest_dir + '/' + name, x['cand'], x['alt']])
    out.append(s[last:])
    if not DRY: open(path, 'w', encoding='utf-8', newline='').write(''.join(out))
    stats[site + '_pages'] += 1
if not DRY:
    with open(H + '/standins.tsv', 'w', encoding='utf-8', newline='\n') as o:
        o.write('site\tpage\tplaceholder_index\tlost_url\tstandin_file\tsource_url\talt\n')
        for r in tsv: o.write('\t'.join(r) + '\n')
print(dict(stats))
