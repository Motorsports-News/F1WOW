"""build-api-snapshot.py — static mirror of the Jolpica endpoints the site uses, in data/api/.

script.js `cachedJson()` falls back to these files when Jolpica is down (it was down for days after
the 2026 Abu Dhabi GP: Cloudflare 530 / error 1033), so standings, the championship graph, the race hub
and the calculator never drop back to the stale hardcoded tables.

Usage (after every race, part of `npm run compare-data`):
  python scripts/build-api-snapshot.py               # live Jolpica (falls back to cache per endpoint)
  python scripts/build-api-snapshot.py --openf1 23:11436
      # Jolpica lacks round 23: build its race result from OpenF1 session 11436 (race session key)
Standings are always recomputed from the merged race + sprint results, then checked against
OpenF1's championship tables when --openf1 is used.
"""
import collections
import hashlib
import json
import os
import sys
import time
import urllib.request

sys.stdout.reconfigure(encoding='utf-8')
from season import CURRENT_YEAR as YEAR, OFFLINE as NO_NET, ROOT  # noqa: E402
B = 'https://api.jolpi.ca/ergast/f1'
CACHE = ROOT + 'scripts/scratch-compare-cache/'
OUT = ROOT + 'data/api/'
OPENF1 = 'https://api.openf1.org/v1/'
os.makedirs(CACHE, exist_ok=True)


def http_json(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'f1wow-snapshot'})
    return json.load(urllib.request.urlopen(req, timeout=30))


JOLPICA_UP = not NO_NET


def get(path):
    """Live Jolpica first (refreshes the cache); the cached copy when Jolpica is down."""
    global JOLPICA_UP
    url = f'{B}/{path}'
    key = CACHE + hashlib.md5(url.encode()).hexdigest() + '.json'
    if JOLPICA_UP:
        for i in range(3):
            try:
                time.sleep(0.9)
                data = http_json(url)
                json.dump(data, open(key, 'w', encoding='utf-8'))
                return data
            except Exception as e:
                print('  jolpica', path, e)
                time.sleep(3 * (i + 1))
        JOLPICA_UP = False
        print('  Jolpica unreachable — using cached responses')
    if os.path.exists(key):
        return json.load(open(key, encoding='utf-8'))
    raise SystemExit('no live data and no cache for ' + path)


def races_of(path):
    out, off = [], 0
    while True:
        m = get(f'{path}?limit=100&offset={off}')['MRData']
        out += m['RaceTable']['Races']
        off += 100
        if off >= int(m['total']):
            return out


def merge(races, key):
    by = collections.OrderedDict()
    for r in races:
        rd = int(r['round'])
        if rd not in by:
            by[rd] = {k: v for k, v in r.items() if k != key}
            by[rd][key] = []
        by[rd][key] += r[key]
    return by


def fmt_ms(ms):
    h, rem = divmod(ms, 3600000)
    m, rem = divmod(rem, 60000)
    s = rem / 1000
    return f'{h}:{m:02d}:{s:06.3f}' if h else f'{m}:{s:06.3f}'


def round_from_openf1(rd, session, schedule, qual):
    """A Jolpica-shaped race entry for round `rd` built from an OpenF1 race session."""
    f = lambda e: http_json(f'{OPENF1}{e}?session_key={session}')
    res, pos, laps = f('session_result'), f('position'), f('laps')
    time.sleep(1)
    by_num = {x['number']: x for x in qual[rd]['QualifyingResults']}
    grid = {}
    for p in sorted(pos, key=lambda p: p['date']):
        grid.setdefault(p['driver_number'], p['position'])
    best = {}
    for lp in laps:
        if lp.get('lap_duration'):
            n = lp['driver_number']
            if n not in best or lp['lap_duration'] < best[n][0]:
                best[n] = (lp['lap_duration'], lp['lap_number'])
    fl_rank = {n: i + 1 for i, (n, _) in enumerate(sorted(best.items(), key=lambda kv: kv[1][0]))}
    classified = sorted([r for r in res if r.get('position')], key=lambda r: r['position'])
    retired = sorted([r for r in res if not r.get('position')], key=lambda r: -(r.get('number_of_laps') or 0))
    win_ms = int(os.environ.get('WINNER_MS', '0'))   # race time of the winner, from the official report
    out = []
    for i, r in enumerate(classified + retired):
        q = by_num[str(r['driver_number'])]
        e = {'number': q['number'], 'position': str(i + 1),
             'positionText': str(r['position']) if r.get('position') else 'R',
             'points': f"{r['points']:g}", 'Driver': q['Driver'], 'Constructor': q['Constructor'],
             'grid': str(grid.get(r['driver_number'], 0)), 'laps': str(r.get('number_of_laps') or 0)}
        gap = r.get('gap_to_leader')
        if not r.get('position'):
            e['status'] = 'Did not start' if r.get('dns') else 'Retired'
        elif isinstance(gap, str):
            e['status'] = 'Lapped'
        else:
            e['status'] = 'Finished'
            if i == 0 and win_ms:
                e['Time'] = {'millis': str(win_ms), 'time': fmt_ms(win_ms)}
            elif i and win_ms:
                e['Time'] = {'millis': str(win_ms + round(gap * 1000)), 'time': f'+{gap:.3f}'}
        if r['driver_number'] in best:
            t, lap = best[r['driver_number']]
            e['FastestLap'] = {'rank': str(fl_rank[r['driver_number']]), 'lap': str(lap),
                               'Time': {'time': fmt_ms(round(t * 1000))}}
        out.append(e)
    race = {k: v for k, v in next(s for s in schedule if int(s['round']) == rd).items()
            if k not in ('FirstPractice', 'SecondPractice', 'ThirdPractice', 'Qualifying', 'Sprint', 'SprintQualifying')}
    race['Results'] = out
    return race


def countback_key(points, finishes):
    hist = collections.Counter(finishes)
    return (-points,) + tuple(-hist[p] for p in range(1, 30))


def standings(results, sprints, rd_last):
    drv, con = {}, {}
    for rd, race in results.items():
        for e in race['Results']:
            d = drv.setdefault(e['Driver']['driverId'], {'Driver': e['Driver'], 'pts': 0.0, 'fin': [], 'cons': []})
            d['pts'] += float(e['points'])
            if e['positionText'].isdigit():
                d['fin'].append(int(e['position']))
            if e['Constructor'] not in d['cons']:
                d['cons'].append(e['Constructor'])
            c = con.setdefault(e['Constructor']['constructorId'], {'Constructor': e['Constructor'], 'pts': 0.0, 'fin': []})
            c['pts'] += float(e['points'])
            if e['positionText'].isdigit():
                c['fin'].append(int(e['position']))
    for rd, race in sprints.items():
        for e in race['SprintResults']:
            drv[e['Driver']['driverId']]['pts'] += float(e['points'])
            con[e['Constructor']['constructorId']]['pts'] += float(e['points'])
    num = lambda x: f'{x:g}'
    D = sorted(drv.values(), key=lambda d: countback_key(d['pts'], d['fin']))
    C = sorted(con.values(), key=lambda c: countback_key(c['pts'], c['fin']))
    ds = [{'position': str(i + 1), 'positionText': str(i + 1), 'points': num(d['pts']), 'wins': str(d['fin'].count(1)),
           'Driver': d['Driver'], 'Constructors': d['cons'][-1:]} for i, d in enumerate(D)]
    cs = [{'position': str(i + 1), 'positionText': str(i + 1), 'points': num(c['pts']), 'wins': str(c['fin'].count(1)),
           'Constructor': c['Constructor']} for i, c in enumerate(C)]
    wrap = lambda key, rows, kind: {'MRData': {'series': 'f1', 'url': f'{B}/{YEAR}/{kind}.json', 'limit': '100', 'offset': '0',
                                               'total': str(len(rows)), 'StandingsTable': {'season': str(YEAR), 'round': str(rd_last),
                                               'StandingsLists': [{'season': str(YEAR), 'round': str(rd_last), key: rows}]}}}
    return wrap('DriverStandings', ds, 'driverstandings'), wrap('ConstructorStandings', cs, 'constructorstandings')


def race_table(races, path, total, offset=0, limit=None):
    return {'MRData': {'series': 'f1', 'url': f'{B}/{path}.json', 'limit': str(limit or max(total, 1)), 'offset': str(offset),
                       'total': str(total), 'RaceTable': {'season': str(YEAR), 'Races': races}}}


def write(rel, data):
    p = OUT + rel
    os.makedirs(os.path.dirname(p), exist_ok=True)
    json.dump(data, open(p, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))


def paged(by_round, key, path):
    """Jolpica paginates by result entry, 100 per page: write path.json (all) + path.o{N}.json pages."""
    flat = [(rd, e) for rd, race in by_round.items() for e in race[key]]
    total = len(flat)
    write(f'{path}.json', race_table([dict(r) for r in by_round.values()], path, total))
    for off in range(0, total, 100):
        chunk, races = flat[off:off + 100], collections.OrderedDict()
        for rd, e in chunk:
            races.setdefault(rd, {**{k: v for k, v in by_round[rd].items() if k != key}, key: []})[key].append(e)
        write(f'{path}.o{off}.json' if off else f'{path}.o0.json', race_table(list(races.values()), path, total, off, 100))


openf1 = dict(a.split(':') for a in sys.argv[sys.argv.index('--openf1') + 1:] if ':' in a) if '--openf1' in sys.argv else {}
schedule = get(f'{YEAR}.json?limit=30')['MRData']['RaceTable']['Races']
results = merge(races_of(f'{YEAR}/results.json'), 'Results')
qual = merge(races_of(f'{YEAR}/qualifying.json'), 'QualifyingResults')
sprints = merge(races_of(f'{YEAR}/sprint.json'), 'SprintResults')
for rd_s, sess in openf1.items():
    rd = int(rd_s)
    if rd in results and len(results[rd]['Results']) >= 18:
        print(f'round {rd} already in Jolpica — OpenF1 not needed')
        continue
    results[rd] = round_from_openf1(rd, sess, schedule, qual)
    print(f'round {rd} built from OpenF1 session {sess}:', [e['Driver']['code'] for e in results[rd]['Results'][:5]])
results = collections.OrderedDict(sorted(results.items()))
if not results:   # new season, round 1 not raced yet: publish the schedule only, results pages keep last season
    write(f'{YEAR}.json', race_table(schedule, str(YEAR), len(schedule)))
    json.dump({'updated': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()), 'year': YEAR, 'lastRound': 0, 'complete': False, 'source': 'jolpica'},
              open(OUT + 'meta.json', 'w'), separators=(',', ':'))
    print(f'{YEAR}: no race results yet, schedule written ({len(schedule)} rounds)')
    sys.exit(0)
last = max(results)
dstand, cstand = standings(results, sprints, last)

if openf1:   # cross-check against OpenF1's own championship tables
    sess = list(openf1.values())[-1]
    of_d = {r['driver_number']: r['points_current'] for r in http_json(f'{OPENF1}championship_drivers?session_key={sess}')}
    num_of = {e['Driver']['driverId']: int(e['number']) for race in results.values() for e in race['Results']}
    bad = [(x['Driver']['code'], x['points'], of_d.get(num_of[x['Driver']['driverId']]))
           for x in dstand['MRData']['StandingsTable']['StandingsLists'][0]['DriverStandings']
           if num_of[x['Driver']['driverId']] in of_d and float(x['points']) != of_d[num_of[x['Driver']['driverId']]]]
    print('driver points vs OpenF1:', 'all match' if not bad else bad)

write(f'{YEAR}.json', race_table(schedule, str(YEAR), len(schedule)))
write(f'{YEAR}/driverstandings.json', dstand)
write(f'{YEAR}/constructorstandings.json', cstand)
paged(results, 'Results', f'{YEAR}/results')
paged(sprints, 'SprintResults', f'{YEAR}/sprint')
paged(qual, 'QualifyingResults', f'{YEAR}/qualifying')
winners = [{**{k: v for k, v in r.items() if k != 'Results'}, 'Results': r['Results'][:1]} for r in results.values()]
write(f'{YEAR}/results/1.json', race_table(winners, f'{YEAR}/results/1', len(winners)))
for rd, r in results.items():
    write(f'{YEAR}/{rd}/results.json', race_table([r], f'{YEAR}/{rd}/results', len(r['Results'])))
# complete = every scheduled round has results: the site then serves this snapshot first and stops calling Jolpica for that season (script.js cachedJson)
json.dump({'updated': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()), 'year': YEAR, 'lastRound': last,
           'complete': bool(schedule) and last >= max(int(r['round']) for r in schedule),
           'source': 'jolpica' if JOLPICA_UP else 'jolpica-cache+openf1'},
          open(OUT + 'meta.json', 'w'), separators=(',', ':'))
for row in cstand['MRData']['StandingsTable']['StandingsLists'][0]['ConstructorStandings'][:5]:
    print(' ', row['position'], row['Constructor']['name'], row['points'])
print('snapshot written to data/api/ — last round', last)
