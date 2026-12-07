"""Build old-ph/2004/ from the raw June 2004 Wayback captures in tools/wayback-2004/.

usage: py -I tools/build_2004.py            (run from the repo root)
Only old-ph/2004/ is rewritten; nothing else under old-ph/ is touched.
"""
import csv, html, os, re, shutil, urllib.parse

RAW = 'tools/wayback-2004'
OUT = 'old-ph/2004'
WB = 'https://web.archive.org/web/2004/'
SITE = re.compile(r'^https?://(www\.)?freeweb[sz]\.com(:80)?/pikap0w3r2/?', re.I)
LOST = '<span class="lost">[image lost to time]</span>'

# raw file, output page, title shown in the index, capture timestamp, original URL
PAGES = [
    ('root.html', 'home.html', 'Home (news, May 31 2004)', '20040602231615', 'http://www.freewebs.com/pikap0w3r2/'),
    ('index.htm', 'splash.html', 'Splash page', '20040620071038', 'http://www.freewebs.com/pikap0w3r2/index.htm'),
    ('About_Us.htm', 'about-us.html', 'About Us', '20040620000933', 'http://www.freewebs.com/pikap0w3r2/About%20Us.htm'),
    ('Awards_we_have_won.htm', 'awards.html', 'Awards We Have Won', '20040620014945', 'http://www.freewebs.com/pikap0w3r2/Awards%20we%20have%20won.htm'),
    ('Link_to_us.htm', 'link-to-us.html', 'Link To Us', '20040625083441', 'http://www.freewebs.com/pikap0w3r2/Link%20To%20Us.htm'),
    ('Lengendaries_Guide.htm', 'legendaries-guide.html', 'Ruby/Sapphire: Legendaries Guide', '20040620053211', 'http://www.freewebs.com/pikap0w3r2/Lengendaries%20Guide.htm'),
    ('Berries_Guide.htm', 'berries-guide.html', 'Ruby/Sapphire: Berries Guide', '20040629141214', 'http://www.freewebs.com/pikap0w3r2/Berries%20Guide.htm'),
    ('Breeding_Guide.htm', 'breeding-guide.html', 'Ruby/Sapphire: Breeding Guide', '20040620021113', 'http://www.freewebs.com/pikap0w3r2/Breeding%20Guide.htm'),
    ('Shinies_Guide.htm', 'shinies-guide.html', 'Ruby/Sapphire: Shinies Guide', '20040811144547', 'http://www.freewebs.com/pikap0w3r2/Shinies%20Guide.htm'),
    ('Breeding_Guide2.htm', 'breeding-guide-gs.html', 'Gold/Silver: Breeding Guide', '20040629141732', 'http://www.freewebs.com/pikap0w3r2/Breeding%20Guide2.htm'),
    ('TM_HM_List2.htm', 'tm-hm-list-gs.html', 'Gold/Silver: TM/HM List', '20040620070609', 'http://www.freewebs.com/pikap0w3r2/Tm%20Hm%20list2.htm'),
    ('POTM.htm', 'potm.html', 'Pokemon of the Month: Ditto', '20040620070928', 'http://www.freewebs.com/pikap0w3r2/POTM.htm'),
    ('FAQ.htm', 'faq.html', 'Anti Anti Pokemon: FAQ', '20040620042808', 'http://www.freewebs.com/pikap0w3r2/FAQ.htm'),
    ('Classification.htm', 'classification.html', 'Anti Anti Pokemon: Classification', '20040620082621', 'http://www.freewebs.com/pikap0w3r2/Classification.htm'),
    ('AP_Counters.htm', 'ap-counters.html', 'Anti Anti Pokemon: AP Counters', '20040625062915', 'http://www.freewebs.com/pikap0w3r2/AP%20Counters.htm'),
]


def key(name):
    name = urllib.parse.unquote(name.split('?')[0].split('#')[0]).rsplit('/', 1)[-1]
    return re.sub(r'[^a-z0-9]', '', re.sub(r'\.html?$', '', name.lower()))


LINKS = {key(p[4]): p[1] for p in PAGES if key(p[4])}
LINKS.update({'': 'home.html', 'index2': 'home.html', 'index': 'splash.html'})


def ext_for(data):
    for magic, ext in ((b'GIF8', '.gif'), (b'\x89PNG', '.png'), (b'\xff\xd8', '.jpg'), (b'BM', '.bmp')):
        if data.startswith(magic):
            return ext
    raise ValueError('not an image')


# ---------- images ----------
shutil.rmtree(OUT + '/images', ignore_errors=True)
os.makedirs(OUT + '/images')
IMAGES, used = {}, set()
with open(RAW + '/images.tsv', newline='', encoding='utf-8') as f:
    for row in csv.DictReader(f, delimiter='\t'):
        data = open(os.path.join(RAW, row['local_file']), 'rb').read()
        base = urllib.parse.unquote(row['original_url'].split('?')[0]).rsplit('/', 1)[-1]
        stem = re.sub(r'[^a-z0-9]+', '-', os.path.splitext(base)[0].lower()).strip('-') or 'img'
        if '?id=' in row['original_url']:
            stem = re.sub(r'[^a-z0-9]+', '-', row['original_url'].split('/')[2].lower()) + '-button'
        name = stem + ext_for(data)
        while name in used:
            name = '_' + name
        used.add(name)
        open(f'{OUT}/images/{name}', 'wb').write(data)
        IMAGES[urllib.parse.unquote(row['original_url']).lower()] = 'images/' + name

lost_images = {}


def fix_img(m, page):
    tag = m.group(0)
    src = re.search(r'src="([^"]*)"', tag, re.I)
    if not src:
        return tag  # "<IMG" inside the Link To Us page's copy-this-code text, not a real image
    url = urllib.parse.unquote(src.group(1)).lower() if src else ''
    if url in IMAGES:
        return tag[:src.start(1)] + IMAGES[url] + tag[src.end(1):]
    lost_images.setdefault(src.group(1) if src else '(none)', set()).add(page)
    return LOST


lost_links = {}


def fix_a(m, page):
    tag, href = m.group(0), m.group(3)
    h = href.strip()
    q = m.group(2)
    if urllib.parse.unquote(h).lower() in IMAGES:
        return m.group(1) + q + IMAGES[urllib.parse.unquote(h).lower()] + q + m.group(4)
    if 'WebzEdit' in h or h.startswith(('#', 'mailto:', 'javascript:')):
        return '<A>'
    if h == '' or SITE.match(h) or not re.match(r'^[a-z]+:', h, re.I):
        k = key(SITE.sub('', h.split('"')[0]))
        if h == '' and not re.match(r'\s*Home\s*<', m.string[m.end():m.end() + 12], re.I):
            return '<A>'  # blank links in the 2004 nav were simply not hooked up yet
        if k in LINKS:
            return m.group(1) + q + LINKS[k] + q + m.group(4)
        lost_links.setdefault(h, set()).add(page)
        return '<A title="This page was not archived in June 2004">'
    return m.group(1) + q + WB + h + q + m.group(4)


PRIVATE = re.compile(r'<P[^>]*>\s*(Birth Date|Age|Gender):.*?</P>\s*', re.I | re.S)
removed_private = []

for raw, out, title, ts, orig in PAGES:
    if not os.path.exists(f'{RAW}/{raw}'):  # About_Us.htm is not in git (personal details)
        print('raw capture missing, keeping existing', out)
        continue
    s = open(f'{RAW}/{raw}', encoding='cp1252', errors='replace').read()
    # junk: counters, scripts, the dead custom-cursor style, editor links
    s = re.sub(r'<!-- Begin Sparklit.*?End Sparklit Counter Code -->', '', s, flags=re.S)
    s = re.sub(r'<!-- Start FastOnlineUsers.*?End FastOnlineUsers.com -->', '', s, flags=re.S)
    s = re.sub(r'<SCRIPT\b.*?</SCRIPT>', '', s, flags=re.S | re.I)
    s = re.sub(r'<STYLE type=.?text/css.?>body, a:link[^<]*cursor[^<]*</STYLE>\s*', '', s, flags=re.I)
    s = re.sub(r"<style type='text/css'>body, a:link[^<]*cursor[^<]*</style>", '', s, flags=re.I)
    # privacy: birth dates, ages, genders of the site's young staff
    for pm in PRIVATE.finditer(s):
        removed_private.append((out, pm.group(1)))
    s = PRIVATE.sub('', s)
    s = re.sub(r'<IMG\b[^>]*>', lambda m: fix_img(m, out), s, flags=re.I)
    s = re.sub(r'(<A\b[^>]*?href=)(["\'])(.*?)\2([^>]*>)', lambda m: fix_a(m, out), s, flags=re.I)
    s = re.sub(r'<HEAD>', '<HEAD>\n<meta charset="utf-8">', s, count=1, flags=re.I)
    date = f'{ts[:4]}-{ts[4:6]}-{ts[6:8]}'
    bar = ('<div style="background:#336699;color:#fff;font:11px verdana;padding:3px 8px">'
           f'Pikachu\'s Hideaway, 2004 archive &middot; {html.escape(title)} &middot; captured {date} '
           f'(<a href="https://web.archive.org/web/{ts}/{orig}" style="color:#bccbdc">Wayback</a>) &middot; '
           '<a href="index.html" style="color:#bccbdc">2004 archive index</a> &middot; '
           '<a href="../index2.html" style="color:#bccbdc">back to the 2006 site</a></div>\n'
           '<style>.lost{display:inline-block;border:1px dashed #597795;color:#597795;'
           'font:10px verdana;padding:2px 4px;margin:2px}</style>\n')
    s = re.sub(r'(<BODY\b[^>]*>)', lambda m: m.group(1) + '\n' + bar, s, count=1, flags=re.I)
    open(f'{OUT}/{out}', 'w', encoding='utf-8', newline='\n').write(s)

# ---------- index ----------
items = '\n'.join(f'  <li><a href="{o}">{html.escape(t)}</a> <span class="d">({ts[:4]}-{ts[4:6]}-{ts[6:8]})</span></li>'
                  for _, o, t, ts, _ in PAGES)
open(f'{OUT}/index.html', 'w', encoding='utf-8', newline='\n').write(f'''<!DOCTYPE html>
<html><head><meta charset="utf-8"><title>Pikachu's Hideaway: the 2004 site</title>
<style>
body{{background:#000;color:#fff;font:12px verdana,sans-serif;margin:0;padding:20px}}
.box{{width:480px;margin:0 auto;border:1px solid #3399cc}}
.box h1{{background:#336699;font-size:13px;margin:0;padding:4px;text-align:center}}
.box div{{padding:8px;color:#bccbdc}}
a{{color:#bccbdc;text-decoration:none}} a:hover{{color:#597795;text-decoration:underline}}
.d{{color:#597795}}
</style></head>
<body>
<div class="box"><h1>The first Pikachu's Hideaway (2004)</h1><div>
<p>The first version of Pikachu's Hideaway, June 2004, recovered from the Wayback Machine.
The site was about a month old, hosted on Freewebs, with a black layout. The pages below are kept as they were,
minus counters and scripts. Images the archive never saved show a "lost to time" note, and links to pages it never
saved are plain text.</p>
<ul>
{items}
</ul>
<p>The Shinies Guide is the earliest copy the archive has (August 2004); its June capture is only a redirect.
The Pokemon Quiz page from June 2004 was empty and is left out.</p>
<p><a href="../index2.html">&laquo; Back to Pikachu's Hideaway (2006)</a></p>
</div></div>
</body></html>
''')

print('pages:', len(PAGES), 'images:', len(IMAGES))
print('removed for privacy:', removed_private)
print('lost images:')
for u, p in sorted(lost_images.items()):
    print('  ', u, sorted(p))
print('links to unarchived pages:')
for u, p in sorted(lost_links.items()):
    print('  ', u, sorted(p))
