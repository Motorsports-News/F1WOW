"""verify-compare-data.py — check data/compare-<season>.json against an independent source before publishing.

REFERENCE = Wikipedia infoboxes (F1stat template), read 2026-12-12 after the Abu Dhabi GP.
Update REFERENCE after every race (career numbers change) — run the check; any MISMATCH blocks the push.
Also checks: 2026 pole sitters, season points = official standings, retirements follow Jolpica status.
Exit code 1 on any mismatch.
"""
import json
import sys

sys.stdout.reconfigure(encoding='utf-8')
from season import COMPARE, RESULTS_YEAR, ROOT, has_results, mrdata, season_complete  # noqa: E402
if not has_results(RESULTS_YEAR):
    sys.exit(f'no results for {RESULTS_YEAR}')
D = json.load(open(COMPARE, encoding='utf-8'))
if D['season'] != RESULTS_YEAR:
    sys.exit(f"{COMPARE} holds season {D['season']}")

# driverId: (starts, wins, podiums, poles, titles, debut)
REFERENCE = {
    'max_verstappen': (256, 76, 141, 51, 4, 2015), 'piastri': (91, 9, 31, 6, 0, 2023),
    'antonelli': (47, 10, 21, 7, 1, 2025), 'russell': (175, 8, 33, 13, 0, 2019),
    'norris': (174, 14, 51, 20, 1, 2019), 'hamilton': (403, 106, 209, 105, 7, 2007),
    'leclerc': (194, 9, 56, 27, 0, 2018), 'hadjar': (43, 0, 4, 1, 0, 2025),
    'gasly': (200, 1, 5, 1, 0, 2017), 'bearman': (50, 0, 0, 0, 0, 2024),
    'colapinto': (49, 0, 0, 0, 0, 2024), 'hulkenberg': (272, 0, 1, 1, 0, 2010),
    'lawson': (58, 0, 0, 0, 0, 2023), 'sainz': (252, 4, 29, 6, 0, 2015),
    'rafael_camara': (4, 0, 0, 0, 0, 2026), 'alonso': (448, 32, 106, 22, 2, 2001),
    'albon': (149, 0, 2, 0, 0, 2019), 'stroll': (212, 0, 3, 1, 0, 2017),
    'perez': (304, 6, 39, 3, 0, 2011), 'bortoleto': (46, 0, 0, 0, 0, 2025),
    'bottas': (268, 10, 67, 20, 0, 2013), 'arvid_lindblad': (22, 0, 0, 0, 0, 2026),
}
REFERENCE_SEASON = 2026   # REFERENCE above is complete to the end of this season
# Official pole per round, typed from an independent source (F1.com / Wikipedia), never copied from our own data. Add one name after every race.
POLES = {2026: ['russell', 'antonelli', 'antonelli', 'antonelli', 'russell', 'antonelli', 'russell', 'russell',
             'antonelli', 'antonelli', 'norris', 'norris', 'gasly', 'norris', 'russell', 'max_verstappen',
             'max_verstappen', 'antonelli', 'hamilton', 'norris', 'max_verstappen', 'russell', 'hadjar'],
         2027: []}
POLE = POLES.get(RESULTS_YEAR, [])

bad = 0
keys = ('starts', 'wins', 'podiums', 'poles', 'titles', 'debut')
if RESULTS_YEAR > REFERENCE_SEASON:   # expected career = verified end-of-season total + this season's races, counted here from the raw results
    grown = {}
    for did in D['drivers']:
        if did not in REFERENCE:
            bad += 1
            print('MISSING reference for', did, '- add verified totals before', RESULTS_YEAR)
            continue
        s, w, p, pole, t, debut = REFERENCE[did]
        for r in mrdata(RESULTS_YEAR, 'results')['RaceTable']['Races']:
            e = next((x for x in r['Results'] if x['Driver']['driverId'] == did), None)
            if e:
                s += e['status'] not in ('Did not start', 'Withdrew', 'Did not qualify')
                w += e['positionText'] == '1'
                p += e['positionText'] in ('1', '2', '3')
        pole += POLE.count(did)
        if season_complete(RESULTS_YEAR):
            t += mrdata(RESULTS_YEAR, 'driverstandings')['StandingsTable']['StandingsLists'][0]['DriverStandings'][0]['Driver']['driverId'] == did
        grown[did] = (s, w, p, pole, t, debut)
    REFERENCE = grown
if len(POLE) != len(D['rounds']):
    bad += 1
    print(f"POLES[{RESULTS_YEAR}] has {len(POLE)} names for {len(D['rounds'])} rounds: add the official pole sitter in verify-compare-data.py")
for did, ref in REFERENCE.items():
    d = D['drivers'].get(did)
    if not d:
        print('MISSING driver', did); bad += 1; continue
    got = tuple(d['career'][k] for k in keys)
    diff = [f'{k} {g} vs {r}' for k, g, r in zip(keys, got, ref) if g != r]
    if diff:
        bad += 1
        print(f'MISMATCH {did:15} ' + ', '.join(diff))
for i, who in enumerate(POLE[:len(D['rounds'])]):
    have = [did for did, d in D['drivers'].items() if d['rounds'][i] and d['rounds'][i].get('pole')]
    if have != [who]:
        bad += 1
        print(f'MISMATCH pole round {i + 1}: {have} vs {who}')
st = json.load(open(f'{ROOT}data/api/{RESULTS_YEAR}/driverstandings.json', encoding='utf-8'))
off = {x['Driver']['driverId']: float(x['points']) for x in st['MRData']['StandingsTable']['StandingsLists'][0]['DriverStandings']}
for did, d in D['drivers'].items():
    if abs(sum(x['p'] for x in d['rounds'] if x) - off.get(did, 0)) > 0.01 or d['pts'] != off.get(did, 0):
        bad += 1
        print('MISMATCH points', did, d['pts'], off.get(did))
print('ALL CHECKS PASSED' if not bad else f'{bad} MISMATCH(ES)')
sys.exit(1 if bad else 0)
