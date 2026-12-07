"""Rename/move site files from a mapping CSV and rewrite every reference to them.

Run from the repo root:
    py -I tools/cleanup/apply_map.py tools/cleanup/<group>.csv            (dry run)
    py -I tools/cleanup/apply_map.py tools/cleanup/<group>.csv --apply    (do it)

The CSV has a header line "old_path,new_path" and one repo-relative path pair per line.
Every move goes through `git mv` (case-only renames go through a temporary name, because
the repo has core.ignorecase=true). References are rewritten in every tracked .html/.htm/
.css/.js outside tools/, archive/ and old-ph/2004/ (src=, href=, background=, CSS url()
and @import, quoted filenames in JavaScript), each one recomputed relative to the file it is
in. Repo-root paths in README.md are rewritten too. Nothing is committed: run
tools/check_site.py afterwards and commit by hand.

Written for the December 2026 cleanup; the CSVs in this folder record every old -> new name.
"""
import csv, os, posixpath, re, subprocess, sys, urllib.parse

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import check_site  # noqa: E402

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')

NO_REWRITE = ('tools/', 'archive/', 'old-ph/2004/')  # never edited
GOOD_NAME = re.compile(r'^[a-z0-9][a-z0-9./-]*$')
ATTR_RE = re.compile(r'''\b(?:src|href|background)\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s>"']+))''', re.I)
CSS_RE = re.compile(r'''url\(\s*(?:"([^"]*)"|'([^']*)'|([^)"']*))\s*\)|@import\s+(?:"([^"]*)"|'([^']*)')''', re.I)
SCRIPT_RE = re.compile(r'(<script\b[^>]*>)(.*?)</script\s*>', re.I | re.S)


def load_map(path):
    with open(path, newline='', encoding='utf-8') as f:
        rows = list(csv.reader(f))
    if rows and rows[0] == ['old_path', 'new_path']:
        rows = rows[1:]
    return {r[0].strip(): r[1].strip() for r in rows if r and r[0].strip()}


def spans(text, kind):
    """Yield (start, end) of each reference value in text."""
    def groups(m):
        for i in range(1, (m.lastindex or 0) + 1):
            if m.group(i) is not None:
                yield m.start(i), m.end(i)
    if kind == 'css':
        for m in CSS_RE.finditer(text):
            yield from groups(m)
        return
    if kind == 'js':
        for m in check_site.JS_FILE_RE.finditer(text):
            yield m.start(1), m.end(1)
        return
    for m in ATTR_RE.finditer(text):
        yield from groups(m)
    for m in CSS_RE.finditer(text):  # style="" and <style> blocks
        yield from groups(m)
    for m in SCRIPT_RE.finditer(text):
        off = m.start(2)
        for a, b in spans(m.group(2), 'js'):
            yield off + a, off + b


def new_value(raw, base_dir, new_base, mapping, tracked):
    """New text for one reference, or None if it stays as it is.

    base_dir is where the file holding the ref is now, new_base where it will be."""
    ref = check_site.clean(raw)
    if ref is None or ref.endswith('/'):
        return None
    target = check_site.resolve(base_dir, ref)
    if target not in mapping and (new_base == base_dir or target not in tracked):
        return None
    final = mapping.get(target, target)
    cut = min([i for i in (raw.find('?'), raw.find('#')) if i >= 0] or [len(raw)])
    rel = '/' + final if ref.startswith('/') else posixpath.relpath(final, new_base or '.')
    return urllib.parse.quote(rel, safe="/-._~!$&'()*+,;=:@") + raw[cut:]


def rewrite_file(path, mapping, tracked, base_dir_for_js=None):
    data = open(path, 'rb').read()
    try:
        text, enc = data.decode('utf-8'), 'utf-8'
    except UnicodeDecodeError:
        text, enc = data.decode('latin-1'), 'latin-1'
    low = path.lower()
    kind = 'css' if low.endswith('.css') else 'js' if low.endswith('.js') else 'html'
    if kind == 'js' and base_dir_for_js is not None:
        base = new_base = base_dir_for_js
    else:
        base = posixpath.dirname(path)
        new_base = posixpath.dirname(mapping.get(path, path))
    edits, seen = [], set()
    for a, b in spans(text, kind):
        if (a, b) in seen:
            continue
        seen.add((a, b))
        nv = new_value(text[a:b], base, new_base, mapping, tracked)
        if nv is not None and nv != text[a:b]:
            edits.append((a, b, nv))
    for a, b, nv in sorted(edits, reverse=True):
        text = text[:a] + nv + text[b:]
    return text.encode(enc), len(edits)


def git(*args):
    subprocess.run(('git',) + args, check=True)


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    apply = '--apply' in sys.argv
    mapping = load_map(sys.argv[1])
    files = check_site.git_files()
    tracked = set(files)

    problems = []
    news = list(mapping.values())
    for old, new in mapping.items():
        if old not in tracked:
            problems.append('not tracked: ' + old)
        if new in tracked and new not in mapping:
            problems.append('target already exists: ' + new)
        if not GOOD_NAME.match(new):
            problems.append('new name breaks the naming rule: ' + new)
        if old.startswith(NO_REWRITE):
            problems.append('path is in a protected folder: ' + old)
    dup = {n for n in news if news.count(n) > 1}
    problems += ['two files map to ' + n for n in sorted(dup)]
    lowered = {}
    for n in news:
        if n.lower() in lowered and lowered[n.lower()] != n:
            problems.append('case clash: %s / %s' % (n, lowered[n.lower()]))
        lowered[n.lower()] = n

    # References from files we must not edit (old-ph/2004/ etc.) would break.
    _, _, _, _, _, used = check_site.scan_site()
    for old in mapping:
        for src in used.get(old, ()):
            if src.startswith(NO_REWRITE):
                problems.append('%s is used by protected file %s' % (old, src))
    if problems:
        print('STOP, nothing changed:')
        for p in problems:
            print('  ' + p)
        sys.exit(2)

    # Which pages load each external .js (filenames in it resolve from the page).
    scan = [p for p in sorted(tracked) if p.lower().endswith(check_site.SCAN_EXT) and not p.startswith(NO_REWRITE)]
    js_base = {}
    for p in scan:
        if p.lower().endswith(('.html', '.htm')):
            for m in re.finditer(r'''<script\b[^>]*\bsrc\s*=\s*["']([^"']+)["']''', check_site.read(p), re.I):
                c = check_site.clean(m.group(1))
                if c:
                    js_base.setdefault(check_site.resolve(posixpath.dirname(p), c), posixpath.dirname(p))

    # Rewrite references (positions refer to the old paths, so do this before moving).
    total, changed = 0, {}
    for p in scan:
        out, n = rewrite_file(p, mapping, tracked, js_base.get(p) if p.lower().endswith('.js') else None)
        if n:
            changed[p] = out
            total += n
    readme_n = 0
    if 'README.md' in tracked:
        r = open('README.md', 'rb').read().decode('utf-8')
        for old in sorted(mapping, key=len, reverse=True):
            pat = re.compile(r'(?<![\w/.-])' + re.escape(old) + r'(?![\w/.-])')
            r, k = pat.subn(mapping[old], r)
            readme_n += k
        if readme_n:
            changed['README.md'] = r.encode('utf-8')

    print('%s: %d files to move, %d references in %d files to rewrite, %d README mentions'
          % ('APPLY' if apply else 'DRY RUN', len(mapping), total, len([c for c in changed if c != 'README.md']), readme_n))
    for old, new in mapping.items():
        print('  %s -> %s' % (old, new))
    if not apply:
        return

    for p, out in changed.items():
        with open(p, 'wb') as f:
            f.write(out)
    for old, new in mapping.items():
        os.makedirs(posixpath.dirname(new) or '.', exist_ok=True)
        if old.lower() == new.lower():
            tmp = new + '.tmp-rename'
            git('mv', old, tmp)
            git('mv', tmp, new)
        else:
            git('mv', old, new)
    git('add', '--', *[mapping.get(p, p) for p in changed])
    # Remove folders the moves left empty.
    for old in mapping:
        d = posixpath.dirname(old)
        while d and os.path.isdir(d) and not os.listdir(d):
            os.rmdir(d)
            d = posixpath.dirname(d)
    print('done; now run: py -I tools/check_site.py')


if __name__ == '__main__':
    main()
