"""One-off, 2027-01-01: structured data fixes found in the Google audit. Safe to run again.
 - articles: "about" was a SportsEvent without a location (Search Console: invalid item) -> a plain Thing
 - articles: add the share image where the NewsArticle had none
 - driver and team pages: BreadcrumbList that matches the breadcrumb on the page"""
import glob
import html
import json
import os
import re

os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
n = dict(about=0, image=0, crumbs=0)
for p in sorted(glob.glob('*.html')):
    raw = open(p, encoding='utf-8', newline='').read()
    nl = '\r\n' if '\r\n' in raw else '\n'
    s = raw.replace('\r\n', '\n')

    def fix(m):
        b = m.group(2)
        if '"NewsArticle"' not in b:
            return m.group(0)
        if '"SportsEvent"' in b:
            b = b.replace('"SportsEvent"', '"Thing"'); n['about'] += 1
        if not json.loads(b).get('image'):
            img = re.search(r'<meta property="og:image" content="([^"]+)"', s).group(1)
            b, k = re.subn(r'(\n?[ \t]*)("datePublished")', lambda x: f'{x[1]}"image": "{img}",{x[1] or " "}{x[2]}', b, count=1)
            assert k == 1, p
            n['image'] += 1
        json.loads(b)
        return m.group(1) + b + m.group(3)
    s = re.sub(r'(<script type="application/ld\+json">)(.*?)(</script>)', fix, s, flags=re.S)
    kind = re.match(r'(driver|team)-', p)
    if kind and '"BreadcrumbList"' not in s:
        hub = kind[1] + 's'
        name = html.unescape(re.search(r'<nav class="breadcrumb".*?aria-current="page">([^<]*)', s, re.S).group(1))
        items = [('Home', ''), (hub.capitalize(), hub + '.html'), (name, p)]
        d = {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
            {'@type': 'ListItem', 'position': i, 'name': a, 'item': 'https://f1wownews.com/' + u} for i, (a, u) in enumerate(items, 1)]}
        assert s.count('</head>') == 1, p
        s = s.replace('</head>', f'    <script type="application/ld+json">{json.dumps(d, ensure_ascii=False)}</script>\n</head>')
        n['crumbs'] += 1
    s = s.replace('\n', nl)
    if s != raw:
        open(p, 'w', encoding='utf-8', newline='').write(s)
print(n)
