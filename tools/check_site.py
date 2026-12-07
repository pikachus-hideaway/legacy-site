"""Link checker for the restored Pikachu's Hideaway.

Run from the repo root:  py -I tools/check_site.py

Python 3, standard library only. It reads the list of files from git (so only
tracked files count), scans every tracked .html/.css/.js outside tools/ and
archive/, and reports:

  (a) broken local references (page, ref)
  (b) case mismatches: a ref that matches a tracked file only if case is ignored
      (works on Windows, breaks on a case-sensitive web server)
  (c) tracked assets nothing references, grouped by folder
  (d) byte-identical duplicates (same git blob hash)
  (e) served paths with uppercase, spaces, underscores, brackets or %
  (f) pages no other page links to (for information only)
  (g) pages whose shared menu, sidebar, footer or marquee is out of date
      (fix with: py -I tools/update_nav.py)

Exit code is 1 if (a), (b) or (g) has anything in it, otherwise 0.
"""
import collections, html, os, posixpath, re, subprocess, sys, urllib.parse

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')

SKIP_TOP = ('tools/', 'archive/', 'layout/shared/')  # shared/ parts are checked inside the pages
SCAN_EXT = ('.html', '.htm', '.css', '.js')
ASSET_EXT = ('.png', '.jpg', '.jpeg', '.gif', '.bmp', '.svg', '.ico', '.webp',
             '.css', '.js', '.woff', '.woff2', '.ttf', '.otf', '.eot',
             '.zip', '.doc', '.docx', '.pdf', '.mid', '.wav', '.mp3', '.swf')
# Quoted filenames inside JavaScript (external .js and inline <script>).
JS_FILE_RE = re.compile(r'''["']([^"'<>\s]+\.(?:html?|png|jpe?g|gif|bmp|svg|ico|css|js|zip|doc|woff2?))(?:[?#][^"']*)?["']''', re.I)
ATTR_RE = re.compile(r'''\b(src|href|background)\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s>"']+))''', re.I)
CSS_URL_RE = re.compile(r'''url\(\s*(?:"([^"]*)"|'([^']*)'|([^)"']*))\s*\)''', re.I)
CSS_IMPORT_RE = re.compile(r'''@import\s+(?:"([^"]*)"|'([^']*)')''', re.I)
SCRIPT_RE = re.compile(r'<script\b([^>]*)>(.*?)</script\s*>', re.I | re.S)
STYLE_RE = re.compile(r'<style\b[^>]*>(.*?)</style\s*>', re.I | re.S)
HTML_COMMENT_RE = re.compile(r'<!--(?!\[if)(.*?)-->', re.S)  # keep IE conditional comments
CSS_COMMENT_RE = re.compile(r'/\*.*?\*/', re.S)
SCHEME_RE = re.compile(r'^[a-z][a-z0-9+.-]+:', re.I)  # http:, mailto:, javascript:, data: ... (2+ chars, so C:\ is not one)
AFFIE_IMG_RE = re.compile(r'<img\b[^>]*\bid\s*=\s*["\']affie-button["\'][^>]*>', re.I)
AFFIE_A_RE = re.compile(r'<a\b[^>]*\bclass\s*=\s*["\'][^"\']*\baffie\b[^"\']*["\'][^>]*>', re.I)
DATA_IMG_RE = re.compile(r'''\bdata-img\s*=\s*["']([^"']*)["']''', re.I)


def git_files():
    out = subprocess.run(['git', 'ls-files', '-s', '-z'], capture_output=True, check=True).stdout
    files = {}
    for rec in out.decode('utf-8').split('\0'):
        if not rec:
            continue
        meta, path = rec.split('\t', 1)
        files[path] = meta.split()[1]
    return files


def read(path):
    with open(path, 'rb') as f:
        data = f.read()
    for enc in ('utf-8', 'cp1252', 'latin-1'):
        try:
            return data.decode(enc)
        except UnicodeDecodeError:
            pass


def clean(ref):
    """Return the local path part of a ref, or None if it is not a local file ref."""
    ref = html.unescape(ref).strip()
    if not ref or ref.startswith(('#', '//')) or '<' in ref or SCHEME_RE.match(ref):
        return None
    ref = ref.split('#', 1)[0].split('?', 1)[0]
    if not ref:
        return None
    return urllib.parse.unquote(ref).replace('\\', '/')


def resolve(base_dir, ref):
    if ref.startswith('/'):
        p = posixpath.normpath(ref.lstrip('/'))
    else:
        p = posixpath.normpath(posixpath.join(base_dir, ref))
    if ref.endswith('/') or p == '.':
        p = posixpath.join('' if p == '.' else p, 'index.html')
    return p


def first(m, skip=0):
    return next((g for g in m.groups()[skip:] if g is not None), '')


def refs_in_css(text):
    text = CSS_COMMENT_RE.sub('', text)
    for m in CSS_URL_RE.finditer(text):
        yield first(m)
    for m in CSS_IMPORT_RE.finditer(text):
        yield first(m)


def refs_in_js(text):
    text = CSS_COMMENT_RE.sub('', text)  # /* */ comments; // is left alone (it appears in URLs)
    for m in JS_FILE_RE.finditer(text):
        yield m.group(1)


def refs_in_html(path, text):
    """Yield (base_dir, ref) pairs; base_dir is where the ref is resolved from."""
    page_dir = posixpath.dirname(path)
    text = HTML_COMMENT_RE.sub('', text)
    for m in ATTR_RE.finditer(text):
        yield page_dir, first(m, 1)
    for m in STYLE_RE.finditer(text):
        for r in refs_in_css(m.group(1)):
            yield page_dir, r
    for m in re.finditer(r'''\bstyle\s*=\s*(?:"([^"]*)"|'([^']*)')''', text, re.I):
        for r in refs_in_css(first(m)):
            yield page_dir, r
    for m in SCRIPT_RE.finditer(text):
        for r in refs_in_js(m.group(2)):
            yield page_dir, r
    # Affiliate sidebar (layout/site.js): button = affie-button src with hover.jpg
    # swapped for affiliates/, plus each a.affie data-img value.
    box = AFFIE_IMG_RE.search(text)
    if box:
        src = re.search(r'''\bsrc\s*=\s*["']([^"']*)["']''', box.group(0), re.I)
        if src:
            base = re.sub(r'hover\.jpg$', 'affiliates/', clean(src.group(1)) or '')
            for a in AFFIE_A_RE.finditer(text):
                d = DATA_IMG_RE.search(a.group(0))
                if d and d.group(1):
                    yield page_dir, base + d.group(1)


def scan_site():
    """Scan the site; return (files, site, scan, broken, case, used)."""
    files = git_files()
    tracked = set(files)
    lower = collections.defaultdict(list)
    for p in tracked:
        lower[p.lower()].append(p)
    site = sorted(p for p in tracked if not p.startswith(SKIP_TOP) and p not in ('README.md', '.gitignore'))
    scan = [p for p in site if p.lower().endswith(SCAN_EXT)]

    broken, case, used = [], [], collections.defaultdict(set)
    js_refs = {}
    includers = collections.defaultdict(set)

    def check(src, base_dir, raw):
        ref = clean(raw)
        if ref is None:
            return
        target = resolve(base_dir, ref)
        if target in tracked:
            used[target].add(src)
        elif target.lower() in lower:
            case.append((src, raw, lower[target.lower()][0]))
            for t in lower[target.lower()]:
                used[t].add(src)
        else:
            broken.append((src, raw))

    for p in scan:
        text = read(p)
        low = p.lower()
        if low.endswith(('.html', '.htm')):
            for base_dir, r in refs_in_html(p, text):
                check(p, base_dir, r)
                c = clean(r)
                if c and c.lower().endswith('.js'):
                    includers[resolve(posixpath.dirname(p), c)].add(p)
        elif low.endswith('.css'):
            for r in refs_in_css(text):
                check(p, posixpath.dirname(p), r)
        else:
            js_refs[p] = list(refs_in_js(text))
    # Filenames in an external .js resolve against the page that loads it.
    for js, refs in js_refs.items():
        pages = sorted(includers.get(js, ())) or [js]
        for r in refs:
            for page in pages:
                check(js, posixpath.dirname(page), r)
    return files, site, scan, broken, case, used


def main():
    files, site, scan, broken, case, used = scan_site()

    print("Pikachu's Hideaway site check")
    print('scanned %d pages/styles/scripts, %d tracked site files\n' % (len(scan), len(site)))

    print('(a) broken local references: %d' % len(set(broken)))
    for src, ref in sorted(set(broken)):
        print('    %s -> %s' % (src, ref))
    print('\n(b) case mismatches: %d' % len(case))
    for src, ref, real in sorted(set(case)):
        print('    %s -> %s  (file is %s)' % (src, ref, real))

    unused = [p for p in site if p.lower().endswith(ASSET_EXT) and p not in used]
    print('\n(c) unreferenced assets: %d' % len(unused))
    by_dir = collections.defaultdict(list)
    for p in unused:
        by_dir[posixpath.dirname(p) or '.'].append(posixpath.basename(p))
    for d in sorted(by_dir):
        print('    %s/ (%d)' % (d, len(by_dir[d])))
        for n in by_dir[d]:
            print('        ' + n)

    blobs = collections.defaultdict(list)
    for p in site:
        blobs[files[p]].append(p)
    dups = [sorted(v) for v in blobs.values() if len(v) > 1]
    print('\n(d) byte-identical duplicate sets: %d' % len(dups))
    for group in sorted(dups):
        print('    ' + '  ==  '.join(group))

    odd = [p for p in site if re.search(r'[A-Z _\[\]()%]', p)]
    print('\n(e) served paths with uppercase/space/underscore/bracket/%%: %d' % len(odd))
    for p in odd:
        print('    ' + p)

    pages = [p for p in site if p.lower().endswith(('.html', '.htm'))]
    orphans = [p for p in pages if p != 'index.html' and not (used.get(p, set()) - {p})]
    print('\n(f) pages no other page links to (info only): %d' % len(orphans))
    for p in orphans:
        print('    ' + p)

    nav = subprocess.run([sys.executable, '-I', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'update_nav.py'), '--check'],
                         capture_output=True, text=True, encoding='utf-8')
    stale = [l for l in nav.stdout.splitlines() if l.startswith(('out of date: ', 'PROBLEM: '))]
    if nav.returncode and not stale:
        stale = ['update_nav.py failed: ' + (nav.stderr.strip().splitlines() or ['no output'])[-1]]
    print('\n(g) pages with an out-of-date menu/sidebar/footer/marquee: %d' % len(stale))
    for l in stale:
        print('    ' + l)
    if stale:
        print('    fix with: py -I tools/update_nav.py')

    print('\nSUMMARY: broken=%d case=%d unused=%d duplicate-sets=%d odd-names=%d orphan-pages=%d out-of-date-pages=%d'
          % (len(set(broken)), len(set(case)), len(unused), len(dups), len(odd), len(orphans), len(stale)))
    return 1 if broken or case or stale else 0


if __name__ == '__main__':
    sys.exit(main())
