#!/usr/bin/env python3
"""Rebuild Pikachu's Hideaway (2008-2010 PHP site) as a static HTML site."""
import os, re, sys, shutil, html, unicodedata, posixpath, datetime, json
from urllib.parse import unquote, quote

SRC = sys.argv[1]
OUT = sys.argv[2]
LOG = {'missing': {}, 'php_left': [], 'placeholders': {}, 'wayback': set()}

# ---------------------------------------------------------------- mapping
SPECIAL_DIRS = {
    'Pokémon 101': 'pokemon-101', 'Pokémon Games': 'games',
    'Fan Submission': 'fan-submissions', 'Fun and Free Stuff': 'fun-stuff',
    'WebmasterIT Help': 'it-help', 'WebmasterIT Help': 'it-help',
    'siteimages': 'images', 'DiamonPearlPlatinum': 'diamond-pearl-platinum',
    'FireRedLeafGreen': 'firered-leafgreen', 'HeartGoldSoulSilver': 'heartgold-soulsilver',
    'RubySapphireEmerald': 'ruby-sapphire-emerald', 'Fan_Art_Images': 'fan-art',
    'PHO Member Images': 'member-images', 'Forgotten Oasis': None,  # flattened
}
EXCLUDE_DIRS = {'fnews', 'trash', 'lightbox', 'contact_form', 'maps_files', 'includes'}
EXCLUDE_FILES = {'Thumbs.db', 'Icon', 'Icon\uf00d', 'TEMPLATE.php', 'index3.php', 'oldtwittercode.php',
                 'aboutme2.php', 'install.lock', '.DS_Store'}
EXCLUDE_REL = {'Pokémon Games/aboutme.php', 'Mood Icons/Mood Icons\uf00d'}
PAGE_RENAME = {'index2.php': 'home.html'}


def slug(s):
    s = s.replace('', '-')
    s = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode()
    s = re.sub(r'[\s_]+', '-', s.strip()).lower()
    s = re.sub(r'[^a-z0-9.\-]', '', s)
    return re.sub(r'-+', '-', s)


def dest_for(rel):
    parts = rel.split('/')
    out = []
    for d in parts[:-1]:
        if d in SPECIAL_DIRS:
            if SPECIAL_DIRS[d] is None:
                continue
            out.append(SPECIAL_DIRS[d])
        else:
            out.append(slug(d))
    name = parts[-1]
    if name in PAGE_RENAME and len(parts) == 1:
        name = PAGE_RENAME[name]
    else:
        base, ext = os.path.splitext(name)
        ext = ext.lower()
        if ext in ('.php', '.htm'):
            ext = '.html'
        name = slug(base) + ext
    return '/'.join(out + [name])


files = {}   # src rel -> dest rel
for d, dirs, fs in os.walk(SRC):
    reld = os.path.relpath(d, SRC)
    reld = '' if reld == '.' else reld
    dirs[:] = [x for x in dirs if x not in EXCLUDE_DIRS and not (reld == 'splashes' and False)]
    for f in fs:
        rel = f if not reld else reld + '/' + f
        if f in EXCLUDE_FILES or rel in EXCLUDE_REL or f.lower().endswith(('.rtf', '.db')) or os.path.getsize(os.path.join(d, f)) == 0:
            continue
        if reld.startswith('splashes') and f.endswith('_header.txt'):
            continue
        files[rel] = dest_for(rel)
# splash pages get flattened names
for rel in list(files):
    if rel.startswith('splashes/') and rel.endswith('.php'):
        files[rel] = 'splashes/' + slug(os.path.splitext(os.path.basename(rel))[0]) + '.html'
    elif rel.startswith('splashes/'):
        files[rel] = 'splashes/' + slug(os.path.basename(rel))
files['index.php'] = 'index.html'
for k in list(files):
    if k.startswith('Fun and Free Stuff/layout') and k.endswith('.htm'):
        files[k] = files[k].replace('.html', '-demo.html')

# extra generated files
GEN = {'missing-page.html', 'contact-sent.html'}

# collisions
seen = {}
for s, t in files.items():
    if t.lower() in seen:
        print('COLLISION', s, seen[t.lower()], t)
    seen[t.lower()] = s

by_rel = {s.lower(): t for s, t in files.items()}
by_base = {}
for s, t in files.items():
    by_base.setdefault(os.path.basename(s).lower(), []).append(t)
    by_base.setdefault(os.path.basename(t).lower(), []).append(t)
# alias names: some links use .php names for pages that now live elsewhere
by_base['index2.php'] = ['home.html']
by_base['index.php'] = ['index.html']
by_base['dark_splash_footer.png'] = ['splashes/dark-storm-footer.png']
for g in ['layout/site.js', 'images/placeholder-lost.svg', 'missing-page.html']:
    by_rel[g] = g
for f in os.listdir(os.path.join(SRC, 'fnews/smillies')):
    by_rel['images/smilies/' + f.lower()] = 'images/smilies/' + f

LIVE_HOSTS = ('bulbapedia.bulbagarden.net', 'serebii.net', 'gamefaqs.com', 'youtube.com',
              'dragonflycave.com', 'w3schools.com', 'nintendo.com', 'ubuntu.com',
              'gparted.sourceforge.net', 'nch.com.au', 'pokemonelite2000.com', 'wikipedia.org',
              'web.archive.org', 'pokedexonline.com', 'gamingtarget.com', 'twitter.com', 'hsus.org',
              'mozilla.org', 'apple.com', 'linux.org', 'microsoft.com', 'google.com')
OWN_HOSTS = ('pikachushideaway.com', 'pikachushideaway.pichusworld.net')
DEAD_IMG_HOSTS = ('photobucket.com', 'imageshack.us')

IMG_EXT = ('.png', '.jpg', '.jpeg', '.gif', '.bmp', '.svg')


def relpath(target, page):
    return posixpath.relpath(target, posixpath.dirname(page) or '.')


def resolve_internal(path, page_src):
    """Return dest rel path or None."""
    p = unquote(path).replace('\\', '/')
    cands = []
    srcdir = posixpath.dirname(page_src)
    if not p.startswith('/'):
        cands.append(posixpath.normpath(posixpath.join(srcdir, p)))
    q = re.sub(r'^(\./|\.\./|/)+', '', p)
    cands.append(posixpath.normpath(q))
    for c in cands:
        if c.lower() in by_rel:
            return by_rel[c.lower()]
    base = posixpath.basename(q).lower()
    opts = by_base.get(base)
    if not opts:
        # some links have spaces cut off etc.
        return None
    if len(opts) == 1:
        return opts[0]
    # prefer the one whose folder words appear in the link
    parts = [slug(x) for x in q.lower().split('/')[:-1]]
    best = max(opts, key=lambda o: sum(1 for x in parts if x and x in o))
    return best


PLACEHOLDER = 'images/placeholder-lost.svg'


def rewrite_url(url, page_src, page_dest, kind):
    """kind: 'img' or 'link'. Returns new url (or None to signal placeholder image)."""
    u = html.unescape(url.strip())
    if not u or u.startswith(('#', 'mailto:', 'javascript:', 'data:')):
        return url
    m = re.match(r'(?i)https?://([^/]+)(/[^#?]*)?([?#].*)?$', u)
    if m:
        host = m.group(1).lower()
        if any(host.endswith(h) for h in OWN_HOSTS):
            u = (m.group(2) or '/') + (m.group(3) or '')
            if u in ('/', ''):
                return relpath('home.html', page_dest)
        elif kind == 'img':
            if any(host.endswith(h) for h in LIVE_HOSTS):
                return url
            # a hotlinked copy of an image we still have locally?
            b = posixpath.basename(m.group(2) or '')
            for cand in (b, re.sub(r'[a-z]{2}\d(\.\w+)$', r'\1', b)):
                t = resolve_internal(cand, page_src) if cand else None
                if t and t.lower().endswith(IMG_EXT):
                    return quote(relpath(t, page_dest))
            LOG['placeholders'][u] = page_src
            return None
        elif any(host.endswith(h) for h in LIVE_HOSTS):
            return url
        else:
            LOG['wayback'].add(host)
            return 'https://web.archive.org/web/2010/' + u
    frag = ''
    mm = re.match(r'([^?#]*)([?#].*)?$', u)
    path, frag = mm.group(1), mm.group(2) or ''
    if frag.startswith('?'):
        frag = re.sub(r'^\?[^#]*', '', frag)
    if not path:
        return url
    if path.startswith('old-ph/'):
        # the restored Old PH lives outside SRC: a site-root path, made relative to this page
        return quote(relpath(path, page_dest)) + frag
    t = resolve_internal(path, page_src)
    if t is None:
        LOG['missing'].setdefault(path, set()).add(page_src)
        if kind == 'img' or path.lower().endswith(IMG_EXT):
            return None
        if path.lower().endswith(('.php', '.htm', '.html')):
            return relpath('missing-page.html', page_dest)
        return url
    return quote(relpath(t, page_dest)) + frag


ATTR_RE = re.compile(r'''(?is)(\b(?:href|src|background|action)\s*=\s*)("[^"]*"|'[^']*'|[^\s>]+)''')
CSSURL_RE = re.compile(r'''(?i)url\(\s*(['"]?)([^'")]+)\1\s*\)''')
IMG_TAG_RE = re.compile(r'(?is)<img\b[^>]*>')


def rewrite_html(text, page_src, page_dest):
    def img_sub(m):
        tag = m.group(0)
        sm = re.search(r'''(?is)\bsrc\s*=\s*("[^"]*"|'[^']*'|[^\s>]+)''', tag)
        if not sm:
            return tag
        raw = sm.group(1).strip('"\'')
        new = rewrite_url(raw, page_src, page_dest, 'img')
        if new is None:
            ph = relpath(PLACEHOLDER, page_dest)
            tag = tag[:sm.start(1)] + '"%s"' % ph + tag[sm.end(1):]
            tag = re.sub(r'(?is)\s(alt|title)\s*=\s*("[^"]*"|\'[^\']*\'|[^\s>]+)', '', tag)
            tag = tag.replace('<img', '<img class="lost" alt="Image lost to time" title="This image was hosted elsewhere and has been lost (originally %s)"' % html.escape(raw, quote=True), 1)
            return tag
        return tag[:sm.start(1)] + '"%s"' % new + tag[sm.end(1):]
    text = IMG_TAG_RE.sub(img_sub, text)

    def attr_sub(m):
        name = m.group(1).lower().split('=')[0].strip()
        raw = m.group(2)
        val = raw.strip('"\'')
        if name == 'src':
            return m.group(0)  # handled above (img) or script/iframe left as-is
        kind = 'img' if name == 'background' else 'link'
        new = rewrite_url(val, page_src, page_dest, kind)
        if new is None:
            new = ''
        return m.group(1) + '"%s"' % new
    text = ATTR_RE.sub(attr_sub, text)

    def css_sub(m):
        new = rewrite_url(m.group(2), page_src, page_dest, 'img')
        if new is None:
            return 'none'
        return 'url("%s")' % new
    text = CSSURL_RE.sub(css_sub, text)
    # links that point straight at a lost image get the placeholder too
    return text


def read_text(path):
    b = open(path, 'rb').read()
    try:
        return b.decode('utf-8')
    except UnicodeDecodeError:
        return b.decode('cp1252', errors='replace')


# ---------------------------------------------------------------- news
def build_news():
    nd = os.path.join(SRC, 'fnews/news')
    smil = {}
    for line in read_text(os.path.join(SRC, 'fnews/smillies.php')).splitlines()[1:]:
        f = line.split('|<|')
        if len(f) >= 3:
            smil[f[1]] = f[2]
    posts = []
    for fn in os.listdir(nd):
        if not re.match(r'news\.\d+\.php$', fn):
            continue
        lines = read_text(os.path.join(nd, fn)).splitlines()[1:]
        if not lines:
            continue
        f = lines[0].split('|<|')
        if f[3].strip() == 'Welcome to Fusion News!':
            continue
        comments = []
        for c in lines[1:]:
            cf = c.split('|<|')
            if len(cf) >= 6:
                comments.append({'text': cf[2], 'name': cf[3], 'ts': int(cf[5])})
        posts.append({'news': f[0], 'full': f[1], 'author': f[2], 'subject': f[3].strip(),
                      'ts': int(f[6]), 'comments': comments})
    posts.sort(key=lambda p: -p['ts'])
    used_smilies = set()

    def bb(t):
        t = t.replace('&br;', '<br>\n')
        t = re.sub(r'(?is)\[url=([^\]]+)\](.*?)\[/url\]', r'<a href="\1">\2</a>', t)
        t = re.sub(r'(?is)\[url\](.*?)\[/url\]', r'<a href="\1">\1</a>', t)
        t = re.sub(r'(?is)\[img\](.*?)\[/img\]', r'<img src="\1" alt="">', t)
        for tag, h in (('b', 'strong'), ('i', 'em'), ('s', 's'), ('u', 'u')):
            t = re.sub(r'(?is)\[%s\](.*?)\[/%s\]' % (tag, tag), r'<%s>\1</%s>' % (h, h), t)
        for code in sorted(smil, key=len, reverse=True):
            if code in t and code.startswith(':') and len(code) > 2:
                used_smilies.add(smil[code])
                t = t.replace(code, '<img class="smiley" src="images/smilies/%s" alt="%s">' % (smil[code], html.escape(code)))
        return t

    out = []
    for p in posts:
        d = datetime.datetime.fromtimestamp(p['ts'], datetime.timezone.utc)
        out.append('<div class="newspost">')
        out.append('<p class="title2">%s</p>' % p['subject'])
        out.append('<p class="newsmeta">Posted by %s on %s</p>' % (p['author'], d.strftime('%B %-d, %Y')))
        out.append('<p>%s</p>' % bb(p['news'] + (('<br>' + p['full']) if p['full'] else '')))
        if p['comments']:
            out.append('<div class="comments"><p class="newsmeta">%d comment%s</p>' % (len(p['comments']), '' if len(p['comments']) == 1 else 's'))
            for c in p['comments']:
                cd = datetime.datetime.fromtimestamp(c['ts'], datetime.timezone.utc)
                out.append('<blockquote><strong>%s</strong> <span class="newsmeta">(%s)</span><br>%s</blockquote>' % (
                    html.escape(html.unescape(c['name'])), cd.strftime('%b %-d, %Y'), bb(c['text'])))
            out.append('</div>')
        out.append('</div>')
    return '\n'.join(out), used_smilies, len(posts)


# ---------------------------------------------------------------- template
AFFILIATES = [
    ('...In a Pokémon World', 'http://www.kimsites.net/pokemon/index.html'),
    ("Eevee's HQ", 'http://www.eeveeshq.com'),
    ("Eevee's Mansion", 'http://em.jenviousity.com/index.php'),
    ('Eevee Valley', 'http://eevee-valley.eeveeshq.com/'),
    ('Floatzel.net', 'http://www.floatzel.net'),
    ('Flygon Hollow', 'http://flygon-hollow.co.cc/'),
    ("Nick's Pokémon Site", 'http://pokemonfan18.wingsketcher.com'),
    ("Pikachu's Corner", 'http://pikachuscorner.x10hosting.com/Index.php'),
    ('Piplup Princess', 'http://piplup-princess.freehostia.com/'),
    ('Pokémon Battle Dome', 'http://pokedome.co.cc/'),
    ('PokeSource', 'http://pokesource.eeveeshq.com'),
    ('Shadow Pokes', 'http://www.shadowpokes.eeveeshq.com/'),
    ('Suta Raito', 'http://suta-raito.com/'),
    ('The Cave of Dragonflies', 'http://www.dragonflycave.com/'),
    ('The Sun Shrine', 'http://sunshrine.eeveeshq.com'),
    ("Umbreon's Palace", 'http://www.umbreonspalace.theforestmanor.com/'),
]

AFF_IMG = {'...In a Pokémon World': 'inapkmnworld.gif', "Eevee's HQ": 'eeveeshq.png', "Eevee's Mansion": 'eeveesmansion.jpg', 'Eevee Valley': 'eeveevalley.png', 'Floatzel.net': 'floatzel.net.gif', 'Flygon Hollow': 'flygonhollow.png', "Nick's Pokémon Site": 'nickpkmnsite.png', "Pikachu's Corner": 'pikachuscorner.png', 'Piplup Princess': 'piplupprincess.jpg', 'Pokémon Battle Dome': 'pkmnbattledome.png', 'PokeSource': 'pokesource.png', 'Shadow Pokes': 'shadowpokes.png', 'Suta Raito': 'sutaratio.gif', 'The Cave of Dragonflies': 'tcod.gif', 'The Sun Shrine': 'sunshrine.png', "Umbreon's Palace": 'umbreonpalace.png'}

MENU = [
    ('Site', [('index.php', 'Splash'), ('index2.php', 'Home'), ('aboutme.php', 'About Me'),
              ('affiliate.php', 'Affiliate'), ('contactme.php', 'Contact Me'), ('credits.php', 'Credits'),
              ('faq.php', 'FAQ'), ('linktous.php', 'Link to Us'), ('myfriendcodes.php', 'My Friend Codes'),
              ('programs_software_used.php', 'Programs Used'), ('sitehistory.php', 'Site History')]),
    ('Pokémon 101', [('aapokemonindex.php', 'Anti-Anti-Pokémon'), ('history.php', 'History'),
                     ('rantsandraves.php', 'Rants and Raves'), ('pokeballs.php', 'The Poké Ball'),
                     ('whatispokemon.php', 'What is Pokémon?')]),
    ('Pokémon Games', [('gamemechanics.php', 'Game Mechanics'), ('hgssindex.php', 'Heart Gold/Soul Silver'),
                       ('dpptindex.php', 'Diamond/Pearl/Platinum'), ('mysdun2index.php', 'Mystery Dungeon Time/Darkness/Sky'),
                       ('mysdun1index.php', 'Mystery Dungeon Red/Blue'), ('frlgindex.php', 'Fire Red/Leaf Green'),
                       ('rseindex.php', 'Ruby/Sapphire/Emerald'), ('gscindex.php', 'Gold/Silver/Crystal'),
                       ('rbyindex.php', 'Red/Blue/Yellow')]),
    ('Fan Submission', [('fanart.php', 'Fan Art'), ('fanfiction.php', 'Fan Fiction'), ('myfanfiction.php', 'My Fiction')]),
    ('Fun and Free Stuff', [('freebanners.php', 'Free Banners'), ('freelayouts.php', 'Free Layouts'),
                            ('nintendoworld.php', 'Nintendo World NYC'), ('traineroath.php', 'Pokémon Trainer Oath'),
                            ('skatingpikachu.php', 'Skating Pikachu'), ('updatehumor.php', 'Update Humor')]),
    ('Webmaster/IT Help', [('citingsources.php', 'Citing Sources'), ('dos101.php', 'DOS 101'),
                           ('doscommands.php', 'DOS Commands'), ('dswifiguide.php', 'DS Wi-Fi Guide'),
                           ('dualbootlinux.php', 'Dual Boot Vista/Linux'), ('linux101.php', 'Linux 101'),
                           ('linuxterminology.php', 'Linux Terminology'), ('mac101.php', 'Mac 101'),
                           ('rmdualbootconfig.php', 'Removing Dual Boot'), ('webmastertips.php', 'Webmaster Tips')]),
    ('Archives', [('old-ph/index.html', 'Old Pikachu&#x27;s Hideaway (2005&ndash;2007)')]),
]

MARQUEE = ("Hello and welcome to Pikachu's Hideaway! &nbsp;&#9733;&nbsp; Pikachu's Hideaway was developed on a "
           "Macintosh using freeware such as OpenOffice.org and FileZilla FTP! &nbsp;&#9733;&nbsp; Did you know "
           "Pikachu's Hideaway was viewed in over 65 countries worldwide, in places such as all of Western Europe "
           "and many parts of Far East Asia? (Source: Google Analytics, February 2009) &nbsp;&#9733;&nbsp; "
           "This is a restored copy of the site as it looked around 2009&ndash;2010. &nbsp;&#9733;&nbsp; Clio")


MENU_TITLES = {'old-ph/index.html': 'Pikachu&#x27;s Hideaway, 2005&ndash;2007'}


def header_html(title):
    menu = []
    for cat, items in MENU:
        menu.append('<p class="category">%s</p>\n<ul>' % cat)
        for href, label in items:
            tip = MENU_TITLES.get(href)
            attr = ' title="%s"' % tip if tip else ''
            menu.append('<li><a href="%s"%s>%s</a></li>' % (href, attr, label))
        menu.append('</ul>')
    return '''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>%s</title>
<meta name="description" content="Pikachu's Hideaway: a Pokémon fan site from 2004-2010, restored. Game guides, fan art, fan fiction and more.">
<link rel="icon" href="siteimages/browsericon.gif">
<link href="layout/styles/forgottenoasis.css" rel="stylesheet">
</head>
<body>
<a class="skip" href="#leftmenu">Skip to menu</a>
<div id="layout">
<div id="container">
<div id="leftcontainer">
<div id="content">
<p class="marquee"><marquee scrolldelay="100">%s</marquee></p>
<!-- START content -->
''' % (html.escape(title), MARQUEE), '\n'.join(menu)


def footer_html(menu_html):
    affs = '\n'.join('<a class="nav affie" target="_blank" rel="noopener" data-img="%s" href="%s">%s</a><br>' % (
        AFF_IMG[n], u, html.escape(n)) for n, u in AFFILIATES)
    return '''
<!-- END content -->
</div>
<nav id="leftmenu" aria-label="Site menu">
%s
</nav>
</div>
<aside id="rightmenu">
<p class="category">Affiliates</p>
<img id="affie-button" data-base="siteimages/Buttons/Affiliates/" src="siteimages/Buttons/hover.jpg" width="88" height="31" alt=""><br><br>
%s
<p class="affie-note">Most of these sites are gone now; links open archived copies.</p>
<p class="category">Partner Sites</p>
<ul>
<li><a target="_blank" rel="noopener" href="http://pichusworld.net"><img src="siteimages/Buttons/Affiliates/pichusworld.gif" alt="Pichu's World"></a></li>
<li><a target="_blank" rel="noopener" href="http://pokedexonline.com/index.php"><img src="siteimages/Buttons/Affiliates/pokedexonline.gif" alt="Pokédex Online"></a></li>
</ul>
<p class="category">Clubs</p>
<ul>
<li><a target="_blank" rel="noopener" href="http://www.witch-hunter.net/pikachu/"><img src="siteimages/Buttons/100x50-3.gif" alt="Pikachu fan club"></a></li>
</ul>
</aside>
</div>
<div id="footer">
<p>All written content is &copy; Pikachu's Hideaway 2010 to its respective owners, unless otherwise stated. Previous Pikachu's Hideaway content (versions 1.0, 2.0, 3.0, 4.0, and 5.0) is &copy; Pikachu's Hideaway 2004-2007 to Clio and Pinkie. Pikachu's Hideaway is a fan site for Pok&eacute;mon and is not affiliated with Nintendo or Game Freak. Pok&eacute;mon is &copy; Nintendo/Game Freak 1995-2010. Apple, Mac, OS X, Mac software, and the Apple logo are trademarks of Apple.</p>
<p>Layout created by <a href="http://pichusworld.net">Pinkie Pichu</a> (based on <a href="http://www.dragonflycave.com">Butterfree's template</a>). Restored in 2026.</p>
</div>
</div>
<script src="@@ROOT@@layout/site.js"></script>
</body>
</html>
''' % (menu_html, affs)


# ---------------------------------------------------------------- page processing
AGE_RE = re.compile(r'(?is)<\?php\s*function dateDiff.*?\?>')
INCLUDE_RE = re.compile(r'''(?is)<\?php\s+include\s*\(\s*["']([^"']+)["']\s*\)\s*;\s*\?>''')
FORM_RE = re.compile(r'(?is)<form\b.*?</form>')


def first_title(text):
    m = re.search(r'(?is)<p class="title2?">(.*?)</p>', text)
    if m:
        t = re.sub(r'<[^>]+>', '', m.group(1)).strip()
        if t:
            return t
    return None


def process_php(rel, news_html):
    text = read_text(os.path.join(SRC, rel))
    dest = files[rel]

    def age(m):
        return '20 years old, and proud to be a Pokémon fan!' if 'years old' in m.group(0) else '20'
    text = AGE_RE.sub(age, text)
    text = text.replace('href="a href="', 'href="')
    # Flash-era YouTube embeds -> modern iframe embeds
    text = re.sub(r'(?is)<object[^>]*>.*?youtube\.com/v/([\w-]{11}).*?</object>',
                  r'<iframe class="video" width="425" height="344" src="https://www.youtube-nocookie.com/embed/\1" title="YouTube video" allowfullscreen loading="lazy"></iframe>', text)
    text = re.sub(r'(?i)<\?php\s+include\s*\(\s*"fnews/news.php"\s*\)\s*;\s*\?>', lambda m: news_html, text)
    uses_layout = False

    def inc(m):
        nonlocal uses_layout
        path = m.group(1)
        b = os.path.basename(path)
        if b == 'header.txt':
            uses_layout = True
            return '@@HEADER@@'
        if b == 'footer.txt':
            return '@@FOOTER@@'
        # find included file anywhere (splash headers etc.)
        for d, _, fs in os.walk(SRC):
            if b in fs and 'trash' not in d:
                return read_text(os.path.join(d, b))
        LOG['missing'].setdefault(path, set()).add(rel)
        return ''
    text = INCLUDE_RE.sub(inc, text)
    if rel == 'contactme.php':
        text = FORM_RE.sub('<div class="notice">The old contact form was powered by a PHP mail script and is switched off in this restored copy.</div>', text)
    left = re.findall(r'(?s)<\?.*?\?>', text)
    if left:
        LOG['php_left'].append((rel, [x[:60] for x in left]))
        text = re.sub(r'(?s)<\?.*?\?>', '', text)
    if uses_layout:
        title = first_title(text)
        full = ("%s - Pikachu's Hideaway" % title) if title else "Pikachu's Hideaway"
        head, menu = header_html(full)
        text = text.replace('@@HEADER@@', head).replace('@@FOOTER@@', footer_html(menu))
    else:
        text = fix_legacy_head(text)
    out = rewrite_html(text, rel, dest)
    root = posixpath.relpath('.', posixpath.dirname(dest) or '.')
    out = out.replace('@@ROOT@@', '' if root == '.' else root + '/')
    return out, dest


def fix_legacy_head(text):
    text = re.sub(r'(?i)<meta[^>]*charset=[^>]*>', '<meta charset="utf-8">', text)
    if '<meta charset="utf-8">' not in text:
        text = re.sub(r'(?i)<head>', '<head>\n<meta charset="utf-8">', text, count=1)
    text = re.sub(r'(?i)<meta[^>]*name="?keywords"?[^>]*>', '', text)
    if 'viewport' not in text:
        text = text.replace('<meta charset="utf-8">', '<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1">', 1)
    return text


# ---------------------------------------------------------------- run
if os.path.exists(OUT):
    shutil.rmtree(OUT)
os.makedirs(OUT)
news_html, used_smilies, nposts = build_news()
pages = 0
for rel, dest in sorted(files.items()):
    outp = os.path.join(OUT, dest)
    os.makedirs(os.path.dirname(outp) or OUT, exist_ok=True)
    low = rel.lower()
    if rel == 'index.php':
        continue
    if low.endswith('.php'):
        text, dest = process_php(rel, news_html)
        open(outp, 'w', encoding='utf-8').write(text)
        pages += 1
    elif low.endswith(('.htm', '.html')):
        text = fix_legacy_head(read_text(os.path.join(SRC, rel)))
        open(outp, 'w', encoding='utf-8').write(rewrite_html(text, rel, dest))
        pages += 1
    elif low.endswith('.css'):
        text = read_text(os.path.join(SRC, rel))
        open(outp, 'w', encoding='utf-8').write(rewrite_html(text, rel, dest))
    elif low.endswith('.txt'):
        continue
    else:
        shutil.copyfile(os.path.join(SRC, rel), outp)

# ---------------------------------------------------------------- generated files
splash_pages = sorted(d for s, d in files.items() if s.startswith('splashes/') and d.endswith('.html'))
NEW_SPLASHES = [d for d in splash_pages if not d.startswith('splashes/splash')]
open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8').write('''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Pikachu's Hideaway</title>
<link rel="icon" href="images/browsericon.gif">
<script>
// Like the old index.php: pick a random splash page each visit.
var splashes = %s;
location.replace(splashes[Math.floor(Math.random() * splashes.length)]);
</script>
</head>
<body style="background:#1D2750;color:#fff;font-family:Georgia,serif;text-align:center;padding:3em">
<p><a style="color:#fff" href="home.html">Enter Pikachu's Hideaway</a></p>
</body>
</html>
''' % json.dumps(NEW_SPLASHES))

open(os.path.join(OUT, PLACEHOLDER), 'w').write('''<svg xmlns="http://www.w3.org/2000/svg" width="240" height="120" viewBox="0 0 240 120">
<rect x="1" y="1" width="238" height="118" rx="10" fill="#E8DDF0" stroke="#620082" stroke-width="2" stroke-dasharray="6 4"/>
<circle cx="120" cy="44" r="18" fill="#FFE14D" stroke="#1D2750" stroke-width="2"/>
<circle cx="113" cy="40" r="2.5" fill="#1D2750"/><circle cx="127" cy="40" r="2.5" fill="#1D2750"/>
<path d="M113 52 q7 -5 14 0" fill="none" stroke="#1D2750" stroke-width="2"/>
<text x="120" y="88" font-family="Georgia,serif" font-size="13" text-anchor="middle" fill="#1D2750">Image lost to time</text>
<text x="120" y="104" font-family="Georgia,serif" font-size="10" text-anchor="middle" fill="#620082">(it lived on Photobucket)</text>
</svg>
''')

mp_head, mp_menu = header_html("Page not found - Pikachu's Hideaway")
mp = (mp_head + '''<p class="title">Page Lost</p>
<p>Sorry! This page was linked from the old site, but its file didn't survive. If it ever turns up, it can be dropped back in.</p>
<p><a href="home.html">Back to the home page</a></p>
''' + footer_html(mp_menu))
open(os.path.join(OUT, 'missing-page.html'), 'w', encoding='utf-8').write(rewrite_html(mp, 'missing-page.html', 'missing-page.html').replace('@@ROOT@@', ''))

open(os.path.join(OUT, 'layout/site.js'), 'w').write(r'''// Pikachu's Hideaway: small helpers that replace the old Prototype/Lightbox scripts.
(function () {
  // Affiliates: hover a name to see its button (like the 2009 version).
  var box = document.getElementById('affie-button');
  if (box) {
    var base = box.getAttribute('src').replace(/hover\.jpg$/, 'affiliates/'), idle = box.getAttribute('src');
    document.querySelectorAll('a.affie').forEach(function (a) {
      a.addEventListener('mouseenter', function () { box.src = base + a.dataset.img; });
      a.addEventListener('mouseleave', function () { box.src = idle; });
      new Image().src = base + a.dataset.img;
    });
  }
  // Lightbox: any link with rel="lightbox..." opens its image in an overlay.
  var links = Array.prototype.slice.call(document.querySelectorAll('a[rel^="lightbox"]'));
  if (!links.length) return;
  var ov = document.createElement('div');
  ov.className = 'lb-overlay';
  ov.innerHTML = '<figure><img alt=""><figcaption></figcaption></figure>' +
    '<button class="lb-prev" aria-label="Previous">&#8249; Prev</button>' +
    '<button class="lb-next" aria-label="Next">Next &#8250;</button>' +
    '<button class="lb-close" aria-label="Close">&times;</button>';
  document.body.appendChild(ov);
  var img = ov.querySelector('img'), cap = ov.querySelector('figcaption'), idx = 0, group = links;
  function show(i) {
    idx = (i + group.length) % group.length;
    img.src = group[idx].href; cap.textContent = group[idx].title || '';
    ov.classList.add('open');
  }
  function close() { ov.classList.remove('open'); }
  links.forEach(function (a) {
    a.addEventListener('click', function (e) {
      e.preventDefault();
      group = links.filter(function (b) { return b.rel === a.rel; });
      show(group.indexOf(a));
    });
  });
  ov.querySelector('.lb-prev').onclick = function (e) { e.stopPropagation(); show(idx - 1); };
  ov.querySelector('.lb-next').onclick = function (e) { e.stopPropagation(); show(idx + 1); };
  ov.querySelector('.lb-close').onclick = close;
  ov.addEventListener('click', function (e) { if (e.target === ov) close(); });
  document.addEventListener('keydown', function (e) {
    if (!ov.classList.contains('open')) return;
    if (e.key === 'Escape') close();
    if (e.key === 'ArrowLeft') show(idx - 1);
    if (e.key === 'ArrowRight') show(idx + 1);
  });
})();
''')

css_path = os.path.join(OUT, 'layout/styles/forgottenoasis.css')
css = open(css_path, encoding='utf-8').read()
css = css.replace('font-weight: bold, text-decoration: underline; ', 'text-decoration: underline;')
css = css.replace('filter: blur(offX=2, offY=2); ', '')
css += r'''

/* ---------- Restored 2026: small modern additions ---------- */
img { max-width: 100%; height: auto; }
iframe.video { max-width: 100%; aspect-ratio: 425 / 344; height: auto; border: 0; }
#content { overflow-wrap: break-word; }
#content table { max-width: 100%; }
.skip { position: absolute; left: -999px; }
.skip:focus { left: 8px; top: 8px; background: #fff; padding: 4px 8px; z-index: 10; }
.marquee marquee { width: 100%; }
img.lost { border: 0; max-width: 120px; }
.notice { background: #E8DDF0; border: 1px dashed #620082; padding: 10px; margin: 10px 0; }
.newspost { margin-bottom: 18px; }
.newsmeta { font-size: 11px; color: #394E9D; margin: 2px 0; }
.comments blockquote { margin: 6px 0 6px 18px; padding: 6px 10px; background: rgba(255,255,255,.45); border-left: 3px solid #620082; font-size: 13px; }
img.smiley { vertical-align: middle; }
.affie-note { font-size: 10px; font-style: italic; }
.lb-overlay { position: fixed; inset: 0; background: rgba(13,18,40,.88); display: none; align-items: center;
  justify-content: center; z-index: 100; }
.lb-overlay.open { display: flex; }
.lb-overlay figure { margin: 0; text-align: center; }
.lb-overlay img { max-width: 90vw; max-height: 80vh; background: #fff; padding: 8px; border-radius: 4px; }
.lb-overlay figcaption { color: #fff; margin-top: 8px; }
.lb-overlay button { position: absolute; background: none; border: 0; color: #fff; font-size: 20px; cursor: pointer; padding: 12px; }
.lb-prev { left: 10px; top: 50%; } .lb-next { right: 10px; top: 50%; } .lb-close { right: 10px; top: 10px; font-size: 32px !important; }

/* Phones and small windows: stack the columns instead of a fixed 1023px page */
@media (max-width: 1040px) {
  #layout, #container { width: 100%; }
  #container { background-size: 100% auto; background-color: rgba(255,255,255,.0); }
  #leftcontainer, #content, #leftmenu, #rightmenu { float: none; width: auto; }
  #content { padding: 21vw 14px 10px 14px; background: linear-gradient(rgba(232,221,240,0) 21vw, rgba(232,221,240,.92) 21vw); }
  #leftmenu, #rightmenu { padding: 10px 14px; margin: 10px; background: rgba(232,221,240,.92); border-radius: 12px; text-align: left; }
  #leftmenu ul { columns: 2; }
  #footer { padding: 15px; color: #E8DDF0; }
  .skip { position: static; display: block; text-align: right; padding: 4px 10px; color: #fff; }
}
'''
open(css_path, 'w', encoding='utf-8').write(css)

# smilies
os.makedirs(os.path.join(OUT, 'images/smilies'), exist_ok=True)
for s in used_smilies:
    shutil.copyfile(os.path.join(SRC, 'fnews/smillies', s), os.path.join(OUT, 'images/smilies', s))

json.dump({'pages': pages, 'news_posts': nposts,
           'missing': {k: sorted(v) for k, v in LOG['missing'].items()},
           'php_left': LOG['php_left'], 'placeholders': LOG['placeholders'],
           'wayback_hosts': sorted(LOG['wayback'])},
          open('/tmp/scripts/build_log.json', 'w'), indent=1, ensure_ascii=False)
print('pages', pages, 'posts', nposts, 'missing', len(LOG['missing']), 'placeholders', len(LOG['placeholders']), 'php_left', len(LOG['php_left']))

# ---------------------------------------------------------------- link to the restored Old PH (2005-2007), which lives in old-ph/
_sh = os.path.join(OUT, 'sitehistory.html')
_s = open(_sh, encoding='utf-8').read()
_anchor = 'I donated the site\'s content to <a href="https://web.archive.org/web/2010/http://www.pichusworld.net">Pichu\'s World</a>.</P>'
if _anchor in _s and 'old-ph/index.html' not in _s:
    _s = _s.replace(_anchor, _anchor + '\n<p style="border:1px dashed #9db4ff;padding:6px 10px"><b>2026:</b> the old site from these years has been '
                    'restored too. <a href="old-ph/index.html">Visit the old Pikachu\'s Hideaway (2005&ndash;2007)</a>.</p>', 1)
    open(_sh, 'w', encoding='utf-8').write(_s)
else:
    print('WARNING: could not add the Old PH link to sitehistory.html')

# the first Pikachu's Hideaway (June 2004), restored in old-ph/2004/: linked only from Site History, not the menu
_s = open(_sh, encoding='utf-8').read()
_anchor = "made my own tables layout in August 2004. This marked Pikachu's Hideaway version 2.0, and where things really started picking up.\n</P>"
if _anchor in _s and 'old-ph/2004/' not in _s:
    _s = _s.replace(_anchor, _anchor + '\n' + '<P>Believe it or not, a few pages of that very first version from June 2004 (black background, Freewebs and all) survived on the Wayback Machine, so I\'ve restored them. I\'m not exactly proud of it, so be gentle. If you\'re curious, <a href="old-ph/2004/index.html">take a peek at the 2004 Pikachu\'s Hideaway</a>.</P>', 1)
    open(_sh, 'w', encoding='utf-8').write(_s)
else:
    print('WARNING: could not add the 2004 site link to sitehistory.html')
