"""quiz_facts.py - every Grand Prix winner since 1950 and every season table since 1950, for building and checking quiz questions.

Source: Jolpica (official results), cached in scripts/scratch-daily/db and scripts/scratch-daily/<year>.json."""
import collections
import glob
import json
import os

from season import ROOT

D = ROOT + 'scripts/scratch-daily/'
_j = lambda p: json.load(open(p, encoding='utf-8'))


def _rows(prefix):
    files = sorted(glob.glob(f'{D}db/{prefix}[0-9]*.json'), key=lambda p: int(os.path.basename(p)[len(prefix):-5]))
    out = []
    for f in files:
        for r in _j(f)['RaceTable']['Races']:
            for x in r['Results']:
                out.append({'y': int(r['season']), 'rd': int(r['round']), 'gp': r['raceName'], 'cid': r['Circuit']['circuitId'], 'c': r['Circuit']['circuitName'],
                            'd': x['Driver']['driverId'], 'n': f"{x['Driver']['givenName']} {x['Driver']['familyName']}", 'nat': x['Driver'].get('nationality'),
                            't': x['Constructor']['constructorId'], 'tn': x['Constructor']['name'], 'grid': int(x['grid'])})
    return sorted(out, key=lambda r: (r['y'], r['rd']))


WINS = _rows('w')
POLEGRID = _rows('pole')
TABLE = {}
for y in range(1950, 2027):
    if y == 2026:
        TABLE[y] = _j(f'{ROOT}data/api/2026/driverstandings.json')['MRData']['StandingsTable']['StandingsLists'][0]['DriverStandings']
    elif y >= 1978:
        TABLE[y] = _j(f'{D}{y}.json')['DriverStandings']
    else:
        TABLE[y] = _j(f'{D}db/s{y}.json')['StandingsTable']['StandingsLists'][0]['DriverStandings']
NAME, DEBUT, LAST, TEAMS, TITLES, NAT = {}, {}, {}, collections.defaultdict(list), collections.defaultdict(list), {}
for y, rows in TABLE.items():
    for x in rows:
        i = x['Driver']['driverId']
        NAME[i], NAT[i] = f"{x['Driver']['givenName']} {x['Driver']['familyName']}", x['Driver'].get('nationality')
        DEBUT.setdefault(i, y)
        LAST[i] = y
        TEAMS[i] += [(y, c['constructorId'], c['name']) for c in x['Constructors']]
        if x.get('positionText') == '1':
            TITLES[i].append((y, x['Constructors'][-1]['constructorId'], x['Constructors'][-1]['name'], int(x['wins'])))
BY = collections.defaultdict(list)
for w in WINS:
    BY[w['d']].append(w)
count = lambda d: len(BY[d])
ID = {v: k for k, v in NAME.items()}
