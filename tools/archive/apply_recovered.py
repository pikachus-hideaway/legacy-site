# HISTORICAL - do not run. Kept as a record of how old-ph/ was built in 2026.
# old-ph/ is now edited by hand; paths in this script are no longer valid.
"""Swap 'lost to time' placeholders for recovered images (run from the repo root).

usage: python tools/image-recovery/apply_recovered.py [--dry-run]

Reads tools/image-recovery/out/combined.tsv (columns include the lost url, the source and the
recovered file path) and tools/image-recovery/oldph-placeholder-order.json (for each old-ph page,
the original URL behind every placeholder, in document order, from the 2026 build).
Copies each recovered image to images/recovered/ (main site) or old-ph/images/recovered/ and
rewrites the pages. A page whose placeholder count no longer matches the build is skipped and
reported, never guessed.
"""
import csv, html, json, os, posixpath, re, shutil, sys, urllib.parse

DRY = '--dry-run' in sys.argv
HERE = 'tools/image-recovery'
rows = list(csv.DictReader(open(HERE + '/out/combined.tsv', encoding='utf-8'), delimiter='\t'))
cols = rows[0].keys() if rows else []
ucol = next(c for c in cols if c.lower() in ('url', 'lost_url', 'original_url'))
fcol = next(c for c in cols if c.lower() in ('file', 'path', 'recovered_file', 'file_path', 'local_path'))


def norm(u):
    return html.unescape(urllib.parse.unquote(u.strip()))


recovered = {}
for r in rows:
    f = (r.get(fcol) or '').strip()
    if f:
        p = f if os.path.isabs(f) else os.path.join(HERE, 'out', f) if not os.path.exists(f) else f
        if not os.path.exists(p):
            print('MISSING FILE', f); continue
        recovered[norm(r[ucol])] = p
print('recovered urls:', len(recovered))


def target_name(url, src):
    base = re.sub(r'[^A-Za-z0-9._-]', '_', os.path.basename(src))
    return base  # already prefixed with a per-url hash by recover_images.py where applicable


copied = {}


def place(url, site_root):
    src = recovered[url]
    dest_dir = posixpath.join(site_root, 'images/recovered') if site_root else 'images/recovered'
    name = target_name(url, src)
    dest = posixpath.join(dest_dir, name)
    if (dest, src) not in copied:
        if not DRY:
            os.makedirs(dest_dir, exist_ok=True)
            shutil.copyfile(src, dest)
        copied[(dest, src)] = 1
    return dest


report = {'oldph_pages': 0, 'oldph_swaps': 0, 'oldph_skipped': [], 'main_swaps': 0, 'main_pages': 0}

# ---------- old-ph ----------
order = json.load(open(HERE + '/oldph-placeholder-order.json', encoding='utf-8'))
PH = 'layout/placeholder-lost.svg'
for page, origs in order.items():
    path = 'old-ph/' + page
    if not os.path.exists(path):
        continue
    s = open(path, encoding='utf-8').read()
    hits = [m.start() for m in re.finditer(re.escape(PH), s)]
    origs = [norm(o) if o else None for o in origs]
    if not any(o in recovered for o in origs):
        continue
    if len(hits) != len(origs):
        report['oldph_skipped'].append('%s (build had %d placeholders, page has %d)' % (page, len(origs), len(hits)))
        continue
    out, last, n = [], 0, 0
    for pos, o in zip(hits, origs):
        out.append(s[last:pos])
        if o in recovered:
            dest = place(o, 'old-ph')
            out.append(posixpath.relpath(dest, 'old-ph'))
            n += 1
        else:
            out.append(PH)
        last = pos + len(PH)
    out.append(s[last:])
    s2 = ''.join(out)
    # drop the "lost" marker from tags that now show a real image
    s2 = re.sub(r'<img class="lost" title="This image was hosted elsewhere and is lost"((?:(?!>).)*?src="images/recovered/)',
                r'<img\1', s2, flags=re.S)
    if n:
        report['oldph_pages'] += 1; report['oldph_swaps'] += n
        if not DRY:
            open(path, 'w', encoding='utf-8').write(s2)

# ---------- main site ----------
TAG = re.compile(r'<img\b[^>]*>', re.I | re.S)
for d, dirs, files in os.walk('.'):
    dirs[:] = [x for x in dirs if x not in ('node_modules', '.git', 'dist', '.astro', 'astro', 'old-ph', 'tools', 'archive')]
    for f in files:
        if not f.endswith('.html'):
            continue
        path = os.path.join(d, f).replace('\\', '/').lstrip('./')
        s = open(path, encoding='utf-8').read()
        if 'class="lost"' not in s:
            continue
        n = 0

        def sub(m):
            global n
            tag = m.group(0)
            mm = re.search(r'has been lost \(originally ([^)"]*)\)', tag)
            if not mm or norm(mm.group(1)) not in recovered:
                return tag
            dest = place(norm(mm.group(1)), '')
            rel = posixpath.relpath(dest, posixpath.dirname(path) or '.')
            tag = re.sub(r'\bsrc\s*=\s*"[^"]*"', 'src="%s"' % rel, tag, count=1)
            tag = tag.replace(' class="lost" alt="Image lost to time"', ' alt=""', 1)
            tag = re.sub(r'\s*title="This image was hosted elsewhere and has been lost \(originally [^"]*\)"', '', tag, count=1)
            n += 1
            return tag
        s2 = TAG.sub(sub, s)
        if n:
            report['main_pages'] += 1; report['main_swaps'] += n
            if not DRY:
                open(path, 'w', encoding='utf-8').write(s2)

report['image_files_copied'] = len(copied)
print(json.dumps(report, indent=1))
