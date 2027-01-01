"""Writes what Google and feed readers use to find pages: sitemap.xml, news-sitemap.xml, feed.xml. Part of `npm run publish`.
<lastmod> is the day the title, description or main text of a page really changed (kept in data/page-dates.json), not the file time:
Google ignores lastmod when it is not accurate. First run reads the days from git history."""
import datetime as dt
import glob
import hashlib
import json
import os
import re
import subprocess
import sys
from email.utils import format_datetime
from xml.sax.saxutils import escape

from season import ROOT, RESULTS_YEAR, mrdata

sys.stdout.reconfigure(encoding='utf-8')
SITE, STATE = 'https://f1wownews.com/', ROOT + 'data/page-dates.json'
IST = dt.timezone(dt.timedelta(hours=5, minutes=30))
TODAY = dt.datetime.now(IST).date().isoformat()
LIVE = ('championship.html', 'race-hub.html', 'championship-calculator.html')    # their numbers come from data/api, not from the HTML


def fingerprint(s):
    head = ''.join(re.findall(r'<title>.*?</title>|<meta name="description"[^>]*>', s, re.S))
    i = s.find('<main')
    main = re.sub(r'<(script|style)\b.*?</\1>|<!--.*?-->', ' ', s[i:s.find('</main>')] if i >= 0 else s, flags=re.S)
    links = ' '.join(re.findall(r'href="([^"?#]+)', main))
    return hashlib.sha1(' '.join((head + re.sub(r'<[^>]+>', ' ', main) + links).split()).encode()).hexdigest()[:12]


def history_date(page, now):
    """Day of the oldest commit in the unbroken run of commits whose content equals today's."""
    day = None
    for line in subprocess.check_output(['git', 'log', '--format=%H %cs', '--', page], cwd=ROOT, text=True).splitlines():
        sha, d = line.split()
        old = subprocess.run(['git', 'show', f'{sha}:{page}'], cwd=ROOT, capture_output=True)
        if old.returncode or fingerprint(old.stdout.decode('utf-8', 'replace')) != now:
            break
        day = d
    return day


listed = subprocess.check_output(['git', 'ls-files', '-co', '--exclude-standard', '*.html'], cwd=ROOT, text=True).split()
pages = sorted(p for p in listed if '/' not in p and os.path.isfile(ROOT + p))
state = json.load(open(STATE, encoding='utf-8')) if os.path.exists(STATE) else {}
articles = sorted(json.load(open(ROOT + 'articles.json', encoding='utf-8'))['articles'], key=lambda a: a['date'], reverse=True)
born = {a['slug']: a['date'] for a in articles}
last_race = mrdata(RESULTS_YEAR, 'results')['RaceTable']['Races'][-1]['date']
new = {}
for p in pages:
    html = open(ROOT + p, encoding='utf-8').read()
    if re.search(r'<meta name="robots"[^>]*noindex', html):
        continue
    h, was = fingerprint(html), state.get(p)
    day = was['date'] if was and was['hash'] == h else TODAY if was else (history_date(p, h) or TODAY)
    new[p] = {'hash': h, 'date': max(day, born.get(p, ''), last_race if p in LIVE else '')}
with open(STATE, 'w', encoding='utf-8', newline='\n') as f:
    json.dump(new, f, indent=1, sort_keys=True)
loc = lambda p: SITE + ('' if p == 'index.html' else p)  # noqa: E731
write = lambda n, t: open(ROOT + n, 'w', encoding='utf-8', newline='\n').write(t)  # noqa: E731
XML = '<?xml version="1.0" encoding="UTF-8"?>\n'
NS = 'xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"'
write('sitemap.xml', f'{XML}<urlset {NS}>\n' + ''.join(f"  <url><loc>{loc(p)}</loc><lastmod>{v['date']}</lastmod></url>\n" for p, v in new.items()) + '</urlset>\n')

# News sitemap: Google wants only articles of the last two days. Without one, the newest article is listed as a plain URL (an empty file is an error).
since = (dt.date.fromisoformat(TODAY) - dt.timedelta(days=2)).isoformat()
fresh = [a for a in articles if since <= a['date'] <= TODAY]
news = ''.join(f"  <url><loc>{loc(a['slug'])}</loc><news:news><news:publication><news:name>F1wow News</news:name><news:language>en</news:language></news:publication>"
               f"<news:publication_date>{a['date']}</news:publication_date><news:title>{escape(a['title'])}</news:title></news:news></url>\n" for a in fresh) \
    or f"  <url><loc>{loc(articles[0]['slug'])}</loc></url>\n"
write('news-sitemap.xml', f'{XML}<urlset {NS} xmlns:news="http://www.google.com/schemas/sitemap-news/0.9">\n{news}</urlset>\n')

stamp = lambda d: format_datetime(dt.datetime.fromisoformat(d).replace(hour=12, tzinfo=IST))  # noqa: E731
items = ''.join(f"<item><title>{escape(a['title'])}</title><link>{loc(a['slug'])}</link><guid>{loc(a['slug'])}</guid><pubDate>{stamp(a['date'])}</pubDate>"
                f"<description>{escape(a['excerpt'])}</description></item>\n" for a in articles[:20])
write('feed.xml', f'{XML}<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom"><channel><title>F1wow News</title><link>{SITE}</link>'
      f'<description>Independent Formula 1 news and analysis</description><language>en</language><atom:link href="{SITE}feed.xml" rel="self" type="application/rss+xml"/>\n{items}</channel></rss>\n')
print(f"sitemap {len(new)} pages ({len({v['date'] for v in new.values()})} different dates), news sitemap {len(fresh)} fresh, feed {min(20, len(articles))} articles")
