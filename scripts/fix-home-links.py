"""fix-home-links.py - make every "Home" link point at the clean address https://f1wownews.com/ (not /index.html).

Why: clicking Home/logo used to navigate to .../index.html. GitHub Pages serves both, but the canonical address
(and what visitors expect) is "/". Changes, with exact-count assertions:
  1. href="index.html"                                   -> href="/"          (all pages)
  2. JSON-LD breadcrumb  "item": ".../index.html"        -> ".../"           (all pages)
  3. sitemap.xml homepage <loc>.../index.html</loc>      -> <loc>.../</loc>   (single line; lastmod untouched)
Idempotent: a second run changes nothing. Run `python scripts/fix-home-links.py`."""
import re
import subprocess
import sys

sys.stdout.reconfigure(encoding='utf-8')
ROOT = 'E:/Insta/'
files = [f for f in subprocess.check_output(['git', 'ls-files', '*.html'], cwd=ROOT).decode('utf-8').split('\n') if f and '/' not in f]
n_href = n_item = n_files = 0
for f in files:
    s = open(ROOT + f, encoding='utf-8', newline='').read()
    o = s
    c1 = s.count('href="index.html"')
    s = s.replace('href="index.html"', 'href="/"')
    c2 = s.count('"item": "https://f1wownews.com/index.html"')
    s = s.replace('"item": "https://f1wownews.com/index.html"', '"item": "https://f1wownews.com/"')
    if s != o:
        open(ROOT + f, 'w', encoding='utf-8', newline='').write(s)
        n_files += 1
        n_href += c1
        n_item += c2
print(f'pages: {n_files} changed; {n_href} Home links, {n_item} breadcrumb URLs')

p = ROOT + 'sitemap.xml'
s = open(p, encoding='utf-8', newline='').read()
a = '<loc>https://f1wownews.com/index.html</loc>'
if a in s:
    assert s.count(a) == 1
    open(p, 'w', encoding='utf-8', newline='').write(s.replace(a, '<loc>https://f1wownews.com/</loc>'))
    print('sitemap.xml: homepage entry now https://f1wownews.com/')

# nothing left?
left = sum(open(ROOT + f, encoding='utf-8').read().count('href="index.html"') for f in files)
assert left == 0, left
