"""Copy the shared parts of the 6.0 site into every page.

The left menu, the affiliates sidebar, the footer and the scrolling marquee
are the same on every page. Each one lives in its own file in layout/shared/:

    layout/shared/marquee.html   the scrolling welcome message
    layout/shared/menu.html      the left menu
    layout/shared/sidebar.html   the affiliates sidebar on the right
    layout/shared/footer.html    the copyright footer

To change one: edit the file, then run this from the repo root:

    py -I tools/update_nav.py

Write links in those files as if the page were in the top folder of the site
(for example "games/natures.html"). The script adds the right "../" for pages
in subfolders.

Each page marks where a part goes, like this:

    <!-- BEGIN shared/menu.html -->
    ...the script fills this in...
    <!-- END shared/menu.html -->

To give a new page the menu, put those two marker lines in it (nothing needs
to go between them) and run the script.

    py -I tools/update_nav.py --check   lists pages that are out of date and
                                        changes nothing (check_site.py uses this)

Python 3, standard library only.
"""
import os, posixpath, re, sys

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHARED = 'layout/shared'
SKIP_DIRS = {'.git', 'tools', 'archive', 'old-ph', 'node_modules', 'dist', 'astro', '.astro', 'shared'}
BLOCK_RE = re.compile(r'(<!-- BEGIN shared/([\w.-]+) -->)(.*?)(<!-- END shared/\2 -->)', re.S)
LINK_RE = re.compile(r'''\b(href|src)="([^"]*)"''')
EXTERNAL_RE = re.compile(r'^([a-z][a-z0-9+.-]*:|#|/)', re.I)


def read(path):
    with open(path, encoding='utf-8', newline='') as f:
        return f.read()


def load_parts():
    parts = {}
    folder = os.path.join(ROOT, SHARED)
    for name in sorted(os.listdir(folder)):
        if name.endswith('.html'):
            parts[name] = read(os.path.join(folder, name)).strip('\r\n')
    return parts


def for_page(part, page):
    """Rewrite the part's top-folder links so they work from page."""
    page_dir = posixpath.dirname(page) or '.'

    def fix(m):
        url = m.group(2)
        if not url or EXTERNAL_RE.match(url):
            return m.group(0)
        return '%s="%s"' % (m.group(1), posixpath.relpath(url, page_dir))
    return LINK_RE.sub(fix, part)


def pages():
    for d, dirs, files in os.walk(ROOT):
        dirs[:] = sorted(x for x in dirs if x not in SKIP_DIRS)
        for f in sorted(files):
            if f.endswith(('.html', '.htm')):
                yield os.path.relpath(os.path.join(d, f), ROOT).replace(os.sep, '/')


def update(page, text, parts, problems):
    def fill(m):
        name = m.group(2)
        if name not in parts:
            problems.append('%s: no file %s/%s' % (page, SHARED, name))
            return m.group(0)
        return '%s\n%s\n%s' % (m.group(1), for_page(parts[name], page), m.group(4))
    return BLOCK_RE.sub(fill, text)


def main():
    check = '--check' in sys.argv[1:]
    parts = load_parts()
    changed, problems, total = [], [], 0
    for page in pages():
        path = os.path.join(ROOT, page)
        text = read(path)
        if '<!-- BEGIN shared/' not in text:
            continue
        total += 1
        new = update(page, text, parts, problems)
        if new.count('<!-- BEGIN shared/') != len(BLOCK_RE.findall(new)):
            problems.append('%s: a BEGIN marker has no matching END marker' % page)
            continue
        if new != text:
            changed.append(page)
            if not check:
                with open(path, 'w', encoding='utf-8', newline='') as f:
                    f.write(new)
    for p in problems:
        print('PROBLEM: ' + p)
    if check:
        for p in changed:
            print('out of date: ' + p)
        print('%d of %d pages out of date' % (len(changed), total))
    else:
        for p in changed:
            print('updated: ' + p)
        print('Updated %d of %d pages.' % (len(changed), total))
    return 1 if problems or (check and changed) else 0


if __name__ == '__main__':
    sys.exit(main())
