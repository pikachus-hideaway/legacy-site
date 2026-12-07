"""Look for copies of the 'lost to time' images (read-only; changes no site page).

usage: python recover_images.py lost-images.tsv OUTDIR [SEARCH_ROOT ...]

For each original URL in the TSV it:
  1. asks the Wayback Machine CDX API for captures of the exact URL (http and https),
     and of the same path on the other Photobucket hosts used by that album;
  2. lists everything Wayback holds under the same Photobucket album / ImageShack folder
     (one prefix query per folder, cached), so renamed hosts still match by file name;
  3. downloads the earliest good capture (status 200, image mime) via the id_ raw URL;
  4. walks each SEARCH_ROOT for a local file with the same name (case-insensitive).
Writes OUTDIR/results.json and OUTDIR/results.tsv, and the downloaded files under
OUTDIR/wayback/ and copies of local finds under OUTDIR/local/.
"""
import csv, hashlib, json, os, re, shutil, sys, time, urllib.parse, urllib.request

TSV, OUT = sys.argv[1], sys.argv[2]
ROOTS = sys.argv[3:]
UA = 'Mozilla/5.0 (site-restoration script)'
CDX = 'https://web.archive.org/cdx/search/cdx'
SKIP_DIRS = {'node_modules', '.git', 'dist', '.astro', '$RECYCLE.BIN', 'System Volume Information', 'Windows', 'AppData'}
IMG_EXT = ('.gif', '.jpg', '.jpeg', '.png', '.bmp')

os.makedirs(OUT + '/wayback', exist_ok=True)
os.makedirs(OUT + '/local', exist_ok=True)


def get(url, tries=4, binary=False):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': UA})
            with urllib.request.urlopen(req, timeout=60) as r:
                data = r.read()
                return (data, r.headers.get('Content-Type', '')) if binary else data.decode('utf-8', 'replace')
        except urllib.error.HTTPError as e:
            if e.code in (404, 403):
                return (None, '') if binary else ''
            time.sleep(5 * (i + 1))
        except Exception:
            time.sleep(5 * (i + 1))
    return (None, '') if binary else ''


def cdx(url, prefix=False):
    q = {'url': url, 'output': 'json', 'fl': 'timestamp,original,statuscode,mimetype,length,digest'}
    if prefix:
        q['matchType'] = 'prefix'
    txt = get(CDX + '?' + urllib.parse.urlencode(q))
    time.sleep(1)  # be polite to the CDX server
    try:
        rows = json.loads(txt) if txt.strip() else []
    except ValueError:
        return []
    return [dict(zip(rows[0], r)) for r in rows[1:]] if rows else []


rows = list(csv.DictReader(open(TSV, encoding='utf-8'), delimiter='\t'))
# Photobucket hosts seen per album, so each URL is also tried on its album's other hosts
pb_hosts = {}
for r in rows:
    p = urllib.parse.urlparse(r['url'])
    m = re.match(r'(/albums/[^/]+/[^/]+/)', p.path)
    if 'photobucket.com' in p.netloc.lower() and m:
        pb_hosts.setdefault(m.group(1).lower(), set()).update({p.netloc.lower(), 'img.photobucket.com'})

folder_cache = {}


def folder_listing(host, folder):
    k = (host, folder.lower())
    if k not in folder_cache:
        folder_cache[k] = cdx(host + folder, prefix=True)
    return folder_cache[k]


def good(c):
    return c.get('statuscode') in ('200', '-') and (c.get('mimetype', '').startswith('image/') or c.get('mimetype') in ('unk', 'application/octet-stream'))


# local file index (name -> paths)
local = {}
for root in ROOTS:
    for d, dirs, files in os.walk(root):
        dirs[:] = [x for x in dirs if x not in SKIP_DIRS and not x.startswith('.')]
        for f in files:
            if f.lower().endswith(IMG_EXT):
                local.setdefault(f.lower(), []).append(os.path.join(d, f))

results = []
for n, r in enumerate(rows, 1):
    url = r['url']
    p = urllib.parse.urlparse(url)
    host, path = p.netloc.lower(), p.path
    name = os.path.basename(urllib.parse.unquote(path)).lower()
    res = {'site': r['site'], 'url': url, 'pages': r['pages'], 'wayback': None, 'local': [], 'candidates': 0}
    caps = []
    hosts = {host}
    m = re.match(r'(/albums/[^/]+/[^/]+/)', path)
    if 'photobucket.com' in host and m:
        hosts |= pb_hosts.get(m.group(1).lower(), set())
    for h in sorted(hosts):
        caps += cdx(h + path + (('?' + p.query) if p.query else ''))
    if not any(good(c) for c in caps) and ('photobucket.com' in host or 'imageshack.us' in host) and name:
        folder = path[:path.rfind('/') + 1]
        for h in sorted(hosts):
            for c in folder_listing(h, folder):
                o = urllib.parse.urlparse(c['original'])
                if os.path.basename(urllib.parse.unquote(o.path)).lower() == name:
                    caps.append(c)
    caps = [c for c in caps if good(c)]
    res['candidates'] = len(caps)
    for c in sorted(caps, key=lambda c: c['timestamp']):
        data, ctype = get('https://web.archive.org/web/%sid_/%s' % (c['timestamp'], c['original']), binary=True)
        if data and not data[:200].lstrip().lower().startswith((b'<', b'<!')) and len(data) > 40:
            h = hashlib.sha1(url.encode()).hexdigest()[:8]
            fn = '%s-%s' % (h, re.sub(r'[^A-Za-z0-9._-]', '_', name or 'image'))
            open(os.path.join(OUT, 'wayback', fn), 'wb').write(data)
            res['wayback'] = {'file': 'wayback/' + fn, 'timestamp': c['timestamp'], 'from': c['original'],
                              'bytes': len(data), 'type': ctype}
            break
    for lp in local.get(name, []):
        res['local'].append(lp)
    if res['local'] and not res['wayback']:
        h = hashlib.sha1(url.encode()).hexdigest()[:8]
        shutil.copy(res['local'][0], os.path.join(OUT, 'local', '%s-%s' % (h, name)))
    results.append(res)
    print('%d/%d %s %s%s' % (n, len(rows), 'WAYBACK' if res['wayback'] else ('LOCAL' if res['local'] else '-'), url,
                             '' if not res['local'] else ' (%d local)' % len(res['local'])), flush=True)
    if n % 25 == 0:
        json.dump(results, open(os.path.join(OUT, 'results.json'), 'w'), indent=1)

json.dump(results, open(os.path.join(OUT, 'results.json'), 'w'), indent=1)
with open(os.path.join(OUT, 'results.tsv'), 'w', encoding='utf-8') as o:
    o.write('site\turl\tstatus\tfile\tlocal_paths\tpages\n')
    for x in results:
        st = 'wayback' if x['wayback'] else ('local' if x['local'] else 'not found')
        o.write('\t'.join([x['site'], x['url'], st, (x['wayback'] or {}).get('file', ''), ' | '.join(x['local']), x['pages']]) + '\n')
w = sum(1 for x in results if x['wayback']); l = sum(1 for x in results if x['local'] and not x['wayback'])
print('done: %d urls, %d from wayback, %d only local, %d not found' % (len(results), w, l, len(results) - w - l))
