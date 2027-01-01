"""Dress rehearsal of the next season on a throwaway copy of the site: node and the network are never used, this checkout is never changed.
Copies the tracked files, sets CURRENT_YEAR to next year, writes a simulated schedule and results (2026 rounds 1..N re-dated, one driver
moved to another team, one rookie), runs every builder that `npm run compare-data` and `npm run publish` run, and checks the pages.
Usage: python scripts/rehearse-season.py [rounds, default 1] [output folder]"""
import collections
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

from season import ROOT

sys.stdout.reconfigure(encoding='utf-8')
N = int(sys.argv[1]) if len(sys.argv) > 1 else 1
OUT = (sys.argv[2] if len(sys.argv) > 2 else tempfile.mkdtemp()).replace('\\', '/').rstrip('/') + '/'
Y = 2027
assert not os.path.exists(OUT + 'index.html'), 'output folder is in use'
for f in subprocess.check_output(['git', 'ls-files', '-z'], cwd=ROOT).decode().split('\0'):
    if f and not f.startswith(('images/', 'assets/')) and os.path.isfile(ROOT + f):
        os.makedirs(os.path.dirname(OUT + f), exist_ok=True)
        shutil.copy(ROOT + f, OUT + f)
cache = 'scripts/scratch-compare-cache'
if os.path.isdir(ROOT + cache):
    shutil.copytree(ROOT + cache, OUT + cache)
rd = lambda p: open(OUT + p, encoding='utf-8').read()  # noqa: E731


def wr(p, t):
    os.makedirs(os.path.dirname(OUT + p), exist_ok=True)
    open(OUT + p, 'w', encoding='utf-8', newline='').write(t)


wr('script.js', re.sub(r'^const CURRENT_YEAR = \d{4};', f'const CURRENT_YEAR = {Y};', rd('script.js'), flags=re.M))
api = lambda n: json.loads(rd(f'data/api/2026/{n}.json'))['MRData']['RaceTable']['Races']  # noqa: E731
cal = json.loads(rd('data/calendar-2027.json'))['races']
sched = [{'season': str(Y), 'round': str(r['round']), 'raceName': r['name'] + ' Grand Prix', 'date': r['raceDate'], 'time': '15:00:00Z',
          'Circuit': {'circuitId': r['city'].lower(), 'circuitName': r['circuit'], 'Location': {'locality': r['city'], 'country': r['name']}},
          **({'Sprint': {'date': r['raceDate'], 'time': '11:00:00Z'}} if r['sprint'] else {})} for r in cal]
ALPINE = next(e['Constructor'] for e in api('results')[0]['Results'] if e['Constructor']['constructorId'] == 'alpine')
ROOKIE = {'driverId': 'test_rookie', 'permanentNumber': '99', 'code': 'TST', 'givenName': 'Test', 'familyName': 'Rookie', 'dateOfBirth': '2007-01-01', 'nationality': 'British'}


def recast(races, key):
    out = []
    for i, r in enumerate(races[:N]):
        rows = []
        for e in r[key]:
            d = e['Driver']['driverId']
            e = {**e, 'Constructor': ALPINE} if d == 'albon' else {**e, 'Driver': ROOKIE, 'number': '99'} if d == 'stroll' else e
            rows.append(e)
        out.append({**sched[i], key: rows})
    return out


table = lambda races, path, n: json.dumps({'MRData': {'limit': '100', 'offset': '0', 'total': str(n), 'RaceTable': {'season': str(Y), 'Races': races}}})  # noqa: E731
res, qual = recast(api('results'), 'Results'), recast(api('qualifying'), 'QualifyingResults')
spr = [{**sched[int(s['round']) - 1], 'SprintResults': s['SprintResults']} for s in api('sprint') if int(s['round']) <= N]
for s in spr:
    s['SprintResults'] = [{**e, 'Constructor': ALPINE} if e['Driver']['driverId'] == 'albon' else {**e, 'Driver': ROOKIE} if e['Driver']['driverId'] == 'stroll' else e for e in s['SprintResults']]
pts, wins, con, cw, who = collections.Counter(), collections.Counter(), collections.Counter(), collections.Counter(), {}
for key, races in (('Results', res), ('SprintResults', spr)):
    for r in races:
        for e in r[key]:
            d, c = e['Driver']['driverId'], e['Constructor']['constructorId']
            pts[d] += float(e['points']); con[c] += float(e['points']); who[d], who[c] = (e['Driver'], e['Constructor']), e['Constructor']
            if key == 'Results' and e['position'] == '1':
                wins[d] += 1; cw[c] += 1
drv = sorted((d for d in who if isinstance(who[d], tuple)), key=lambda d: -pts[d])
cons = sorted((c for c in who if not isinstance(who[c], tuple)), key=lambda c: -con[c])
std = lambda k, rows: json.dumps({'MRData': {'total': str(len(rows)), 'StandingsTable': {'StandingsLists': [{'season': str(Y), 'round': str(N), k: rows}]}}})  # noqa: E731
b = f'data/api/{Y}'
wr(f'{b}.json', table(sched, '', len(sched)))
for name, races, key in (('results', res, 'Results'), ('qualifying', qual, 'QualifyingResults'), ('sprint', spr, 'SprintResults')):
    n = sum(len(r[key]) for r in races)
    wr(f'{b}/{name}.json', table(races, name, n))
    flat = [(r, e) for r in races for e in r[key]]
    for off in range(0, max(n, 1), 100):
        page = collections.OrderedDict()
        for r, e in flat[off:off + 100]:
            page.setdefault(r['round'], {**r, key: []})[key].append(e)
        wr(f'{b}/{name}.o{off}.json', table(list(page.values()), name, n))
wr(f'{b}/results/1.json', table([{**r, 'Results': r['Results'][:1]} for r in res], 'results/1', N))
for r in res:
    wr(f"{b}/{r['round']}/results.json", table([r], '', len(r['Results'])))
wr(f'{b}/driverstandings.json', std('DriverStandings', [{'position': str(i + 1), 'points': f'{pts[d]:g}', 'wins': str(wins[d]), 'Driver': who[d][0], 'Constructors': [who[d][1]]} for i, d in enumerate(drv)]))
wr(f'{b}/constructorstandings.json', std('ConstructorStandings', [{'position': str(i + 1), 'points': f'{con[c]:g}', 'wins': str(cw[c]), 'Constructor': who[c]} for i, c in enumerate(cons)]))
wr('data/api/meta.json', json.dumps({'updated': '2027-03-15T00:00:00Z', 'year': Y, 'lastRound': N, 'complete': False, 'source': 'rehearsal'}))
# what the editor types by hand: pole sitters, and reference totals for drivers without them (zeros here: only the counting is tested)
v = rd('scripts/verify-compare-data.py')
poles = [next(e['Driver']['driverId'] for e in r['Results'] if e['grid'] == '1') for r in res]
v = v.replace('2027: []', f'2027: {poles!r}').replace("REFERENCE = {\n", "REFERENCE = {\n    'test_rookie': (0, 0, 0, 0, 0, None), 'ocon': (0, 0, 0, 0, 0, 2016),\n", 1)
wr('scripts/verify-compare-data.py', v)
ref = json.loads(rd('data/career-reference.json')); ref['drivers'].update(test_rookie=[0, 0, 0, 0, 0, 0, None], ocon=[0, 0, 0, 0, 0, 0, 2016]); wr('data/career-reference.json', json.dumps(ref))
bad = 0


def ok(what, cond):
    global bad
    bad += not cond
    print('ok  ' if cond else 'FAIL', what)


env = {**os.environ, 'F1WOW_OFFLINE': '1', 'PYTHONIOENCODING': 'utf-8'}
for s in ('build-compare-data', 'verify-compare-data', 'build-profile-stats', 'build-season-logs', 'build-rosters', 'fix-profile-descriptions', 'build-season-labels', 'gen-calendar-page', 'gen-home-season'):
    p = subprocess.run([sys.executable, f'{OUT}scripts/{s}.py'], env=env, capture_output=True, text=True, encoding='utf-8')
    ok(f'{s} runs', p.returncode == 0)
    if p.returncode:
        print((p.stdout + p.stderr)[-900:])
    for line in p.stdout.splitlines():
        if 'TODO' in line or 'removed' in line:
            print('     ', line.strip())
lead = drv[0]
h = rd(f'driver-{lead}.html')
ok('leader page: 2027 log heading, table and title', 'data-log-season>2027' in h and '2027 season results"' in h and re.search('<title>[^<]*2027', h) is not None)
ok('leader page: career table has 2027 and 2026 rows', 'class="g">2027<' in h and 'class="g">2026<' in h)
a = rd('driver-albon.html')
ok('moved driver: new team in header, description and card', 'team-alpine.html">' in re.search('profile-kicker.*', a).group(0) and 'races for Alpine' in a and re.search(r'driver-albon\.html" class="roster-card".*?roster-team">Alpine', rd('drivers.html'), re.S) is not None)
ok('absent driver: last log kept under its own year', 'data-log-season>2026' in rd('driver-stroll.html') and 'driver-stroll.html" class="roster-card"' not in rd('drivers.html'))
ok('drivers, teams, compare, calculator, standings titles say 2027', all(re.search('<title>[^<]*2027', rd(p)) for p in ('drivers.html', 'teams.html', 'compare.html', 'championship-calculator.html', 'championship.html')))
c = rd('calendar.html')
ok(f'calendar: {N} winners on the 2027 tab, 23 on the 2026 tab', c[c.index('id="panel27"'):c.index('id="panel26"')].count('cal-winner') == N and c[c.index('id="panel26"'):].count('cal-podium"') == 23)
i = rd('index.html'); i = i[i.index('BUILD:SEASONBOTTOM:START'):i.index('BUILD:SEASONBOTTOM:END')]
ok('homepage block: 2027 standings', "2027 drivers' standings" in i and f'driver-{lead}.html' in i and ('<svg' in i) == (N > 1))
ok('compare data: season 2027, break at round 14', (lambda d: d['season'] == Y and d['breakRound'] == 14 and len(d['rounds']) == N)(json.loads(rd(f'data/compare-{Y}.json'))))
heads = {p: re.findall(r'<title>[^<]*|content="[^"]*', rd(p)) for p in os.listdir(OUT) if re.fullmatch(r'(driver|team)-\w+\.html|drivers\.html|teams\.html|compare\.html|championship\.html', p)}
ok('nobody is called 2027 world champion', not any(re.search(r'2027( Formula 1)?( season)? (world )?champion\b', t, re.I) for v in heads.values() for t in v))
ok('no stale 2026 in titles and descriptions of racing drivers and hubs', not [p for p, v in heads.items() if p != 'driver-stroll.html' and any('2026' in t and 'article' not in t for t in v)])
ok('2026 archive untouched', all(rd(f) == open(ROOT + f, encoding='utf-8').read() for f in ('data/compare-2026.json', 'data/api/2026/results.json')))
print('ALL PASSED' if not bad else f'{bad} FAILED', OUT)
sys.exit(bool(bad))
