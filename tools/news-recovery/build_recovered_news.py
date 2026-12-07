"""Add the 2004-2005 news posts recovered from the Wayback Machine to old-ph/.

usage: py -I tools/news-recovery/build_recovered_news.py      (run from the repo root)

Safe to re-run, and meant to be re-run after tools/build_oldph.py (which wipes old-ph/):
  * writes old-ph/indexnews<mon><yy>.html for each month that has recovered posts
  * renames indexnewsaugust05/06.html (which really hold December 2005/2006) to indexnewsdec05/06.html
  * updates the archive list and the intro note on old-ph/index3.html
Only the captures listed in CAPTURES are read, from source/ (copies of the Wayback downloads with
e-mail addresses removed); nothing is fetched.
"""
import html, os, re, urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = 'old-ph'
SITE = re.compile(r'^https?://(www\.)?freeweb[sz]\.com(:80)?/pikap0w3r2/?', re.I)
PLACEHOLDER = 'layout/placeholder-lost.svg'

# front-page captures, oldest first; a later capture's copy of a post wins (it has any later edits)
CAPTURES = ['20040806095126_index2.htm', '20040925032728_index2.htm', '20041229142750_index2.htm',
            '20050307141150_index2.htm', '20050526134141_index2.htm']
# only these months are added (the rest are already on old-ph)
WANT = {(2004, m) for m in range(7, 12)} | {(2005, m) for m in range(1, 6)}
MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September',
          'October', 'November', 'December']
SLUG = {1: 'jan', 2: 'feb', 3: 'mar', 4: 'april', 5: 'may', 6: 'jun', 7: 'jul', 8: 'aug',
        9: 'sept', 10: 'oct', 11: 'nov', 12: 'dec'}  # same spellings as the existing archive pages
FIX = {'Augest': 'August', 'Janurary': 'January', 'Feburary': 'February'}

HEAD = re.compile(r'(?:Pokemon News|Holiday Notice|Update|News):(?:&nbsp;|\s)*[^<]{0,150}?\s*/?\s*'
                  r'([A-Z][a-z]{2,9})\.? ?(\d{1,2}), ?(\d{4})', re.S)
SIG = re.compile(r'~?\s*Update(?:d)?\s+by:\s*(?:<[^>]+>\s*)*([A-Za-z0-9 _]+?)\s*(?=<|$)', re.I)
EMAIL = re.compile(r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}')


def local_files():
    pages, imgs = {}, {}
    for f in os.listdir(OUT):
        if f.endswith('.html'):
            pages[re.sub(r'[^a-z0-9]', '', f[:-5])] = f
    for root in (OUT + '/images', OUT + '/images/recovered'):
        for f in os.listdir(root):
            p = os.path.relpath(os.path.join(root, f), OUT).replace('\\', '/')
            base = re.sub(r'^[0-9a-f]{8}-', '', f.lower()) if root.endswith('recovered') else f.lower()
            imgs.setdefault(base, p)
    return pages, imgs


PAGES, IMGS = local_files()
LOG = {'lost': set(), 'wayback': set(), 'local_pages': set()}


def resolve(url, kind, ts):
    raw = html.unescape(url).strip()
    if raw.lower().startswith('mailto:'):
        return 'contact-removed.html'
    p = urllib.parse.urlparse(raw)
    base = urllib.parse.unquote(os.path.basename(p.path)).lower()
    if kind == 'img':
        if base in IMGS:
            return IMGS[base]
        LOG['lost'].add(raw)
        return None
    if SITE.match(raw) or not p.netloc:
        k = re.sub(r'[^a-z0-9]', '', os.path.splitext(base)[0])
        if k in PAGES:
            LOG['local_pages'].add(PAGES[k])
            return PAGES[k]
    full = raw if p.netloc else 'http://www.freewebs.com/pikap0w3r2/' + raw.lstrip('/')
    LOG['wayback'].add(full)
    return 'https://web.archive.org/web/%s/%s' % (ts, full)


def clean(frag, ts):
    frag = re.sub(r'</?p\b[^>]*>', '<br><br>', frag, flags=re.I)
    frag = re.sub(r'<(?!/?(?:a|img|br|b|strong|i|em|u)\b)[^>]*>', '', frag, flags=re.I)  # drop font/table/div/...

    def tag(m):
        t = m.group(0)
        name = re.match(r'<\s*/?\s*([a-z]+)', t, re.I).group(1).lower()
        if t.startswith('</'):
            return '</%s>' % {'strong': 'b', 'em': 'i'}.get(name, name)
        if name == 'br':
            return '<br>'
        if name in ('b', 'strong', 'i', 'em', 'u'):
            return '<%s>' % {'strong': 'b', 'em': 'i'}.get(name, name)
        attr = 'src' if name == 'img' else 'href'
        v = re.search(attr + r'''\s*=\s*("([^"]*)"|'([^']*)'|([^\s>"']+))''', t, re.I)
        val = next((g for g in v.groups()[1:] if g is not None), '') if v else ''
        new = resolve(val, 'img' if name == 'img' else 'link', ts)
        if name == 'img':
            if new is None:
                return '<img class="lost" src="%s" title="This image was hosted elsewhere and is lost">' % PLACEHOLDER
            return '<img src="%s">' % html.escape(new, quote=True)
        return '<a href="%s">' % html.escape(new, quote=True)
    frag = re.sub(r'<[^>]*>?', tag, frag)
    frag = EMAIL.sub('[e-mail removed]', frag)
    frag = re.sub(r'\s+', ' ', frag)
    frag = re.sub(r'(?:\s*<br>\s*){3,}', '<br><br>', frag)
    # drop closing tags with no opener (left over from the header cut); close any left open
    out, stack = [], []
    for part in re.split(r'(</?(?:a|b|i|u)\b[^>]*>)', frag):
        m = re.match(r'<(/?)(a|b|i|u)\b', part)
        if not m:
            out.append(part)
        elif not m.group(1):
            stack.append(m.group(2))
            out.append(part)
        elif m.group(2) in stack:
            while stack:
                t = stack.pop()
                out.append('</%s>' % t)
                if t == m.group(2):
                    break
    frag = ''.join(out) + ''.join('</%s>' % t for t in reversed(stack))
    frag = re.sub(r'^(?:\s*<br>\s*)+|(?:\s*<br>\s*)+$', '', frag)
    return frag.strip()


def posts_in(fname):
    ts = fname[:14]
    doc = open(os.path.join(HERE, 'source', fname), encoding='latin-1').read()
    ms = list(HEAD.finditer(doc))
    for i, m in enumerate(ms):
        mon = FIX.get(m.group(1), m.group(1))
        date = (int(m.group(3)), MONTHS.index(mon) + 1, int(m.group(2)))
        head = re.sub(r'\s+', ' ', html.unescape(m.group(0)).replace('\xa0', ' ')).strip()
        end = ms[i + 1].start() if i + 1 < len(ms) else len(doc)
        seg = doc[m.end():end]
        seg = re.sub(r'^[^<]*', '', seg)  # rest of the header text
        s = SIG.search(seg)
        if not s:
            raise SystemExit('no signature after %r in %s' % (head, fname))
        body = clean(seg[:s.start()], ts)
        yield date, head, body, s.group(1).strip(), ts


posts = {}
for c in CAPTURES:
    for date, head, body, who, ts in posts_in(c):
        if date[:2] in WANT:
            posts[(date, head.split(':', 1)[1][:12])] = (date, head, body, who, ts)

nov = open(os.path.join(OUT, 'indexnewsnov05.html'), encoding='utf-8').read()
TOP = nov[:nov.index('<!-- do not edit above -->') + len('<!-- do not edit above -->')]
BOTTOM = nov[nov.index('<p align="center"><b>.::</b>&nbsp;<a href="index3.html">'):]

bymonth = {}
for p in posts.values():
    bymonth.setdefault(p[0][:2], []).append(p)
written = []
for (y, m), ps in sorted(bymonth.items()):
    ps.sort(key=lambda p: p[0], reverse=True)
    caps = sorted({p[4] for p in ps})
    note = ('<p align="center"><i>The %s archive was never saved on the old site. These posts were recovered in 2026 from '
            'Wayback Machine snapshots of the front page (%s).</i></p>' % ('%s %d' % (MONTHS[m - 1], y), ', '.join(
                '<a href="https://web.archive.org/web/%s/http://www.freewebs.com/pikap0w3r2/index2.htm">%s</a>'
                % (c, '%s %d, %s' % (MONTHS[int(c[4:6]) - 1], int(c[6:8]), c[:4])) for c in caps)))
    body = ['\n      <p class="title2" align="center"><b>.:: News %s %d ::.</b></p>' % (MONTHS[m - 1], y),
            '      ' + note, '      <font size="1">']
    for date, head, text, who, ts in ps:
        body += ['      <p><b>%s</b></p>' % html.escape(head, quote=False),
                 '      <p align="left">%s</p>' % text,
                 '      <p align="left">Update by: <b>%s</b><br>' % html.escape(who),
                 '      <br>',
                 '      --------------------------------------------------------------------</p>']
    name = 'indexnews%s%02d.html' % (SLUG[m], y % 100)
    open(os.path.join(OUT, name), 'w', encoding='utf-8', newline='\n').write(TOP + '\n'.join(body) + '\n      ' + BOTTOM)
    written.append((y, m, name, len(ps)))

# the old site's "August" archive files really hold December's news
for a, b in (('indexnewsaugust05.html', 'indexnewsdec05.html'), ('indexnewsaugust06.html', 'indexnewsdec06.html')):
    if os.path.exists(os.path.join(OUT, a)):
        os.replace(os.path.join(OUT, a), os.path.join(OUT, b))

# index3: intro note and archive list
p3 = os.path.join(OUT, 'index3.html')
s = open(p3, encoding='utf-8').read()
OLD = 'However archived news has only been recorded back to September 2005. </p>'
NEW = ('However archived news has only been recorded back to September 2005. Some older news posts from 2004 and 2005 '
       'were recovered in 2026 from Wayback Machine snapshots of the front page, and are listed below too. </p>')
if OLD in s:
    s = s.replace(OLD, NEW)


def item(href, label):
    return ('      <p align="center"><b>.::<a href="%s" style="text-decoration: none;"> %s</a> ::.</b></p>' % (href, label))


start = s.index('<p class="title2" align="center"><b>.:: 2007 ::.</b></p>')
end = s.index('</div>', start)
lines = ['<p class="title2" align="center"><b>.:: 2007 ::.</b></p>',
         item('indexnewsfeb07.html', 'February 2007'),
         item('indexnewsjan07.html', 'January 2007'),
         '      <p class="title2" align="center"><b>.:: 2006 ::.</b></p>',
         item('indexnewsdec06.html', 'December 2006'),
         item('indexnewsnov06.html', 'November 2006'),
         item('indexnewsoct06.html', 'October 2006'),
         '      <p align="center"><b>.:: September 2006 (No Updates) ::.</b></p>',
         item('missing-page.html', 'August 2006')]
lines += [item('indexnews%s06.html' % SLUG[m], '%s 2006' % MONTHS[m - 1]) for m in range(7, 0, -1)]
lines += ['      <p class="title2" align="center"><b>.:: 2005 ::.</b></p>',
          item('indexnewsdec05.html', 'December 2005'),
          item('indexnewsnov05.html', 'November 2005'),
          item('indexnewsoct05.html', 'October 2005'),
          item('indexnewssept05.html', 'September 2005')]
for y in (2005, 2004):
    if y == 2004:
        lines.append('      <p class="title2" align="center"><b>.:: 2004 ::.</b></p>')
    lines += [item(n, '%s %d' % (MONTHS[m - 1], yy)) for yy, m, n, _ in sorted(written, reverse=True) if yy == y]
s = s[:start] + '\n'.join(lines) + '\n    ' + s[end:]
open(p3, 'w', encoding='utf-8', newline='\n').write(s)

for y, m, n, k in written:
    print('%s  %d posts' % (n, k))
print('posts', len(posts), '| lost images', len(LOG['lost']), '| links to old-ph pages', sorted(LOG['local_pages']))
print('wayback links', sorted(LOG['wayback']))
print('lost images', sorted(LOG['lost']))
