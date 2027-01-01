"""build-rosters.py - bake the final standings into the static fallbacks of drivers.html, teams.html and every team page.

script.js `initLiveRosters()` refreshes these from the live API, but the baked values are what visitors see if the API is down
(and what search engines read), so they must be right. Data = data/api (official results, run `npm run compare-data` first).
 - drivers.html / teams.html: points + position + order of the existing cards
 - team-*.html "<season> Driver Line-up": every driver who raced for the team (mid-season swaps included), with this team's points
   A card is a link (and live-refreshed with season totals) only if the driver raced for this team ALL season; a driver who moved
   or was a stand-in gets a plain card with the points he scored for THIS team and his rounds, e.g. "Liam Lawson (R12-R14)".
 - drivers.html / teams.html: a muted "10 wins · 18 podiums · 7 poles" line (zeros omitted), tagged data-round so the page can hide it
   when the live standings are newer than the baked numbers
Run: python scripts/build-rosters.py"""
import collections
import glob
import json
import os
import re
import sys

sys.stdout.reconfigure(encoding='utf-8')
from season import RESULTS_YEAR as YEAR, ROOT  # noqa: E402
API = f'{ROOT}data/api/{YEAR}/'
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
    m = re.search(r'(<div class="lineup-grid">\n)(.*?)(\n\s*</div>\n\s*(?:<!-- STORY:START|<div class="profile-links">))', s, flags=re.S)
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
    t = re.sub(r'(<h2 class="profile-subhead">)\d{4}( Driver Line-up</h2>)', rf'\g<1>{YEAR}\2', s[:m.start(2)] + new + s[m.end(2):])
    if t != s:
        s = t
        open(ROOT + page, 'w', encoding='utf-8', newline='').write(s)
        changed += 1
    print(f'  {tid:13} ' + ' | '.join(f"{tm[tid][d]['name'].split()[-1]} {pts_text(tm[tid][d]['pts'])}" for d in ordered))
print(f'team pages updated: {changed}')

# ------------------------------------------------------------ drivers.html / teams.html: points, position, order
dpos = {x['Driver']['driverId']: (int(x['position']), x['points']) for x in dst}
tpos = {x['Constructor']['constructorId']: (int(x['position']), x['points']) for x in cst}


TEAMS = dict(re.findall(r'href="team-([a-z_]+)\.html" class="roster-card" style="--team:(#[0-9A-Fa-f]{6})"', open(ROOT + 'teams.html', encoding='utf-8').read()))
SHORT = {'RB F1 Team': 'RB F1 Team', 'Cadillac F1 Team': 'Cadillac F1 Team'}
NOW = {}   # driver -> (number, team name, team colour) at the latest race
for r in races:
    for e in r['Results']:
        t = e['Constructor']
        NOW[e['Driver']['driverId']] = (e['number'], SHORT.get(t['name'], t['name']), TEAMS.get(t['constructorId'], '#8a8a95'))


def refresh(page, prefix, table):
    s = open(ROOT + page, encoding='utf-8').read()
    pat = re.compile(r'<a href="' + prefix + r'-([a-z_]+)\.html" class="roster-card".*?</a>', re.S)
    blocks = list(pat.finditer(s))
    assert blocks, page
    fixed = []
    for b in blocks:
        ident = b.group(1)
        if ident not in table:          # not racing this season: no card (the profile page stays online)
            print(f'  {page}: {ident} is not in the {YEAR} standings, card removed')
            fixed.append((999, ''))
            continue
        pos, pts = table[ident]
        t = b.group(0)
        if prefix == 'driver':          # number, team and colour follow the driver's latest race
            num, tname, colour = NOW[ident]
            t = re.sub(r'(style="--team:)#[0-9A-Fa-f]{6}', rf'\g<1>{colour}', t, count=1)
            t = re.sub(r'(<span class="roster-num">)\d+', rf'\g<1>{num}', t, count=1)
            t = re.sub(r'(<span class="roster-team">)[^<]*', lambda z: z.group(1) + tname, t, count=1)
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
    for ident in table:
        if f'href="{prefix}-{ident}.html" class="roster-card"' not in new_s:
            print(f'  TODO {page}: no card for {ident} (racing in {YEAR}); needs a profile page')
    print(f'{page}: {len(blocks)} cards, top 3 now: ' + ', '.join(re.findall(r'roster-name">([^<]+)<', new_s)[:3]))


refresh('drivers.html', 'driver', dpos)
refresh('teams.html', 'team', tpos)


# ------------------------------------------------------------ drivers.html / teams.html: wins / podiums / poles line
d_w, d_p, d_pol = collections.Counter(), collections.Counter(), collections.Counter()
t_w, t_p, t_pol = collections.Counter(), collections.Counter(), collections.Counter()
for r in races:
    for e in r['Results']:
        d, t = e['Driver']['driverId'], e['Constructor']['constructorId']
        if e['position'] == '1':
            d_w[d] += 1
            t_w[t] += 1
        if e['position'] in ('1', '2', '3'):
            d_p[d] += 1
            t_p[t] += 1
        if e['grid'] == '1':          # official pole = the driver who actually starts P1
            d_pol[d] += 1
            t_pol[t] += 1


def stats_text(w, p, pol):
    parts = [f'{n}&nbsp;{one if n == 1 else many}' for n, one, many in ((w, 'win', 'wins'), (p, 'podium', 'podiums'), (pol, 'pole', 'poles')) if n]
    return ' &middot; '.join(parts)


def add_stats(page, prefix, w, p, pol, with_team_line):
    s = open(ROOT + page, encoding='utf-8').read()
    pat = re.compile(r'<a href="' + prefix + r'-([a-z_]+)\.html" class="roster-card".*?</a>', re.S)

    def fix(m):
        ident, t = m.group(1), m.group(0)
        line = stats_text(w[ident], p[ident], pol[ident])
        t = re.sub(r'<span class="roster-stats"[^>]*>.*?</span>', '', t, flags=re.S)           # idempotent
        t = re.sub(r'(<span class="roster-team">)([^<]*?)( &middot; [^<]*)?(</span>)', r'\g<1>\2\4', t) if with_team_line else \
            re.sub(r'\s*<span class="roster-team">\s*</span>', '', t)
        if not line:
            return t
        tag = f'<span class="roster-stats" data-round="{last_round}"> &middot; {line}</span>' if with_team_line else \
            f'<span class="roster-stats" data-round="{last_round}">{line}</span>'
        if with_team_line:
            return re.sub(r'(<span class="roster-team">[^<]*)(</span>)', lambda z: z.group(1) + tag + z.group(2), t, count=1)
        return re.sub(r'(<span class="roster-name">[^<]*</span>)', lambda z: z.group(1) + '\n                    <span class="roster-team">' + tag + '</span>', t, count=1)

    new = pat.sub(fix, s)
    if new != s:
        open(ROOT + page, 'w', encoding='utf-8', newline='').write(new)
    print(f'{page}: stats line on {len(re.findall("roster-stats", new))} cards')


add_stats('drivers.html', 'driver', d_w, d_p, d_pol, True)
add_stats('teams.html', 'team', t_w, t_p, t_pol, False)

# ---------------------------------------------------------------- every driver page links to all the others (readers, and Google finds the pages)
CARD = re.compile(r'<a href="(driver-[a-z_]+\.html)" class="roster-card".*?<span class="roster-name">([^<]+)</span>', re.S)
grid = CARD.findall(open(ROOT + 'drivers.html', encoding='utf-8').read())
assert len(grid) >= 18, 'roster cards not found in drivers.html'
for path in glob.glob(ROOT + 'driver-*.html'):
    page = os.path.basename(path)
    old = open(path, encoding='utf-8', newline='').read()
    nl = '\r\n' if '\r\n' in old else '\n'
    others = ', '.join(f'<a href="{h}">{n.strip()}</a>' for h, n in sorted(grid, key=lambda g: g[1].split()[-1]) if h != page)
    block = f'<p class="profile-more">More drivers: {others}.</p>'
    s = re.sub(r'<p class="profile-more">.*?</p>', lambda m: block, old, flags=re.S)
    if 'class="profile-more"' not in s:
        s, n = re.subn(r'(<div class="profile-links">.*?</div>)', lambda m: m.group(1) + nl + '            ' + block, old, count=1, flags=re.S)
        assert n == 1, page
    if s != old:
        open(path, 'w', encoding='utf-8', newline='').write(s)
