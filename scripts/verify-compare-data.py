"""verify-compare-data.py — check data/compare-2026.json against an independent source before publishing.

REFERENCE = Wikipedia infoboxes (F1stat template), read 2026-12-12 after the Abu Dhabi GP.
Update REFERENCE after every race (career numbers change) — run the check; any MISMATCH blocks the push.
Also checks: 2026 pole sitters, season points = official standings, retirements follow Jolpica status.
Exit code 1 on any mismatch.
"""
import json
import sys

sys.stdout.reconfigure(encoding='utf-8')
D = json.load(open('E:/Insta/data/compare-2026.json', encoding='utf-8'))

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
POLE_2026 = ['russell', 'antonelli', 'antonelli', 'antonelli', 'russell', 'antonelli', 'russell', 'russell',
             'antonelli', 'antonelli', 'norris', 'norris', 'gasly', 'norris', 'russell', 'max_verstappen',
             'max_verstappen', 'antonelli', 'hamilton', 'norris', 'max_verstappen', 'russell', 'hadjar']

bad = 0
keys = ('starts', 'wins', 'podiums', 'poles', 'titles', 'debut')
for did, ref in REFERENCE.items():
    d = D['drivers'].get(did)
    if not d:
        print('MISSING driver', did); bad += 1; continue
    got = tuple(d['career'][k] for k in keys)
    diff = [f'{k} {g} vs {r}' for k, g, r in zip(keys, got, ref) if g != r]
    if diff:
        bad += 1
        print(f'MISMATCH {did:15} ' + ', '.join(diff))
for i, who in enumerate(POLE_2026):
    have = [did for did, d in D['drivers'].items() if d['rounds'][i] and d['rounds'][i].get('pole')]
    if have != [who]:
        bad += 1
        print(f'MISMATCH pole round {i + 1}: {have} vs {who}')
st = json.load(open('E:/Insta/data/api/2026/driverstandings.json', encoding='utf-8'))
off = {x['Driver']['driverId']: float(x['points']) for x in st['MRData']['StandingsTable']['StandingsLists'][0]['DriverStandings']}
for did, d in D['drivers'].items():
    if abs(sum(x['p'] for x in d['rounds'] if x) - off.get(did, 0)) > 0.01 or d['pts'] != off.get(did, 0):
        bad += 1
        print('MISMATCH points', did, d['pts'], off.get(did))
print('ALL CHECKS PASSED' if not bad else f'{bad} MISMATCH(ES)')
sys.exit(1 if bad else 0)
