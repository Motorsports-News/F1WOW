"""Fix SEO head metadata in place: <title>, og/twitter titles, descriptions, article:published_time, JSON-LD description.
Usage: edit FIXES and run. Titles <=60 chars before ' - F1wow News'; descriptions <=160 chars."""
import json
import re
import sys

sys.stdout.reconfigure(encoding='utf-8')
ROOT = 'E:/Insta/'
FIXES = {
    'abu-dhabi-2026-finale-what-is-at-stake.html': {
        'title': "Abu Dhabi 2026: What's at Stake in the F1 Finale",
        'desc': "Antonelli is champion, but P3 in the drivers' standings, a Red Bull-McLaren tie and seven constructors' places are decided in Abu Dhabi. What each is worth.",
        'date': '2026-12-06'},
    'hadjar-maiden-pole-abu-dhabi-gp-2026.html': {
        'title': 'Abu Dhabi GP 2026: Hadjar Takes First F1 Pole',
        'desc': "Isack Hadjar beat champion Kimi Antonelli by 0.117s for his first F1 pole: Red Bull's first without Verstappen since 2023, and France's second of 2026.",
        'date': '2026-12-05'},
    'hamilton-ferrari-barcelona-win.html': {'date': '2026-06-14'},
}

for slug, f in FIXES.items():
    p = ROOT + slug
    s = open(p, encoding='utf-8').read()
    o = s
    if 'title' in f:
        t = f['title']
        assert len(t) <= 60, (slug, len(t))
        full = t + ' - F1wow News'
        s = re.sub(r'<title>.*?</title>', lambda m: f'<title>{full}</title>', s, count=1, flags=re.S)
        s = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + full, s, count=1)
        s = re.sub(r'(<meta name="twitter:title" content=")[^"]*', lambda m: m.group(1) + full, s, count=1)
    if 'desc' in f:
        d = f['desc']
        assert len(d) <= 160, (slug, len(d))
        for prop in ('<meta name="description" content="', '<meta property="og:description" content="', '<meta name="twitter:description" content="'):
            s = re.sub(re.escape(prop) + r'[^"]*', lambda m: prop + d.replace('"', '&quot;'), s, count=1)
        s = re.sub(r'("@type": "NewsArticle".*?"description": )"(?:[^"\\]|\\.)*"', lambda m: m.group(1) + json.dumps(d), s, count=1, flags=re.S)
    if 'date' in f:
        if 'article:published_time' in s:
            s = re.sub(r'(<meta property="article:published_time" content=")[^"]*', lambda m: m.group(1) + f['date'], s, count=1)
        else:
            s = s.replace('<meta property="og:type" content="article">',
                          f'<meta property="og:type" content="article">\n    <meta property="article:published_time" content="{f["date"]}">', 1)
            assert 'article:published_time' in s, slug
    if s != o:
        open(p, 'w', encoding='utf-8', newline='').write(s)
    print('fixed', slug)

# keep articles.json titles in step (used by stories/category lists)
m = json.load(open(ROOT + 'articles.json', encoding='utf-8'))
for a in m['articles']:
    if a['slug'] in FIXES and 'title' in FIXES[a['slug']]:
        a['title'] = FIXES[a['slug']]['title']
        a['excerpt'] = FIXES[a['slug']]['desc']
open(ROOT + 'articles.json', 'w', encoding='utf-8', newline='').write(json.dumps(m, indent=2, ensure_ascii=False) + '\n')
