"""build-compare-data.py — data for compare.html (driver head-to-head tool).

Writes data/compare-<season>.json and refreshes the static teammate table inside compare.html
(<!-- BUILD:TEAMMATES:START/END -->). Run after every race: `npm run compare-data`.

Grid = drivers in the latest round that has qualifying or race data (the current line-up).
Per-round season data: qualifying position, grid, finish, points (GP + sprint).
Career totals: race entries, wins, podiums, poles (qualifying P1, 2003+), titles, debut season.
API responses are cached for the run in scripts/scratch-compare-cache/ (untracked) so a retry is cheap.
"""
import collections
import datetime
import hashlib
import json
import os
import re
import sys
import time
import urllib.request

sys.stdout.reconfigure(encoding='utf-8')
from season import COMPARE, OFFLINE as NO_NET, RESULTS_YEAR as YEAR, ROOT, mrdata  # noqa: E402
B = 'https://api.jolpi.ca/ergast/f1'
CACHE = ROOT + 'scripts/scratch-compare-cache/'
os.makedirs(CACHE, exist_ok=True)
FRESH = '--fresh' in sys.argv          # ignore cache (use after a race)

TEAM_NAME = {'RB F1 Team': 'Racing Bulls', 'Alpine F1 Team': 'Alpine', 'Haas F1 Team': 'Haas',
             'Cadillac F1 Team': 'Cadillac', 'Red Bull': 'Red Bull', 'Aston Martin': 'Aston Martin'}
TEAM_HEX = {'Mercedes': '#27F4D2', 'Red Bull': '#3671C6', 'Ferrari': '#E8002D', 'McLaren': '#FF8000',
            'Racing Bulls': '#6692FF', 'Alpine': '#FF87BC', 'Haas': '#B6BABD', 'Audi': '#C92D4B',
            'Williams': '#64C4FF', 'Aston Martin': '#229971', 'Cadillac': '#A7A9AC'}


OFFLINE = NO_NET   # Jolpica down: season data from the data/api snapshot, everything else from cache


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
    if NO_NET:
        raise LookupError('offline and not cached: ' + path)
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

FINISHED = re.compile(r'^(Finished|Lapped|\+\d+ Laps?)$')


def race_status(g):
    """'' for a finish; else a code: R retired (even if classified), D DSQ, W DNS, N not classified..."""
    if not g:
        return ''
    if not g['positionText'].isdigit():
        return g['positionText']
    if FINISHED.match(g['status']):
        return ''
    return 'D' if g['status'] == 'Disqualified' else 'R'


def credited_pole(quali_p1, grid1, quali_p1_grid):
    """Official pole: fastest qualifier, unless he started lower (grid penalty) and someone else started P1.
    Matches F1/FIA practice (Spa 2023 -> Leclerc, Las Vegas 2026 -> Verstappen); a fastest qualifier who
    does not start (Monaco 2021, grid 1 kept) keeps the pole."""
    if quali_p1 and grid1 and grid1 != quali_p1 and quali_p1_grid not in (None, 1):
        return grid1
    return quali_p1 or grid1


POLE_OF = {}
for rd in sorted(set(qual) | set(res)):
    qp1 = next((x['Driver']['driverId'] for x in qual.get(rd, {}).get('QualifyingResults', []) if x['position'] == '1'), None)
    g1 = next((x['Driver']['driverId'] for x in res.get(rd, {}).get('Results', []) if x['grid'] == '1'), None)
    qg = next((int(x['grid']) for x in res.get(rd, {}).get('Results', []) if x['Driver']['driverId'] == qp1), None)
    POLE_OF[rd] = credited_pole(qp1, g1, qg) if rd in res else qp1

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
            'pole': POLE_OF.get(rd) == did,
            'q': int(q['position']) if q else None,
            'g': int(g['grid']) if g and g['grid'] != '0' else (0 if g else None),
            'f': int(g['position']) if g and g['positionText'].isdigit() else None,
            'st': race_status(g),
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
    own = mrdata(yr, 'driverstandings')   # our own archive of a finished season first
    L = (own or get(f'{yr}/driverstandings/1.json')['MRData'])['StandingsTable']['StandingsLists']
    if L:
        CHAMPIONS[yr] = L[0]['DriverStandings'][0]['Driver']['driverId']
total_rounds = len(schedule)
if res and max(res) == total_rounds and len(res[total_rounds]['Results']) >= 18:   # current season finished
    CHAMPIONS[YEAR] = standings[0]['Driver']['driverId']
print('  ', {y: c for y, c in CHAMPIONS.items() if y >= 2014})
# Poles: the driver-scoped qualifying/1 filter is unreliable on Jolpica (returned all of Hadjar's
# qualifying results), so count from the global pole list (qualifying P1, 2003+) instead.
QP1 = {(int(r['season']), int(r['round'])): r['QualifyingResults'][0]['Driver']['driverId']
       for r in pages('qualifying/1.json', 'QualifyingResults')}
G1 = {(int(r['season']), int(r['round'])): r['Results'][0]['Driver']['driverId']
      for r in pages('grid/1/results.json', 'Results')}
POLES = collections.Counter()
for key in set(QP1) | set(G1):
    if key[0] >= YEAR:
        continue
    q, g = QP1.get(key), G1.get(key)
    if q and g and q != g:            # need the fastest qualifier's grid slot to tell penalty from DNS
        own = mrdata(key[0], 'results')
        if own:                       # a season we archived ourselves
            qg = next((int(x['grid']) for r in own['RaceTable']['Races'] if int(r['round']) == key[1] for x in r['Results'] if x['Driver']['driverId'] == q), None)
        else:
            e = get(f'{key[0]}/{key[1]}/drivers/{q}/results.json')['MRData']['RaceTable']['Races']
            qg = int(e[0]['Results'][0]['grid']) if e else None
        POLES[credited_pole(q, g, qg)] += 1   # grid 0 = pit-lane start, a penalty too
    else:
        POLES[q or g] += 1
for rd, who in POLE_OF.items():
    if who:
        POLES[who] += 1
# newest round in the cached season results = the round the cached career queries are current to
CACHED_LAST = 0
for off in range(0, 1000, 100):
    k = CACHE + hashlib.md5(f'{B}/{YEAR}/results.json?limit=100&offset={off}'.encode()).hexdigest() + '.json'
    if os.path.exists(k):
        CACHED_LAST = max([CACHED_LAST] + [int(r['round']) for r in json.load(open(k, encoding='utf-8'))['MRData']['RaceTable']['Races']])
# Career totals: Jolpica's history has small errors (e.g. Sainz Brazil 2015 marked Retired, not DNS) and
# no withdrawn entries, so the published numbers start from a verified reference (official F1 stats as
# shown on Wikipedia) and add only the races run after it. Our own count is printed when it disagrees.
REF = json.load(open(ROOT + 'data/career-reference.json', encoding='utf-8'))
REF_SEASON, REF_ROUND = REF['asOf']['season'], REF['asOf']['round']
NOT_STARTED = ('Did not start', 'Withdrew', 'Did not qualify', 'Did not prequalify', 'Injury')


def with_reference(did, own):
    ref = REF['drivers'].get(did)
    if not ref:
        print(f'  ! {did}: no reference entry, using Jolpica count (verify by hand)')
        return own
    r = dict(zip(REF['fields'], ref))
    assert YEAR <= REF_SEASON + 1, 'career-reference.json is more than a season old: re-verify it'
    if YEAR >= REF_SEASON:                       # add races after the reference date
        for rd, race in res.items():
            if YEAR == REF_SEASON and rd <= REF_ROUND:
                continue
            e = next((x for x in race['Results'] if x['Driver']['driverId'] == did), None)
            if not e:
                continue
            r['entries'] += 1
            r['starts'] += e['status'] not in NOT_STARTED
            r['wins'] += e['position'] == '1' and e['positionText'] == '1'
            r['podiums'] += e['positionText'] in ('1', '2', '3')
            r['poles'] += POLE_OF.get(rd) == did
        if YEAR > REF_SEASON and CHAMPIONS.get(YEAR) == did:
            r['titles'] += 1
    jolpica = {'starts': own['starts'], 'wins': own['wins'], 'podiums': own['podiums'], 'poles': own['poles'], 'titles': own['titles']}
    diff = {k: f'{v} vs ref {r[k]}' for k, v in jolpica.items() if k != 'starts' and v != r[k]}
    if diff:
        print(f'  note {did}: Jolpica count differs from reference: {diff}')
    return r


print('career totals...' + (f' (offline: adding rounds after {CACHED_LAST})' if OFFLINE else ''))
for did, d in drivers.items():
    c = {}
    if NO_NET and did in REF['drivers']:   # rehearsal: reference + this season's races, no career queries
        d['career'] = with_reference(did, dict.fromkeys(('starts', 'wins', 'podiums', 'poles', 'titles'), 0))
        continue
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
    d['career'] = with_reference(did, c)
    c = d['career']
    print(f"  {d['family']:12} starts {c['starts']:3} wins {c['wins']:3} podiums {c['podiums']:3} poles {c['poles']:3} titles {c['titles']}")

# summer break = the longest gap between races in July-September; the page's "after the break" filter starts there
gaps = [(datetime.date.fromisoformat(b['date']) - datetime.date.fromisoformat(a['date']), int(b['round'])) for a, b in zip(schedule, schedule[1:]) if b['date'][5:7] in ('08', '09')]
data = {'season': YEAR, 'breakRound': max(gaps)[1] if gaps else 0, 'updated': time.strftime('%Y-%m-%d'), 'lastRound': max(res) if res else 0,
        'rounds': rounds, 'drivers': drivers}
os.makedirs(ROOT + 'data', exist_ok=True)
json.dump(data, open(COMPARE, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('wrote', COMPARE, os.path.getsize(COMPARE), 'bytes')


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
                    <caption class="visually-hidden">{YEAR} teammate head-to-heads, qualifying, race and points</caption>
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
