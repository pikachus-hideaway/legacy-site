"""Round 2: broader Wayback search for images still lost after round 1 (read-only; changes no page).

usage: python tools/image-recovery/recover_round2.py [--album /albums/v292/Pikap0w3r/] [--maxhost 120] [--no-imageshack]

Inputs: tools/image-recovery/lost-images.tsv and out/combined.tsv (round 1 finds).
Skips Nick's image and the three top-site ranking buttons.
  Photobucket: finds which i{N}/s{N}.photobucket.com hosts (N 1-300) hold captures of each album
    folder, matches by file name, and also mines captured album/viewer pages for direct image URLs.
  ImageShack: tries the /i/<file>/ viewer, imageshack.us/photo/my-images/<N>/<file>/ and
    my.php?image=<file> pages, and pulls the direct image URL out of the captured HTML.
Writes out/round2/wayback/<files> and out/round2/results.tsv (same columns as combined.tsv).
"""
import csv, hashlib, json, os, re, sys, time, threading, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor

HERE = 'tools/image-recovery'
OUT = HERE + '/out/round2'
UA = 'Mozilla/5.0 (site-restoration script)'
CDX = 'https://web.archive.org/cdx/search/cdx'
os.makedirs(OUT + '/wayback', exist_ok=True)
log = open(OUT + '/log.txt', 'a', encoding='utf-8')
lock = threading.Lock()


def say(*a):
    s = ' '.join(str(x) for x in a)
    with lock:
        print(s, flush=True); log.write(s + '\n'); log.flush()


def get(url, binary=False, tries=4):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': UA})
            with urllib.request.urlopen(req, timeout=60) as r:
                d = r.read()
                return (d, r.headers.get('Content-Type', '')) if binary else d.decode('utf-8', 'replace')
        except urllib.error.HTTPError as e:
            if e.code in (404, 403, 400):
                break
            time.sleep(6 * (i + 1))
        except Exception:
            time.sleep(6 * (i + 1))
    return (None, '') if binary else ''


def cdx(url, prefix=False, limit=None, extra=None):
    q = {'url': url, 'output': 'json', 'fl': 'timestamp,original,statuscode,mimetype'}
    if prefix: q['matchType'] = 'prefix'
    if limit: q['limit'] = limit
    if extra: q.update(extra)
    txt = get(CDX + '?' + urllib.parse.urlencode(q))
    time.sleep(1.0)
    try:
        rows = json.loads(txt) if txt.strip() else []
    except ValueError:
        return []
    return [dict(zip(rows[0], r)) for r in rows[1:]] if rows else []


def is_img(c):
    return c['statuscode'] in ('200', '-') and (c['mimetype'].startswith('image/') or c['mimetype'] in ('unk', 'application/octet-stream'))


def fname(u):
    return os.path.basename(urllib.parse.unquote(urllib.parse.urlparse(u).path)).lower()


rows = list(csv.DictReader(open(HERE + '/lost-images.tsv', encoding='utf-8', newline=''), delimiter='\t'))
done = set(r['url'] for r in csv.DictReader(open(HERE + '/out/combined.tsv', encoding='utf-8'), delimiter='\t') if r['path'].strip())
miss = [r for r in rows if r['url'] not in done and 'nickjuly4' not in r['url'].lower() and 'button.php' not in r['url'].lower()]
say('missing urls:', len(miss))
found = {}  # url -> (file, from, ts, bytes, kind)


def save(url, data, src, ts, ctype):
    h = hashlib.sha1(url.encode()).hexdigest()[:8]
    fn = '%s-%s' % (h, re.sub(r'[^A-Za-z0-9._-]', '_', fname(url) or 'image'))
    open(os.path.join(OUT, 'wayback', fn), 'wb').write(data)
    kind = (ctype.split('/')[-1].split(';')[0] if ctype.startswith('image/') else fname(url).rsplit('.', 1)[-1])
    found[url] = ('tools/image-recovery/out/round2/wayback/' + fn, src, ts, len(data), kind, hashlib.sha1(data).hexdigest())
    say('FOUND', url, '<-', src, ts)


def try_fetch(url, caps):
    for c in sorted(caps, key=lambda c: c['timestamp']):
        data, ct = get('https://web.archive.org/web/%sid_/%s' % (c['timestamp'], c['original']), binary=True)
        if data and len(data) > 40 and not data[:300].lstrip().lower().startswith((b'<', b'<!')):
            save(url, data, c['original'], c['timestamp'], ct); return True
    return False


def direct(url, src_url):
    """fetch any capture of src_url (nearest) with id_"""
    data, ct = get('https://web.archive.org/web/2007id_/' + src_url, binary=True)
    if data and len(data) > 40 and not data[:300].lstrip().lower().startswith((b'<', b'<!')):
        save(url, data, src_url, 'nearest-2007', ct); return True
    return False


# ---------------- Photobucket ----------------
pb = {}
for r in miss:
    p = urllib.parse.urlparse(r['url'])
    m = re.match(r'(/albums/[^/]+/[^/]+/)', p.path)
    if 'photobucket.com' in p.netloc.lower() and m:
        pb.setdefault(m.group(1), []).append(r['url'])
def arg(name, default=None):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default
if arg('--album'):
    pb = {k: v for k, v in pb.items() if k.lower() == arg('--album').lower()}
MAXH = int(arg('--maxhost', 300))
say('photobucket albums:', len(pb))

hosts = ['img.photobucket.com', 'photobucket.com', 'www.photobucket.com'] + \
        ['%s%d.photobucket.com' % (k, n) for k in ('i', 's') for n in range(1, MAXH + 1)]


def probe(args):
    h, album = args
    return h, album, bool(cdx(h + album, prefix=True, limit=1))


jobs = [(h, a) for a in pb for h in hosts]
live = {}
with ThreadPoolExecutor(2) as ex:
    for i, (h, a, ok) in enumerate(ex.map(probe, jobs), 1):
        if ok:
            live.setdefault(a, []).append(h); say('album host', a, h)
        if i % 200 == 0: say('probed', i, '/', len(jobs))
json.dump(live, open(OUT + '/pb_hosts.json', 'w'), indent=1)

for album, urls in pb.items():
    want = {fname(u): u for u in urls}
    pages = []
    for h in live.get(album, []):
        for c in cdx(h + album, prefix=True):
            o = c['original']; n = fname(o)
            q = urllib.parse.parse_qs(urllib.parse.urlparse(o).query)
            cur = (q.get('current') or [''])[0].lower()
            if n in want and want[n] not in found and is_img(c):
                try_fetch(want[n], [c])
            elif c['mimetype'] == 'text/html' and c['statuscode'] == '200' and (cur in want or n == '' or 'action=view' in o):
                pages.append(c)
    # mine captured album / viewer pages for direct links to missing files
    seen = set()
    say('album/viewer pages to mine:', len(pages))
    for c in pages[:400]:
        if all(u in found for u in urls): break
        key = c['original'].split('&')[0] + c['timestamp'][:6]
        if key in seen: continue
        seen.add(key)
        html = get('https://web.archive.org/web/%sid_/%s' % (c['timestamp'], c['original']))
        time.sleep(1)
        for link in set(re.findall(r'https?://[a-z0-9.]*photobucket\.com/albums/[^"\'\s<>]+', html, re.I)):
            n = fname(link)
            if n in want and want[n] not in found:
                caps = [x for x in cdx(link) if is_img(x)]
                if not (caps and try_fetch(want[n], caps)):
                    direct(want[n], link)

# ---------------- ImageShack ----------------
for r in ([] if '--no-imageshack' in sys.argv else miss):
    u = r['url']; p = urllib.parse.urlparse(u)
    if 'imageshack.us' not in p.netloc.lower() or u in found: continue
    n = fname(u)
    m = re.match(r'img(\d+)\.', p.netloc.lower()) or re.match(r'/img(\d+)/', p.path.lower())
    num = m.group(1) if m else ''
    variants = ['img%s.imageshack.us/i/%s/' % (num, n), 'img%s.imageshack.us/my.php?image=%s' % (num, n),
                'imageshack.us/photo/my-images/%s/%s/' % (num, n), 'imageshack.us/i/%s/' % n,
                'img%s.imageshack.us/i/%s' % (num, n), 'www.imageshack.us/photo/my-images/%s/%s/' % (num, n)]
    ok = False
    for v in variants:
        for c in cdx(v):
            if c['statuscode'] != '200': continue
            html = get('https://web.archive.org/web/%sid_/%s' % (c['timestamp'], c['original']))
            for link in set(re.findall(r'https?://[a-z0-9.]*imageshack\.(?:us|com)/[^"\'\s<>]+', html, re.I)):
                if fname(link) == n and '/i/' not in link and 'my.php' not in link and 'my-images' not in link:
                    caps = [x for x in cdx(link) if is_img(x)]
                    if (caps and try_fetch(u, caps)) or direct(u, link):
                        ok = True; break
            if ok: break
        if ok: break
    say('imageshack', 'FOUND' if ok else '-', u)

with open(OUT + '/results.tsv', 'w', encoding='utf-8') as o:
    o.write('url\tpages\tsource\tpath\tkind\tbytes\tsha\talso_wingsketcher\tflag\n')
    for r in miss:
        f = found.get(r['url'])
        o.write('\t'.join([r['url'], r['pages'], 'wayback' if f else 'none', f[0] if f else '', f[4] if f else '',
                           str(f[3]) if f else '', f[5] if f else '', '', ('from ' + f[1] + ' @' + f[2]) if f else '']) + '\n')
say('done: %d of %d recovered' % (len(found), len(miss)))
