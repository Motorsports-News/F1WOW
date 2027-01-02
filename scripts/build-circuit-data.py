"""build-circuit-data.py - data/circuits/<track>.json for a circuit guide page: one real pole lap on a 0.5 s grid.
Inputs, saved so this runs offline: data/circuits/<track>-raw.json (MultiViewer outline + corners) and
data/circuits/source/pole-<track>-<year>.json (OpenF1: lap with sector times, GPS, car telemetry). Sakhir has its own builder.
Progress around the lap comes from the car's speed and is checked against its GPS. Run: python scripts/build-circuit-data.py"""
import bisect
import json
import math
import sys
from datetime import datetime

sys.stdout.reconfigure(encoding='utf-8')
ROOT = 'E:/Insta/'
sys.path.insert(0, ROOT + 'scripts/hero')
from bahrain_track import load  # noqa: E402

LAPS = {'jeddah': (2025, 'Max Verstappen', 'Red Bull', 6.174), 'melbourne': (2026, 'George Russell', 'Mercedes', 5.278)}

for track, (year, driver, team, km) in LAPS.items():
    raw = json.load(open(f'{ROOT}data/circuits/{track}-raw.json', encoding='utf-8'))
    S = json.load(open(f'{ROOT}data/circuits/source/pole-{track}-{year}.json', encoding='utf-8'))
    lap, T = S['lap'], S['lap']['lap_duration']
    sectors = [lap[f'duration_sector_{i}'] for i in (1, 2, 3)]
    assert abs(sum(sectors) - T) < .002
    geo = load(height=1000, src=f'{ROOT}data/circuits/{track}-raw.json')
    P, k, n = geo['raw_points'], geo['scale'], len(geo['raw_points'])
    cum = [0.0]
    for i in range(n):
        cum.append(cum[-1] + math.dist(P[i], P[(i + 1) % n]))
    corner = {c: round(cum[min(range(n), key=lambda q: math.dist(P[q], (x, y)))] / cum[-1], 4) for c, x, y in geo['corners']}
    assert list(corner.values()) == sorted(corner.values()), corner

    t0 = datetime.fromisoformat(lap['date_start'])
    sec = lambda x: (datetime.fromisoformat(x['date']) - t0).total_seconds()  # noqa: E731
    car = sorted(S['car'], key=sec)
    tt = [sec(x) for x in car]

    def val(t, key):
        i = min(max(bisect.bisect_left(tt, t), 1), len(tt) - 1)
        u = max(0, min(1, (t - tt[i - 1]) / (tt[i] - tt[i - 1])))
        return car[i - 1][key] + (car[i][key] - car[i - 1][key]) * u

    fine = [T * i / 4000 for i in range(4001)]
    d = [0.0]
    for a, b in zip(fine, fine[1:]):
        d.append(d[-1] + (val(a, 'speed') + val(b, 'speed')) / 2 / 3.6 * (b - a))
    prog = lambda t: d[min(4000, round(t / T * 4000))] / d[-1]  # noqa: E731

    # check against GPS: where the car really was, as a share of the outline
    th = math.radians(raw['rotation'])
    cs, sn = math.cos(th), math.sin(th)
    rx, ry = [x * cs - y * sn for x, y in zip(raw['x'], raw['y'])], [-(x * sn + y * cs) for x, y in zip(raw['x'], raw['y'])]
    worst = off = 0
    for g in S['loc']:
        t = sec(g)
        if 1 < t < T - 1:
            x, y = ((g['x'] * cs - g['y'] * sn) - min(rx)) * k, (-(g['x'] * sn + g['y'] * cs) - min(ry)) * k
            near = [q for q in range(n) if abs(cum[q] / cum[-1] - prog(t)) < .05]
            q = min(near, key=lambda q: math.dist(P[q], (x, y)))
            worst, off = max(worst, abs(cum[q] / cum[-1] - prog(t))), max(off, math.dist(P[q], (x, y)) / k / 10)
    rows, tel = [], []
    for t in [i * .5 for i in range(int(T / .5) + 1)] + [T]:
        c = min(car, key=lambda x: abs(sec(x) - t))
        rows.append([t, round(prog(t), 5)])
        tel.append([round(val(t, 'speed')), min(100, round(val(t, 'throttle'))), int(any(x['brake'] > 0 and abs(sec(x) - t) <= .25 for x in car)), c['n_gear']])
    # the brake reading can drop out (Jeddah 2025, Turn 1): off the throttle and losing 30 km/h or more in half a second is braking
    lost = [i for i in range(len(tel) - 1) if not tel[i][2] and tel[i][1] < 5 and tel[i][0] - tel[i + 1][0] >= 30]
    tel = [[v, th, 1 if i in lost else b, g] for i, (v, th, b, g) in enumerate(tel)]
    print(f'{track}: brake reading missing at {[rows[i][0] for i in lost]} s, filled from the speed')
    print(f'{track}: {len(car)} telemetry + {len(S["loc"])} GPS samples; integrated lap {d[-1]:.0f} m of {km * 1000:.0f}; progress vs GPS differs by at most {worst * km * 1000:.0f} m; car off the outline by at most {off:.0f} m')
    assert abs(d[-1] / km / 1000 - 1) < .03 and worst < .02
    json.dump({'lengthKm': km, 'pole': {'driver': driver, 'team': team, 'year': year, 'time': T, 'sectors': sectors}, 'cornerFractions': corner, 'lap': rows, 'tel': tel,
               'sources': [f'OpenF1 session {lap["session_key"]} driver {lap["driver_number"]} lap {lap["lap_number"]}', 'MultiViewer circuit map']},
              open(f'{ROOT}data/circuits/{track}.json', 'w', encoding='utf-8', newline='\n'), separators=(',', ':'))
