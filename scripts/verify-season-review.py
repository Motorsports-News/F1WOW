"""Independent check of the season-review figures against sources the generator does NOT read:
  1) data/compare-2026.json (separately built per-driver per-round table: q, g, f, st, p, team). It covers 22 of the 25 drivers
     (no Ocon, Tsunoda, Hirakawa), so it is used for those 22; the other drivers are covered by OpenF1.
  2) OpenF1 (https://api.openf1.org/v1): race winners/podiums for all 23 races, final championship points for every driver and team,
     retirements (session_result dnf flag) and did-not-starts (dns flag).
Fails loudly on any mismatch.  Usage: python scripts/verify-season-review.py   (run gen-season-review-2026.py first)"""
import collections
import datetime
import json
import sys
import time
import urllib.error
import urllib.request

sys.stdout.reconfigure(encoding='utf-8')
F = json.load(open('E:/Insta/scripts/scratch-audit/season-review-facts.json', encoding='utf-8'))
C = json.load(open('E:/Insta/data/compare-2026.json', encoding='utf-8'))
bad = []
TEAM_FROM_OPENF1 = {'Red Bull Racing': 'Red Bull', 'Racing Bulls': 'RB F1 Team', 'Alpine': 'Alpine F1 Team', 'Cadillac': 'Cadillac F1 Team'}


def check(label, got, want):
    if got != want:
        bad.append(f'{label}: article={got!r} independent={want!r}')
    else:
        print('ok  ', label)


# ---- 1) compare-2026.json (22 drivers) ----------------------------------------------------------------
by = {d['code']: d for d in C['drivers'].values()}
cov = set(by)
sub = lambda d: {k: v for k, v in d.items() if k in cov}  # noqa: E731
pts, wins, poles, pod, ret = (collections.Counter() for _ in range(5))
for c, d in by.items():
    for r in d['rounds']:
        if not r:
            continue
        pts[c] += r['p'] or 0
        wins[c] += r['f'] == 1 and r['st'] != 'R'
        pod[c] += r['f'] in (1, 2, 3)
        poles[c] += bool(r['pole'])
        ret[c] += r['st'] == 'R'
check('compare: points (22 drivers)', {k: v for k, v in sub(F['points']).items()}, {k: float(v) for k, v in pts.items()})
check('compare: wins', {k: v for k, v in sub(F['wins']).items()}, {k: int(v) for k, v in wins.items() if v})
check('compare: poles', sub(F['poles']), {k: int(v) for k, v in poles.items() if v})
check('compare: podiums', sub(F['podiums']), {k: int(v) for k, v in pod.items() if v})

for du in F['duels']:  # re-derive with the site's own rule (js/compare.js): classified position, none -> 99, neither classified -> nobody scores
    a, b = by[du['a']], by[du['b']]
    qa = qb = ra = rb = 0
    for x, y in zip(a['rounds'], b['rounds']):
        if not x or not y or x['team'] != y['team']:
            continue
        if x['q'] and y['q']:
            qa += x['q'] < y['q']
            qb += y['q'] < x['q']
        if x['f'] or y['f']:
            ra += (x['f'] or 99) < (y['f'] or 99)
            rb += (y['f'] or 99) < (x['f'] or 99)
    check(f"compare: duel {du['a']}-{du['b']} quali", (du['qa'], du['qb']), (qa, qb))
    check(f"compare: duel {du['a']}-{du['b']} race", (du['ra'], du['rb']), (ra, rb))


# ---- 2) OpenF1 --------------------------------------------------------------------------------------
def api(path, tries=6):
    for k in range(tries):
        try:
            with urllib.request.urlopen('https://api.openf1.org/v1/' + path, timeout=40) as resp:
                return json.load(resp)
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return []
            time.sleep(2 + 3 * k)
        except Exception:
            time.sleep(2 + 3 * k)
    raise RuntimeError(path)


sessions = [s for s in api('sessions?year=2026&session_name=Race') if s['session_name'] == 'Race']
sessions.sort(key=lambda s: s['date_start'])
of_wins, of_pod, of_ret, of_ret_team, of_dns, of_dns_n = (collections.Counter() for _ in range(6))
num2code, results_by_round = {}, {}
of_pole, of_gap, of_gain = {}, {}, {}
n_with = 0
for s in sessions:
    time.sleep(0.4)
    res = api(f"session_result?session_key={s['session_key']}")
    if not res:  # the two cancelled Gulf races (April) have scheduled sessions but no results
        continue
    n_with += 1
    drv = {d['driver_number']: d for d in api(f"drivers?session_key={s['session_key']}")}
    for n, d in drv.items():
        num2code[n] = d['name_acronym']
    ranked = sorted((r for r in res if r.get('position') and not r.get('dns') and not r.get('dsq')), key=lambda r: r['position'])
    time.sleep(0.4)
    # OpenF1 has no starting_grid for 2026: use the first position record of each driver (the grid order before lights out)
    d0 = datetime.datetime.fromisoformat(s['date_start'])
    lim = (d0 + datetime.timedelta(minutes=4)).strftime('%Y-%m-%dT%H:%M:%S')
    first = {}
    for pr in api(f"position?session_key={s['session_key']}&date%3C{lim}"):
        first.setdefault(pr['driver_number'], pr['position'])
    grid = first
    p1 = [drv[n]['name_acronym'] for n, pos in grid.items() if pos == 1 and n in drv]
    of_pole[n_with] = p1[0] if p1 else None
    of_gap[n_with] = ranked[1].get('gap_to_leader')
    of_gain[n_with] = [(drv[r['driver_number']]['name_acronym'], grid.get(r['driver_number']), r['position'], r.get('gap_to_leader'), r.get('dnf'))
                       for r in ranked]
    of_wins[drv[ranked[0]['driver_number']]['name_acronym']] += 1
    for r in ranked[:3]:
        of_pod[drv[r['driver_number']]['name_acronym']] += 1
    for r in res:
        t = drv[r['driver_number']]['team_name']
        t = TEAM_FROM_OPENF1.get(t, t)
        # OpenF1 leaves dnf false for some unclassified drivers (position None, many laps down: Stroll R1 43/58 laps, Albon R7 55/66)
        if r.get('dnf') or (r.get('position') is None and not r.get('dns') and not r.get('dsq')):
            of_ret[t] += 1
        if r.get('dns'):
            of_dns_n[0] += 1
check('OpenF1: race sessions with results', n_with, 23)
# poles (official = driver who starts P1) - OpenF1 starting_grid
check('OpenF1: pole sitter of every round', {i + 1: c for i, c in enumerate(F['pole_of'])}, {i: c for i, c in of_pole.items()})
# winning margins (gap of P2 to winner)
mine = {rd: m for m, rd, _ in F['all_margins']}
theirs = {i: float(str(g).lstrip('+')) for i, g in of_gap.items()}
check('OpenF1: winning margin of every race (P2 gap)', {k: round(v, 3) for k, v in mine.items()}, {k: round(v, 3) for k, v in theirs.items()})
# biggest grid-to-flag gains (classified finishers, grid >= 1) - recompute from OpenF1 grid + results
gl = []
for rd, rows in of_gain.items():
    for code, gr, pos, gap, dnf in rows:
        if gr and gr >= 1 and not dnf:
            gl.append((gr - pos, rd, code))
gl.sort(key=lambda x: (-x[0], x[1]))
cut = F['top_gains'][-1][0]
check('OpenF1: top comebacks (gain, round, driver)', sorted((g, rd, c) for g, rd, c, _, _ in F['top_gains']), sorted(x for x in gl if x[0] >= cut))
check('OpenF1: wins', F['wins'], dict(of_wins))
check('OpenF1: podiums', F['podiums'], dict(of_pod))
check('OpenF1: did-not-starts', len(F['dns']), of_dns_n[0])
check('OpenF1: retirements total', F['retire_total'], sum(of_ret.values()))
check('OpenF1: retirements by team', F['retire_team'], dict(of_ret))
fin = sessions[[i for i, s in enumerate(sessions) if s['session_key']][0]:]
last = [s for s in sessions if api(f"session_result?session_key={s['session_key']}")][-1]['session_key']
cd = api(f'championship_drivers?session_key={last}')
of_pts = {num2code[r['driver_number']]: r['points_current'] for r in cd if r['driver_number'] in num2code}
check('OpenF1: points, every driver', {k: v for k, v in F['points'].items() if v}, {k: float(v) for k, v in of_pts.items() if v})
ct = {}
for r in api(f'championship_teams?session_key={last}'):
    t = TEAM_FROM_OPENF1.get(r['team_name'], r['team_name'])
    ct[t] = r['points_current']
ours = {('Haas F1 Team' if k == 'Haas F1 Team' else k): v for k, v in F['team_points'].items()}
check('OpenF1: team points, every team', ours, {k: float(v) for k, v in ct.items()})
check('OpenF1: standings order matches (top 6)', F['order_d'][:6], [c for c, _ in sorted(of_pts.items(), key=lambda x: -x[1])][:6])

# sprint winners (OpenF1 Sprint sessions) and fastest laps (quickest recorded lap per race)
sp = sorted((x for x in api('sessions?year=2026&session_name=Sprint') if x['session_name'] == 'Sprint'), key=lambda x: x['date_start'])
sp_win = []
for x in sp:
    time.sleep(0.4)
    res = api(f"session_result?session_key={x['session_key']}")
    if not res:
        continue
    drv = {d['driver_number']: d['name_acronym'] for d in api(f"drivers?session_key={x['session_key']}")}
    top = min((r for r in res if r.get('position')), key=lambda r: r['position'])
    sp_win.append(drv[top['driver_number']])
check('OpenF1: sprint winners in order', [w for _, _, w, _ in F['sprint_rows']], sp_win)
fl = collections.Counter()
for s_ in [x for x in sessions if api(f"session_result?session_key={x['session_key']}&position=1")]:
    time.sleep(0.4)
    drv = {d['driver_number']: d['name_acronym'] for d in api(f"drivers?session_key={s_['session_key']}")}
    best = None
    for lp in api(f"laps?session_key={s_['session_key']}"):
        if lp.get('lap_duration') and (best is None or lp['lap_duration'] < best[0]):
            best = (lp['lap_duration'], lp['driver_number'])
    fl[drv[best[1]]] += 1
check('OpenF1: fastest laps per driver (quickest recorded lap)', F['fastest'], dict(fl))

print('\nMISMATCHES:' if bad else '\nALL CHECKS PASSED (compare-2026.json + OpenF1)')
for b in bad:
    print(' -', b)
sys.exit(1 if bad else 0)
