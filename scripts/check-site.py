"""check-site.py — pre-push safety check for the whole static site (run: `npm run check`).

Checks, on the files git would publish (tracked files; GitHub Pages serves the repo root):
  1. every local link/src/srcset/CSS url()/data fetch in HTML, CSS and JS points to a file that exists
  2. ?v= cache-bust versions of styles.css / script.js / js/* are identical across all pages
  3. sitemap.xml: every <loc> is a real file, and every indexable page is listed
  4. data/compare-<season>.json still passes scripts/verify-compare-data.py
Exit code 1 on any error. Warnings (non-blocking) are printed separately.
Use --baseline FILE to save the findings, --against FILE to fail only on NEW problems."""
import json
import os
import re
import subprocess
import sys
import urllib.parse

sys.stdout.reconfigure(encoding='utf-8')
from season import ROOT  # noqa: E402
SITE = 'https://f1wownews.com'
tracked = subprocess.check_output(['git', 'ls-files', '-z'], cwd=ROOT).decode('utf-8').split('\0')
tracked = [t for t in tracked if t]
tset = set(tracked)
errors, warns = [], []


def read(p):
    return open(ROOT + p, encoding='utf-8', errors='replace').read()


def resolve(src, ref):
    """Map a reference found in file `src` to a repo-relative path, or None if external / not a file."""
    ref = ref.strip().replace('&amp;', '&')
    if ref.startswith(('%23', '#')) or ' ' in ref.strip() and not re.search(r'\.\w{2,5}(\?|$)', ref):
        return None
    if not ref or ref.startswith(('#', 'mailto:', 'tel:', 'javascript:', 'data:', 'blob:', 'sms:', 'whatsapp:')):
        return None
    if ref.startswith('//'):
        return None
    if ref.startswith(('http://', 'https://')):
        if not ref.startswith(SITE):
            return None
        ref = ref[len(SITE):] or '/'
    ref = urllib.parse.unquote(ref.split('#')[0].split('?')[0])
    if ref.startswith('/'):
        path = ref[1:]
    else:
        path = os.path.normpath(os.path.join(os.path.dirname(src), ref)).replace('\\', '/')
    if path in ('', '.'):
        return 'index.html'
    return path


def exists(path):
    """A published file: tracked by git AND present on disk (a deleted-but-still-indexed file would 404)."""
    def ok(p):
        return p in tset and os.path.isfile(ROOT + p)
    return ok(path) or ok(path + '.html') or ok(path + '/index.html') \
        or (path.endswith('/') and any(t.startswith(path) and os.path.isfile(ROOT + t) for t in tset))


# ------------------------------------------------------------------ 1. references
RE_HTML = re.compile(r'''(?<![\w-])(?:href|src|data-src|poster)\s*=\s*["']([^"']+)["']''', re.I)
RE_META_IMG = re.compile(r'''<meta[^>]+(?:og:image|twitter:image)["'][^>]+content\s*=\s*["']([^"']+)["']''', re.I)
RE_SRCSET = re.compile(r'''srcset\s*=\s*["']([^"']+)["']''', re.I)
RE_CSSURL = re.compile(r'''url\(\s*["']?([^"')]+)["']?\s*\)''', re.I)
RE_JSPATH = re.compile(r'''["'`]((?:\./)?(?:data|images|js)/[A-Za-z0-9_./\-]+\.(?:json|js|jpg|jpeg|png|webp|svg|gif|css))(?:\?[^"'`]*)?["'`]''')
n_refs = 0
for f in tracked:
    ext = f.rsplit('.', 1)[-1].lower() if '.' in f else ''
    if ext not in ('html', 'css', 'js'):
        continue
    if f.startswith(('scripts/', 'docs/', 'node_modules/', '.claude/')):
        continue
    text = read(f)
    refs = []
    if ext == 'html':
        # ignore <script> bodies and JSON-LD when scanning attributes; JS paths are handled below
        refs += [m.group(1) for m in RE_HTML.finditer(text)]
        refs += [m.group(1) for m in RE_META_IMG.finditer(text)]
        for m in RE_SRCSET.finditer(text):
            refs += [p.strip().split(' ')[0] for p in m.group(1).split(',')]
        refs += [m.group(1) for m in RE_CSSURL.finditer(text)]
        refs += [m.group(1) for m in RE_JSPATH.finditer(text)]
    elif ext == 'css':
        refs = [m.group(1) for m in RE_CSSURL.finditer(text)]
    else:
        refs = [m.group(1) for m in RE_JSPATH.finditer(text)]
    for r in refs:
        # template placeholders / concatenation fragments are not real paths
        if any(c in r for c in ('${', '{{', '+', '<', '>')) or r.endswith('/') and ext != 'html':
            continue
        path = resolve('index.html' if ext == 'js' else f, r)     # fetch()/img paths in JS are page-relative
        if path is None:
            continue
        n_refs += 1
        if not exists(path):
            errors.append(f'BROKEN REF  {f}  ->  {r}')

# Home must be linked as "/" (clean address), never "index.html" (it shows /index.html in the address bar)
for f in tracked:
    if f.endswith('.html') and '/' not in f:
        t = read(f)
        k = t.count('href="index.html"') + t.count('"item": "https://f1wownews.com/index.html"')
        if k:
            errors.append(f'HOME LINK    {f}: {k} link(s) to index.html - use href="/" (python scripts/fix-home-links.py)')
if '<loc>https://f1wownews.com/index.html</loc>' in read('sitemap.xml'):
    errors.append('SITEMAP      homepage listed as /index.html - must be https://f1wownews.com/')

# ------------------------------------------------------------------ 2. cache-bust versions
vers = {}
for f in tracked:
    if not f.endswith('.html'):
        continue
    for m in re.finditer(r'''(?:src|href)=["']((?:js/)?[A-Za-z0-9_\-/.]+\.(?:js|css))\?v=([A-Za-z0-9]+)["']''', read(f)):
        vers.setdefault(m.group(1), {}).setdefault(m.group(2), []).append(f)
for asset, by in sorted(vers.items()):
    if len(by) > 1:
        detail = ', '.join(f'{v} x{len(fs)}' for v, fs in sorted(by.items()))
        (errors if asset in ('styles.css', 'script.js') else warns).append(f'CACHE-BUST   {asset} has several versions: {detail}')

# ------------------------------------------------------------------ 2b. what Google needs on every page
for f in [t for t in tracked if t.endswith('.html') and '/' not in t]:
    page = read(f)
    for what, needle in (('Analytics config', "gtag('config', 'G-"), ('Analytics loader', 'googletagmanager.com/gtag/js'), ('max-image-preview', 'max-image-preview:large'), ('canonical', 'rel="canonical"')):
        if needle not in page:
            errors.append(f'GOOGLE       {f} has no {what}')
    for block in re.findall(r'<script type="application/ld\+json">(.*?)</script>', page, re.S):
        try:
            data = json.loads(block)
        except ValueError as e:
            errors.append(f'GOOGLE       {f} has broken structured data: {e}')
            continue
        if '"SportsEvent"' in block:
            errors.append(f'GOOGLE       {f} has a SportsEvent without a location (use Thing)')
        if isinstance(data, dict) and data.get('@type') == 'NewsArticle' and not data.get('image'):
            errors.append(f'GOOGLE       {f} has no image in its NewsArticle data')
    if re.search(r'<meta [^>\n]*content="[^"\n]*"[^ />\n]', page):
        errors.append(f'GOOGLE       {f} has a raw " inside a meta text, which cuts it short')

# ------------------------------------------------------------------ 3. sitemap
sm = read('sitemap.xml')
locs = re.findall(r'<loc>([^<]+)</loc>', sm)
listed = set()
for loc in locs:
    path = resolve('sitemap.xml', loc)
    listed.add(path)
    if not exists(path):
        errors.append(f'SITEMAP      lists a missing page: {loc}')
NOT_INDEXED = re.compile(r'<meta[^>]+name=["\']robots["\'][^>]+noindex', re.I)
for f in tracked:
    if f.endswith('.html') and '/' not in f and f not in listed and f != 'index.html' and not NOT_INDEXED.search(read(f)):
        warns.append(f'SITEMAP      page not in sitemap.xml: {f}')

# ------------------------------------------------------------------ 4. stats
if os.path.exists(ROOT + 'scripts/verify-compare-data.py'):
    r = subprocess.run([sys.executable, ROOT + 'scripts/verify-compare-data.py'], capture_output=True, text=True, encoding='utf-8')
    if r.returncode != 0:
        errors.append('STATS        verify-compare-data.py failed:\n    ' + '\n    '.join(r.stdout.strip().split('\n')[-6:]))

# ------------------------------------------------------------------ report
args = sys.argv[1:]
known = set()
if '--against' in args:
    known = set(json.load(open(args[args.index('--against') + 1], encoding='utf-8')))
new = [e for e in errors if e not in known]
print(f'checked {len(tracked)} tracked files, {n_refs} local references, {len(locs)} sitemap URLs')
for w in warns:
    print('warn  ' + w)
for e in errors:
    print(('NEW   ' if e not in known else 'known ') + e)
if '--baseline' in args:
    json.dump(errors, open(args[args.index('--baseline') + 1], 'w', encoding='utf-8'), indent=1)
print(f'\n{len(errors)} error(s), {len(new)} new, {len(warns)} warning(s)')
sys.exit(1 if new else 0)
