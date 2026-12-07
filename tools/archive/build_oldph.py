# HISTORICAL - do not run. Kept as a record of how old-ph/ was built in 2026.
# old-ph/ is now edited by hand; paths in this script are no longer valid.
"""Build the Old Pikachu's Hideaway (2005-2007) as a static site.

usage: python3 build_oldph.py <decoded Pages dir> <Old PH Images dir> <local image index tsv> <out dir>
The Pages dir must already be decoded from WordPad RTF (see dertf.py).
"""
import html, json, os, re, shutil, sys, urllib.parse

SRC, IMGDIR, IMGINDEX, OUT = sys.argv[1:5]
if os.path.isdir(OUT) and os.listdir(OUT):
    sys.exit('refusing to run: %s exists and is not empty (this script deletes its output folder)' % OUT)
WAYBACK = 'https://web.archive.org/web/2007/'
LOG = {'missing_pages': {}, 'lost_images': {}, 'wayback': set(), 'emails_removed': 0}

shutil.rmtree(OUT, ignore_errors=True)
os.makedirs(OUT + '/images'); os.makedirs(OUT + '/layout')


def key(name):
    stem = os.path.splitext(urllib.parse.unquote(name))[0]
    return re.sub(r'[^a-z0-9]', '', stem.lower())


def outname(fname):
    stem = os.path.splitext(fname)[0].lower()
    stem = re.sub(r'[^a-z0-9]+', '-', stem).strip('-')
    return stem + '.html'


# ---------- pages ----------
SKIP = {'top.txt', 'bottom.txt', '01mewtwostrikesback.php', 'battlefrontier.php'}  # FTP junk / empty
pages = {}
for f in sorted(os.listdir(SRC)):
    if f in SKIP or not f.lower().endswith(('.htm', '.php')):
        continue
    pages[key(f)] = (f, 'index.html' if f == 'index.htm' else outname(f))
ALIAS = {'faq': 'faqaap', 'breedingguide': 'breedingguiders', 'breedingguide2': 'breedingguidegs',
         'berriesguide': 'berriesguiders', 'evguide': 'evguiders', 'battling': 'battlingmysdun', 'contest': 'contestsemerald'}
for a, b in ALIAS.items():
    if b in pages and a not in pages:
        pages[a] = pages[b]

# ---------- images ----------
imgs = {}  # lowercase basename -> out relative path
EXTRA = {}  # lowercase basename -> source path of a copy found elsewhere in the assets
for f in sorted(os.listdir(IMGDIR)):
    shutil.copy(os.path.join(IMGDIR, f), OUT + '/images/' + f.lower())
    imgs[f.lower()] = 'images/' + f.lower()
for line in open(IMGINDEX, encoding='utf-8'):
    b, path = line.rstrip('\n').split('\t')
    if b not in imgs and b not in EXTRA and not path.startswith('Old PH/'):
        EXTRA[b] = os.path.join('/mnt/project-files', path)
for f in ['pichu.css', 'pika.css', 'plasma.css', 'styleswitcher.js']:
    imgs[f] = 'layout/' + f

PLACEHOLDER = 'layout/placeholder-lost.svg'
open(OUT + '/' + PLACEHOLDER, 'w').write(
    '<svg xmlns="http://www.w3.org/2000/svg" width="120" height="90" viewBox="0 0 120 90">'
    '<rect width="120" height="90" rx="8" fill="#eef3ff" stroke="#9db4ff" stroke-dasharray="4 3"/>'
    '<circle cx="60" cy="36" r="14" fill="#ffe14d" stroke="#333"/><circle cx="55" cy="33" r="2"/><circle cx="65" cy="33" r="2"/>'
    '<path d="M54 41 q6 4 12 0" fill="none" stroke="#333"/>'
    '<text x="60" y="72" font-family="Verdana" font-size="9" text-anchor="middle" fill="#4067FF">image lost to time</text></svg>')

PAGE_EXT = ('.htm', '.html', '.php', '')
IMG_EXT = ('.gif', '.jpg', '.jpeg', '.png', '.bmp', '.ico', '.cur')


def resolve(url, kind, page):
    """Return (new_url, lost_flag)."""
    raw = html.unescape(url.strip())
    low = raw.lower()
    if not raw or raw.startswith('#') or low.startswith('javascript:'):
        return raw, False
    if low.startswith('mailto:'):
        return None, False
    parsed = urllib.parse.urlparse(raw)
    host = parsed.netloc.lower()
    path = urllib.parse.unquote(parsed.path)
    base = os.path.basename(path).lower()
    ext = os.path.splitext(base)[1]
    ours = (not host) or ('freewebs.com' in host and '/pikap0w3r2' in path.lower())
    frag = ('#' + parsed.fragment) if parsed.fragment else ''
    # local images / css / js (also matches copies of externally hosted images)
    if base in EXTRA and base not in imgs and ext in IMG_EXT:
        shutil.copy(EXTRA[base], OUT + '/images/' + base)
        imgs[base] = 'images/' + base
    if base in imgs and (ext in IMG_EXT or ours or ext in ('.css', '.js')):
        return imgs[base], False
    if ext in IMG_EXT or kind == 'img':
        LOG['lost_images'].setdefault(raw, page)
        return None, True
    if ext == '.js' and not host:
        return None, True
    if ours and ext in PAGE_EXT and 'phfanfics' not in path.lower():
        k = key(base) if base else 'index'
        if k in pages:
            return pages[k][1] + frag, False
        if not host:
            LOG['missing_pages'].setdefault(raw, page)
            return 'missing-page.html', False
    if host:
        LOG['wayback'].add(raw)
        return WAYBACK + raw, False
    LOG['missing_pages'].setdefault(raw, page)
    return 'missing-page.html', False


ATTR = re.compile(r'''(\b(?:href|src|background)\s*=\s*)("([^"]*)"|'([^']*)'|([^\s>"']+))''', re.I)
EMAIL = re.compile(r'[A-Za-z0-9._%+-]+@(?!ugrad\.cs\.ualberta)[A-Za-z0-9.-]+\.[A-Za-z]{2,}')


def fix_tag(tag, page):
    name = re.match(r'<\s*([a-z0-9]+)', tag, re.I)
    name = name.group(1).lower() if name else ''

    def sub(m):
        attr = m.group(1).split('=')[0].strip().lower()
        val = next(g for g in m.groups()[2:] if g is not None) if any(g is not None for g in m.groups()[2:]) else ''
        kind = 'img' if (attr in ('src', 'background') and name in ('img', 'body', 'td', 'table', 'input', 'tr')) else 'link'
        new, lost = resolve(val, kind, page)
        if new is None and lost:
            return m.group(1) + '"' + PLACEHOLDER + '"'
        if new is None:  # mailto
            return m.group(1) + '"contact-removed.html"'
        return m.group(1) + '"' + html.escape(new, quote=True) + '"'
    new = ATTR.sub(sub, tag)
    if name == 'img' and PLACEHOLDER in new and 'class=' not in new.lower():
        new = re.sub(r'<img', '<img class="lost" title="This image was hosted elsewhere and is lost"', new, count=1, flags=re.I)
    return new


def fix_css(css, page):
    def sub(m):
        new, lost = resolve(m.group(2), 'img', page)
        if new is None:
            return 'none'
        return 'url(' + new + ')'
    css = re.sub(r'cursor\s*:\s*url\([^)]*\)\s*;?', '', css, flags=re.I)
    return re.sub(r'''url\(\s*(['"]?)([^'")]+)\1\s*\)''', sub, css)


def clean(doc, page):
    doc = re.sub(r'cursor\s*:\s*url\([^)]*\)\s*;?', '', doc, flags=re.I)
    # style blocks
    doc = re.sub(r'(<style[^>]*>)(.*?)(</style>)', lambda m: m.group(1) + fix_css(m.group(2), page) + m.group(3), doc, flags=re.I | re.S)
    # style="...url()..."
    doc = re.sub(r'style\s*=\s*"([^"]*url\([^"]*)"', lambda m: 'style="' + fix_css(m.group(1), page) + '"', doc, flags=re.I)
    # tags
    doc = re.sub(r'<(?:a|img|area|link|body|td|table|tr|input|script|iframe|embed|frame)\b[^>]*>', lambda m: fix_tag(m.group(0), page), doc, flags=re.I | re.S)
    # dead third-party scripts (counters, saybox, ads); our own scripts were relinked above
    doc = re.sub(r'<script[^>]*src\s*=\s*["\']?https?://[^>]*>\s*</script>', '', doc, flags=re.I | re.S)
    doc = re.sub(r'<script[^>]*placeholder-lost\.svg[^>]*>\s*</script>', '', doc, flags=re.I)
    # e-mail addresses in text
    n = len(EMAIL.findall(doc))
    LOG['emails_removed'] += n
    doc = EMAIL.sub('[e-mail removed]', doc)
    doc = re.sub(r'charset\s*=\s*(?:iso-8859-1|windows-1252|utf-8)', 'charset=utf-8', doc, flags=re.I)
    return doc


NOTE = ('<div style="position:fixed;right:6px;bottom:6px;z-index:99;font:11px Verdana,sans-serif;'
        'background:#fffbe0;border:1px solid #4067FF;border-radius:6px;padding:4px 8px;opacity:.92">'
        'Restored archive of the old Pikachu\'s Hideaway (2005&ndash;2007) &middot; '
        '<a href="../index.html" style="color:#4067FF">go to v6.0</a></div>')
EXTRA_CSS = '<style>img.lost{border:0}img.lost:not([width]){max-width:48px}</style>'

top = open(os.path.join(SRC, 'top.txt'), encoding='utf-8').read()
# 2026: make the Pokemon Advanced episode write-ups easy to find from every page
top = top.replace('Episode Guide</a>', 'Episode Guide</a><br>\n        <a href="episodeguide-6.html#writeups">Advanced Synopses</a>', 1)
WRITEUPS = [('sum324.html', 'Pros and Con Artists!'), ('sum326.html', 'Cheer Pressure!'), ('sum327.html', 'Game Winning Assist!'),
            ('sum328.html', 'Fight for the Meteorite!'), ('sum329.html', 'Poetry Commotion!'), ('sum331.html', 'Going for a Spinda!'),
            ('sum332.html', 'All Torkoal, No Play!'), ('sum376.html', 'Vanity Affair!')]
bottom = open(os.path.join(SRC, 'bottom.txt'), encoding='utf-8').read().strip()
INC_TOP = re.compile(r'<!--#include\s+virtual="top\.txt"\s*-->|<\?php\s+include\(\s*[\'"]SSI/header\.txt[\'"]\s*\);?\s*\?>', re.I)
INC_BOT = re.compile(r'<!--#include\s+virtual="bottom\.txt"\s*-->|<\?php\s+include\(\s*[\'"]SSI/footer\.txt[\'"]\s*\);?\s*\?>', re.I)

done = set()
for k, (f, out) in pages.items():
    if out in done:
        continue
    done.add(out)
    s = open(os.path.join(SRC, f), encoding='utf-8').read()
    s = INC_TOP.sub(lambda m: top, s, count=1)
    s = INC_BOT.sub(lambda m: bottom, s, count=1)
    s = INC_TOP.sub('', s); s = INC_BOT.sub('', s)
    if '<?' in s.replace('<?xml', ''):
        print('php left in', f)
    s = clean(s, f)
    if out.startswith('episodeguide-'):
        # 2026: the 2007 site only linked season 1 from the menu; add links to every season
        seasons = ['Indigo League', 'Orange Islands', 'Johto Journeys', 'Johto League Champions',
                   'Master Quest', 'Pokemon Advanced', 'Battle Frontier', 'Chronicles']
        bar = '<p align="center" style="font-size:11px;line-height:1.8">' + ' | '.join(
            ('<b>%s</b>' % n) if out == 'episodeguide-%d.html' % (i + 1) else
            '<a href="episodeguide-%d.html">%s</a>' % (i + 1, n) for i, n in enumerate(seasons)) + '</p>'
        s, k = re.subn(r'(<P class=title align=center>Episode Guide</P>)', lambda m: m.group(1) + '\n' + bar, s, count=1, flags=re.I)
        if not k:
            print('WARNING: no Episode Guide title in', out)
        if out == 'episodeguide-6.html':
            box = ('<div id="writeups" style="border:1px dashed #418ADD;padding:6px 10px;margin:8px 20px">'
                   '<p class="title" align="center"><b>My Episode Synopses</b></p><ul>' +
                   ''.join('<li><a href="%s">%s</a></li>' % w for w in WRITEUPS) + '</ul></div>')
            s = s.replace(bar, bar + box, 1)
    s = re.sub(r'(<head[^>]*>)', r'\1<meta charset="utf-8">' + EXTRA_CSS, s, count=1, flags=re.I)
    if '<head' not in s.lower():
        s = '<meta charset="utf-8">' + EXTRA_CSS + s
    s = re.sub(r'(</body>)', NOTE + r'\1', s, count=1, flags=re.I) if re.search(r'</body>', s, re.I) else s + NOTE
    open(os.path.join(OUT, out), 'w', encoding='utf-8').write(s)

for f in ['pichu.css', 'pika.css', 'plasma.css']:
    css = open(os.path.join(SRC, f), encoding='utf-8').read()
    css = fix_css(css, f).replace('url(images/', 'url(../images/').replace('url(layout/', 'url(')
    if f == 'pika.css':
        # Ocean Blue v3's banner and background were on Photobucket under the same names as
        # Cute Electric's. Its banner survives locally as banner2.gif; its background tile is
        # rebuilt from the banner's bottom row (that's how the other layouts' tiles were made).
        css = css.replace('../images/banner.gif', '../images/banner2.gif').replace('../images/bg.gif', '../images/bg-oceanblue.gif')
    open(os.path.join(OUT, 'layout', f), 'w', encoding='utf-8').write(css)
EXTRAS = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'oldph-extras')
# 2026 rewrite of the 2006 style switcher so it works in modern browsers
shutil.copy(os.path.join(EXTRAS, 'styleswitcher.js'), OUT + '/layout/styleswitcher.js')
shutil.copy(os.path.join(EXTRAS, 'bg-oceanblue.gif'), OUT + '/images/bg-oceanblue.gif')

SIMPLE = ('<!DOCTYPE html><html><head><meta charset="utf-8"><title>Pikachu\'s Hideaway</title>'
          '<link rel="stylesheet" href="layout/pichu.css"></head><body style="padding:40px;font:13px Verdana">'
          '<p class="title2" align="center"><b>%s</b></p><p align="center">%s</p>'
          '<p align="center"><a href="index2.html">Back to the news page</a></p></body></html>')
open(OUT + '/missing-page.html', 'w').write(SIMPLE % ('Page not found', 'This page from the old site didn\'t survive. Sorry!'))
open(OUT + '/contact-removed.html', 'w').write(SIMPLE % ('Contact', 'The old e-mail addresses have been taken down from this archive.'))

LOG['wayback'] = sorted(LOG['wayback'])
json.dump(LOG, open('/tmp/oldph/log.json', 'w'), indent=1)
print('pages', len(done), 'lost images', len(LOG['lost_images']), 'missing pages', len(LOG['missing_pages']),
      'wayback', len(LOG['wayback']), 'emails removed', LOG['emails_removed'])
