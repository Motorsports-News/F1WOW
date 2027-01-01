"""Puts the season of the numbers into titles, descriptions and headings of the evergreen pages, and the current team and number on driver pages.
Only the listed phrases are touched: sentences about a past season keep their year. Part of `npm run compare-data`."""
import glob
import os
import re
import sys

from season import RESULTS_YEAR as YEAR, ROOT, mrdata

sys.stdout.reconfigure(encoding='utf-8')
Y = r'20\d\d'
BODY = {
    'championship-calculator.html': ['F1 @ Championship Calculator</h1>', 'for the rest of the @ season', 'the current @ championship standings', 'his own actual @ results', 'on the full @ points scale', '<h2>The @ Points Scale', 'aria-label="@ Formula 1 points scale', "driver's real @ form"],
    'compare.html': ['two drivers on the @ grid', 'Loading the @ season', 'Every teammate battle of @<'],
    'drivers.html': ['>@ F1 Drivers</h1>', 'drivers on the @ grid'],
    'teams.html': ['>@ F1 Teams</h1>', 'The 11 teams of @'],
    'championship.html': [],
}
profiles = [os.path.basename(p) for p in glob.glob(ROOT + 'driver-*.html') + glob.glob(ROOT + 'team-*.html')]
racing, teams = {}, set()
for r in mrdata(YEAR, 'results')['RaceTable']['Races']:
    for e in r['Results']:
        racing[e['Driver']['driverId']] = (e['number'], e['Constructor']['constructorId'], e['Constructor']['name'])
        teams.add(e['Constructor']['constructorId'])
COLOUR = dict(re.findall(r'href="team-([a-z_]+)\.html" class="roster-card" style="--team:(#[0-9A-Fa-f]{6})"', open(ROOT + 'teams.html', encoding='utf-8').read()))
changed = 0
for page in sorted([*BODY, *profiles]):
    ident = page.split('-', 1)[-1][:-5] if page in profiles else None
    if ident and ident not in racing and ident not in teams:
        print(f'  {page}: not racing in {YEAR}, left on its last season')
        continue
    old = open(ROOT + page, encoding='utf-8', newline='').read()
    s = re.sub(r'<title>[^<]*</title>|<meta (?:name="(?:description|twitter:title|twitter:description)"|property="og:(?:title|description)")[^>]*>',
               lambda m: re.sub(rf'(F1 |\b){Y}( F1 | Formula 1(?! world champion)| Profile| Team Profile| Form\b| Championship| Drivers| season\b(?! world champion)| grid\b)|(Standings ){Y}',
                                lambda k: f'{k.group(3)}{YEAR}' if k.group(3) else f'{k.group(1)}{YEAR}{k.group(2)}', m.group(0)), old)
    for phrase in BODY.get(page, []):
        pat = re.escape(phrase).replace('@', Y)
        assert re.search(pat, s), (page, phrase)
        s = re.sub(pat, phrase.replace('@', str(YEAR)), s)
    s = re.sub(r'(<[^>]* data-season>)\d{4}', rf'\g<1>{YEAR}', s)
    if ident in racing and page.startswith('driver-'):
        num, tid, tname = racing[ident]
        s = re.sub(r'(<section class="profile-hero" style="--team:)#[0-9A-Fa-f]{6}', rf'\g<1>{COLOUR.get(tid, "#8a8a95")}', s, count=1)
        s = re.sub(r'(<div class="profile-num">)\d+', rf'\g<1>{num}', s, count=1)
        s = re.sub(r'(<span class="profile-kicker">[^\n]*?)<a href="team-[a-z_]+\.html">[^<]*</a>', lambda m: f'{m.group(1)}<a href="team-{tid}.html">{tname}</a>', s, count=1)
        s = re.sub(r'races for [^",]+, car number \d+', f'races for {tname}, car number {num}', s)
    if s != old:
        open(ROOT + page, 'w', encoding='utf-8', newline='').write(s)
        changed += 1
print(f'season labels: {YEAR}, {changed} pages changed')
