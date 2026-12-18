"""build-rosters.py - bake the final standings into the static fallbacks of drivers.html, teams.html and every team page.

script.js `initLiveRosters()` refreshes these from the live API, but the baked values are what visitors see if the API is down
(and what search engines read), so they must be right. Data = data/api (official results, run `npm run compare-data` first).
 - drivers.html / teams.html: points + position + order of the existing cards
 - team-*.html "2026 Driver Line-up": every driver who raced for the team (mid-season swaps included), with this team's points
   A card is a link (and live-refreshed with season totals) only if the driver raced for this team ALL season; a driver who moved
   or was a stand-in gets a plain card with the points he scored for THIS team and his rounds, e.g. "Liam Lawson (R12-R14)".
Run: python scripts/build-rosters.py"""
import collections
import json
import os
import re
import sys

sys.stdout.reconfigure(encoding='utf-8')
ROOT = 'E:/Insta/'
API = ROOT + 'data/api/2026/'
races = json.load(open(API + 'results.json', encoding='utf-8'))['MRData']['RaceTable']['Races']
sprints = json.load(open(API + 'sprint.json', encoding='utf-8'))['MRData']['RaceTable']['Races']
dst = json.load(open(API + 'driverstandings.json', encoding='utf-8'))['MRData']['StandingsTable']['StandingsLists'][0]['DriverStandings']
cst = json.load(open(API + 'constructorstandings.json', encoding='utf-8'))['MRData']['StandingsTable']['StandingsLists'][0]['ConstructorStandings']
last_round = max(int(r['round']) for r in races)
spr = collections.defaultdict(float)
for r in sprints:
    for e in r['SprintResults']:
        spr[(r['round'], e['Driver']['driverId'], e['Constructor']['constructorId'])] += float(e['points'])

# per (team, driver): rounds, points for that team, number, name
tm = collections.defaultdict(collections.OrderedDict)
teams_of = collections.defaultdict(set)
for r in races:
    for e in r['Results']:
        t, d = e['Constructor']['constructorId'], e['Driver']['driverId']
        x = tm[t].setdefault(d, {'name': f"{e['Driver']['givenName']} {e['Driver']['familyName']}", 'num': e['number'], 'rounds': [], 'pts': 0.0})
        x['rounds'].append(int(r['round']))
        x['pts'] += float(e['points']) + spr[(r['round'], d, t)]
        teams_of[d].add(t)


def pts_text(v):
    return f'{v:g}'


def page_exists(d):
    return os.path.exists(f'{ROOT}driver-{d}.html')


# ------------------------------------------------------------ team pages: line-up blocks
changed = 0
for page in sorted(f for f in os.listdir(ROOT) if re.fullmatch(r'team-[a-z_]+\.html', f)):
    tid = page[5:-5]
    if tid not in tm:
        continue
    s = open(ROOT + page, encoding='utf-8').read()
    m = re.search(r'(<div class="lineup-grid">\n)(.*?)(\n\s*</div>\n\s*<div class="profile-links">)', s, flags=re.S)
    assert m, page
    existing = re.findall(r'href="driver-([a-z_]+)\.html"', m.group(2))
    ordered = [d for d in existing if d in tm[tid]] + sorted([d for d in tm[tid] if d not in existing], key=lambda d: (-len(tm[tid][d]['rounds']), -tm[tid][d]['pts']))
    cards = []
    for d in ordered:
        x = tm[tid][d]
        rounds = sorted(x['rounds'])
        partial = rounds[0] > 1 or rounds[-1] < last_round
        note = f' (R{rounds[0]}&ndash;R{rounds[-1]})' if partial and rounds[0] != rounds[-1] else (f' (R{rounds[0]})' if partial else '')
        full_season_here = len(teams_of[d]) == 1
        inner = (f'<span class="lineup-num">{x["num"]}</span><span class="lineup-name">{x["name"]}{note}</span>'
                 f'<span class="lineup-pts">{pts_text(x["pts"])} pts</span>')
        cards.append(f'                    <a href="driver-{d}.html" class="lineup-card">{inner}</a>' if (full_season_here and page_exists(d))
                     else f'                    <div class="lineup-card">{inner}</div>')
    new = '\n'.join(cards)
    if m.group(2) != new:
        s = s[:m.start(2)] + new + s[m.end(2):]
        open(ROOT + page, 'w', encoding='utf-8', newline='').write(s)
        changed += 1
    print(f'  {tid:13} ' + ' | '.join(f"{tm[tid][d]['name'].split()[-1]} {pts_text(tm[tid][d]['pts'])}" for d in ordered))
print(f'team pages updated: {changed}')

# ------------------------------------------------------------ drivers.html / teams.html: points, position, order
dpos = {x['Driver']['driverId']: (int(x['position']), x['points']) for x in dst}
tpos = {x['Constructor']['constructorId']: (int(x['position']), x['points']) for x in cst}


def refresh(page, prefix, table):
    s = open(ROOT + page, encoding='utf-8').read()
    pat = re.compile(r'<a href="' + prefix + r'-([a-z_]+)\.html" class="roster-card".*?</a>', re.S)
    blocks = list(pat.finditer(s))
    assert blocks, page
    fixed = []
    for b in blocks:
        ident = b.group(1)
        assert ident in table, (page, ident)
        pos, pts = table[ident]
        t = b.group(0)
        t = re.sub(r'(<span class="roster-pos">)\d+(</span>)', rf'\g<1>{pos}\2', t, count=1)
        t = re.sub(r'(<span class="roster-pts">)[\d.]+(<small>)', rf'\g<1>{float(pts):g}\2', t, count=1)
        fixed.append((pos, t))
    ordered = [t for _, t in sorted(fixed, key=lambda z: z[0])]
    out, last = [], 0
    for b, new in zip(blocks, ordered):          # same slots, new order: surrounding markup is untouched
        out.append(s[last:b.start()]); out.append(new); last = b.end()
    out.append(s[last:])
    new_s = ''.join(out)
    if new_s != s:
        open(ROOT + page, 'w', encoding='utf-8', newline='').write(new_s)
    print(f'{page}: {len(blocks)} cards, top 3 now: ' + ', '.join(re.findall(r'roster-name">([^<]+)<', new_s)[:3]))


refresh('drivers.html', 'driver', dpos)
refresh('teams.html', 'team', tpos)
