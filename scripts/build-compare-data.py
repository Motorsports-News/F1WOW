"""build-compare-data.py — data for compare.html (driver head-to-head tool).

Writes data/compare-2026.json and refreshes the static teammate table inside compare.html
(<!-- BUILD:TEAMMATES:START/END -->). Run after every race: `npm run compare-data`.

Grid = drivers in the latest round that has qualifying or race data (the current line-up).
Per-round 2026 data: qualifying position, grid, finish, points (GP + sprint).
Career totals: race entries, wins, podiums, poles (qualifying P1, 2003+), titles, debut season.
API responses are cached for the run in scripts/scratch-compare-cache/ (untracked) so a retry is cheap.
"""
import collections
import hashlib
import json
import os
import re
import sys
import time
import urllib.request

sys.stdout.reconfigure(encoding='utf-8')
ROOT = 'E:/Insta/'
YEAR = 2026
B = 'https://api.jolpi.ca/ergast/f1'
CACHE = ROOT + 'scripts/scratch-compare-cache/'
os.makedirs(CACHE, exist_ok=True)
FRESH = '--fresh' in sys.argv          # ignore cache (use after a race)

TEAM_NAME = {'RB F1 Team': 'Racing Bulls', 'Alpine F1 Team': 'Alpine', 'Haas F1 Team': 'Haas',
             'Cadillac F1 Team': 'Cadillac', 'Red Bull': 'Red Bull', 'Aston Martin': 'Aston Martin'}
TEAM_HEX = {'Mercedes': '#27F4D2', 'Red Bull': '#3671C6', 'Ferrari': '#E8002D', 'McLaren': '#FF8000',
            'Racing Bulls': '#6692FF', 'Alpine': '#FF87BC', 'Haas': '#B6BABD', 'Audi': '#C92D4B',
            'Williams': '#64C4FF', 'Aston Martin': '#229971', 'Cadillac': '#A7A9AC'}


OFFLINE = False   # Jolpica down: season data from the data/api snapshot, everything else from cache


def snapshot(path):
    """data/api mirror (scripts/build-api-snapshot.py) for season endpoints, else None."""
    m = re.match(rf'({YEAR}(?:/[a-z]+)?)(?:\.json)(?:\?limit=\d+(?:&offset=(\d+))?)?$', path)
    if not m:
        return None
    paged = m.group(2) is not None and m.group(1).split('/')[-1] in ('results', 'sprint', 'qualifying')
    f = ROOT + 'data/api/' + m.group(1) + (f'.o{m.group(2)}' if paged else '') + '.json'
    return json.load(open(f, encoding='utf-8')) if os.path.exists(f) else None


def get(path):
    global OFFLINE
    url = f'{B}/{path}'
    key = CACHE + hashlib.md5(url.encode()).hexdigest() + '.json'
    if OFFLINE:
        snap = snapshot(path)
        if snap:
            return snap
    if (not FRESH or OFFLINE) and os.path.exists(key):
        return json.load(open(key, encoding='utf-8'))
    for i in range(1 if OFFLINE else 4):
        try:
            time.sleep(0.9)
            data = json.load(urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'f1wow-compare'}), timeout=40))
            json.dump(data, open(key, 'w', encoding='utf-8'))
            return data
        except Exception as e:
            print('  retry', i + 1, path, e)
            time.sleep(4 * (i + 1))
    if not OFFLINE:
        print('  Jolpica unreachable: using data/api snapshot + cache (career totals topped up from the snapshot)')
        OFFLINE = True
        return get(path)
    raise SystemExit('API failed and nothing cached: ' + path)


def pages(path, key):
    out, off = [], 0
    while True:
        sep = '&' if '?' in path else '?'
        m = get(f'{path}{sep}limit=100&offset={off}')['MRData']
        out += m['RaceTable']['Races']
        off += 100
        if off >= int(m['total']):
            return out


def merge(races, key):
    by = collections.OrderedDict()
    for r in races:
        rd = int(r['round'])
        if rd not in by:
            by[rd] = {'round': rd, 'name': r['raceName'], 'loc': r['Circuit']['Location']['locality'], 'date': r['date'], key: []}
        by[rd][key] += r[key]
    return by


print('season data...')
res = merge(pages(f'{YEAR}/results.json', 'Results'), 'Results')
qual = merge(pages(f'{YEAR}/qualifying.json', 'QualifyingResults'), 'QualifyingResults')
spr = merge(pages(f'{YEAR}/sprint.json', 'SprintResults'), 'SprintResults')
standings = get(f'{YEAR}/driverstandings.json')['MRData']['StandingsTable']['StandingsLists'][0]['DriverStandings']
schedule = get(f'{YEAR}.json?limit=30')['MRData']['RaceTable']['Races']

# current grid: latest round with qualifying or results
latest = max(list(qual) + list(res))
src = res[latest]['Results'] if latest in res and len(res[latest]['Results']) >= 18 else qual[latest]['QualifyingResults']
grid_ids = [x['Driver']['driverId'] for x in src]
print('grid from round', latest, len(grid_ids), 'drivers')

std = {x['Driver']['driverId']: x for x in standings}
rounds = []
for r in schedule:
    rd = int(r['round'])
    if rd in res or rd in qual:
        rounds.append({'round': rd, 'name': r['raceName'].replace(' Grand Prix', ''), 'loc': r['Circuit']['Location']['locality'],
                       'raced': rd in res, 'sprint': rd in spr})

drivers = {}
for did in grid_ids:
    q_entry = next((x for x in (qual.get(latest, {}).get('QualifyingResults', []) + res.get(latest, {}).get('Results', []))
                    if x['Driver']['driverId'] == did), None)
    d = q_entry['Driver']
    team = TEAM_NAME.get(q_entry['Constructor']['name'], q_entry['Constructor']['name'])
    per = []
    for rr in rounds:
        rd = rr['round']
        q = next((x for x in qual.get(rd, {}).get('QualifyingResults', []) if x['Driver']['driverId'] == did), None)
        g = next((x for x in res.get(rd, {}).get('Results', []) if x['Driver']['driverId'] == did), None)
        s = next((x for x in spr.get(rd, {}).get('SprintResults', []) if x['Driver']['driverId'] == did), None)
        if not q and not g:
            per.append(None)        # did not take part
            continue
        per.append({
            'q': int(q['position']) if q else None,
            'g': int(g['grid']) if g and g['grid'] != '0' else (0 if g else None),
            'f': int(g['position']) if g and g['positionText'].isdigit() else None,
            'st': (g['positionText'] if not g['positionText'].isdigit() else '') if g else '',
            'p': (float(g['points']) if g else 0) + (float(s['points']) if s else 0),
            'team': TEAM_NAME.get((g or q)['Constructor']['name'], (g or q)['Constructor']['name']),
        })
    drivers[did] = {'id': did, 'given': d['givenName'], 'family': d['familyName'], 'code': d.get('code', ''),
                    'num': d.get('permanentNumber', ''), 'nat': d.get('nationality', ''), 'dob': d.get('dateOfBirth', ''),
                    'team': team, 'colour': TEAM_HEX.get(team, '#888888'),
                    'pos': int(std[did]['position']) if did in std else None,
                    'pts': float(std[did]['points']) if did in std else 0.0,
                    'page': os.path.exists(f'{ROOT}driver-{did}.html'), 'rounds': per}

print('champions by season...')
# Jolpica only serves standings per season, so titles = seasons whose final P1 is the driver.
CHAMPIONS = {}
first_debut = 2001
for yr in range(first_debut, YEAR):
    L = get(f'{yr}/driverstandings/1.json')['MRData']['StandingsTable']['StandingsLists']
    if L:
        CHAMPIONS[yr] = L[0]['DriverStandings'][0]['Driver']['driverId']
total_rounds = len(schedule)
if res and max(res) == total_rounds and len(res[total_rounds]['Results']) >= 18:   # current season finished
    CHAMPIONS[YEAR] = standings[0]['Driver']['driverId']
print('  ', {y: c for y, c in CHAMPIONS.items() if y >= 2014})
# Poles: the driver-scoped qualifying/1 filter is unreliable on Jolpica (returned all of Hadjar's
# qualifying results), so count from the global pole list (qualifying P1, 2003+) instead.
POLES = collections.Counter()
for r in pages('qualifying/1.json', 'QualifyingResults'):
    if int(r['season']) >= 2003 and int(r['season']) < YEAR:
        POLES[r['QualifyingResults'][0]['Driver']['driverId']] += 1
for rd, q in qual.items():
    p1 = next((x for x in q['QualifyingResults'] if x['position'] == '1'), None)
    if p1:
        POLES[p1['Driver']['driverId']] += 1
# newest round in the cached season results = the round the cached career queries are current to
CACHED_LAST = 0
for off in range(0, 1000, 100):
    k = CACHE + hashlib.md5(f'{B}/{YEAR}/results.json?limit=100&offset={off}'.encode()).hexdigest() + '.json'
    if os.path.exists(k):
        CACHED_LAST = max([CACHED_LAST] + [int(r['round']) for r in json.load(open(k, encoding='utf-8'))['MRData']['RaceTable']['Races']])
print('career totals...' + (f' (offline: adding rounds after {CACHED_LAST})' if OFFLINE else ''))
for did, d in drivers.items():
    c = {}
    first = get(f'drivers/{did}/results.json?limit=1')['MRData']
    c['starts'] = int(first['total'])
    c['debut'] = int(first['RaceTable']['Races'][0]['season']) if first['RaceTable']['Races'] else None
    c['wins'] = int(get(f'drivers/{did}/results/1.json?limit=1')['MRData']['total'])
    c['podiums'] = c['wins'] + sum(int(get(f'drivers/{did}/results/{p}.json?limit=1')['MRData']['total']) for p in (2, 3))
    if OFFLINE:   # cached career queries predate the snapshot's newest rounds: add those rounds
        for rd, race in res.items():
            e = next((x for x in race['Results'] if x['Driver']['driverId'] == did), None)
            if e and rd > CACHED_LAST:
                c['starts'] += 1
                c['wins'] += e['position'] == '1'
                c['podiums'] += e['position'] in ('1', '2', '3')
    c['poles'] = POLES.get(did, 0)
    c['titles'] = sum(1 for yr, champ in CHAMPIONS.items() if champ == did)
    d['career'] = c
    print(f"  {d['family']:12} starts {c['starts']:3} wins {c['wins']:3} podiums {c['podiums']:3} poles {c['poles']:3} titles {c['titles']}")

data = {'season': YEAR, 'updated': time.strftime('%Y-%m-%d'), 'lastRound': max(res) if res else 0,
        'rounds': rounds, 'drivers': drivers}
os.makedirs(ROOT + 'data', exist_ok=True)
json.dump(data, open(ROOT + 'data/compare-2026.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('wrote data/compare-2026.json', os.path.getsize(ROOT + 'data/compare-2026.json'), 'bytes')


# ---------------------------------------------------------------- static teammate table (crawlable)
def h2h(a, b):
    qa = qb = ra = rb = 0
    for x, y in zip(a['rounds'], b['rounds']):
        if not x or not y or x['team'] != y['team']:
            continue
        if x['q'] and y['q']:
            qa += x['q'] < y['q']
            qb += y['q'] < x['q']
        fx = x['f'] or 99
        fy = y['f'] or 99
        if x['f'] or y['f']:
            ra += fx < fy
            rb += fy < fx
    return qa, qb, ra, rb


teams = collections.OrderedDict()
for d in sorted(drivers.values(), key=lambda d: (d['pos'] or 99)):
    teams.setdefault(d['team'], []).append(d)
rows = []
for team, ds in teams.items():
    if len(ds) != 2:
        continue
    a, b = ds
    qa, qb, ra, rb = h2h(a, b)
    rows.append(f'''                        <tr style="--team:{a['colour']}">
                            <td class="tm-team">{team}</td>
                            <td><a href="compare.html?a={a['id']}&amp;b={b['id']}" title="{a['given']} {a['family']} vs {b['given']} {b['family']}">{a['family']} v {b['family']}</a></td>
                            <td class="tm-num">{qa}&ndash;{qb}</td>
                            <td class="tm-num">{ra}&ndash;{rb}</td>
                            <td class="tm-num">{a['pts']:g}&ndash;{b['pts']:g}</td>
                        </tr>''')
TABLE = f'''                <div class="table-wrap"><table class="tm-table">
                    <caption class="visually-hidden">2026 teammate head-to-heads, qualifying, race and points</caption>
                    <thead><tr><th scope="col">Team</th><th scope="col">Teammates</th><th scope="col">Qualifying</th><th scope="col">Race</th><th scope="col">Points</th></tr></thead>
                    <tbody>
{chr(10).join(rows)}
                    </tbody>
                </table></div>
                <p class="cmp-note">Rounds where both drivers raced for the same team. Race head-to-head counts a classified finish ahead of a retirement. Updated after round {data['lastRound']}.</p>'''

page = ROOT + 'compare.html'
if os.path.exists(page):
    s = open(page, encoding='utf-8').read()
    a = s.index('<!-- BUILD:TEAMMATES:START -->') + len('<!-- BUILD:TEAMMATES:START -->')
    b = s.index('<!-- BUILD:TEAMMATES:END -->')
    s = s[:a] + '\n' + TABLE + '\n                ' + s[b:]
    open(page, 'w', encoding='utf-8', newline='').write(s)
    print('compare.html teammate table updated:', len(rows), 'pairs')
