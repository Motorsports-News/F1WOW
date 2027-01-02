"""build-sakhir-data.py - data/circuits/sakhir.json for the homepage circuit band.

Replay data = Oscar Piastri's 2025 Bahrain GP pole lap (Q3, 1:29.841): real GPS samples (OpenF1, session 10010,
lap 14) mapped onto the circuit centre line, plus the lap's real sector times. Track outline + 15 corner positions come from
data/circuits/sakhir-raw.json (MultiViewer circuit map, cross-checked against the race-car GPS: identical bounding box).
Output: sample list [[seconds, fraction-of-lap], ...], sector boundaries as track fractions, corner positions as fractions.
Inputs are saved in data/circuits/source/ (OpenF1 session 10010, driver 81, lap 14: GPS from /location, telemetry from /car_data,
lap + sector times from /laps) so the build is reproducible offline.
Run: python scripts/build-sakhir-data.py"""
import bisect
import json
import math
import os
import sys
from datetime import datetime

sys.stdout.reconfigure(encoding='utf-8')
ROOT = 'E:/Insta/'
sys.path.insert(0, ROOT + 'scripts/hero')
from bahrain_track import load  # noqa: E402

raw = json.load(open(ROOT + 'data/circuits/sakhir-raw.json', encoding='utf-8'))
pole = json.load(open(ROOT + 'data/circuits/source/sakhir-2025-pole-gps.json', encoding='utf-8'))
lap, loc = pole['lap'], pole['loc']
geo = load(height=300, pad=0)
P, k = geo['raw_points'], geo['scale']

th = math.radians(raw['rotation'])
cs, sn = math.cos(th), math.sin(th)
rx = [x * cs - y * sn for x, y in zip(raw['x'], raw['y'])]
ry = [-(x * sn + y * cs) for x, y in zip(raw['x'], raw['y'])]
x0, y0 = min(rx), min(ry)
to_map = lambda x, y: ((x * cs - y * sn - x0) * k, (-(x * sn + y * cs) - y0) * k)

n = len(P)
cum = [0.0]
for i in range(1, n):
    cum.append(cum[-1] + math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1]))
total = cum[-1] + math.hypot(P[0][0] - P[-1][0], P[0][1] - P[-1][1])

# map every GPS sample onto the centre line (projected onto the nearest segment, so positions are exact between
# vertices), searching only forward from the previous match so the two close-together straights are never confused
t0 = datetime.fromisoformat(lap['date_start'])


def project(j, px, py):
    """Distance from (px, py) to segment j -> j+1 and the position along it as a cumulative length."""
    ax, ay = P[j]
    bx, by = P[(j + 1) % n]
    dx, dy = bx - ax, by - ay
    seg2 = dx * dx + dy * dy or 1e-9
    u = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / seg2))
    return math.hypot(ax + u * dx - px, ay + u * dy - py), cum[j] + u * math.sqrt(seg2), u


samples, prev = [], None
for s in loc:
    px, py = to_map(s['x'], s['y'])
    cand = range(n) if prev is None else [(prev + d) % n for d in range(-2, 60)]
    best = min(((*project(j, px, py), j) for j in cand), key=lambda r: r[0])
    err, dist, u, j = best
    prev = j
    samples.append(((datetime.fromisoformat(s['date']) - t0).total_seconds(), dist, err, j))
# Progress = distance the car actually travelled along its own GPS trace, as a fraction of the lap. This avoids the noise of
# snapping each sample to a different (simplified) centre line; the start offset is the projected position of the first sample.
gps = [to_map(s['x'], s['y']) for s in loc]
run = [0.0]
for q in range(1, len(gps)):
    run.append(run[-1] + math.hypot(gps[q][0] - gps[q - 1][0], gps[q][1] - gps[q - 1][1]))
lap_len = run[-1] + math.hypot(gps[0][0] - gps[-1][0], gps[0][1] - gps[-1][1])
start_frac = samples[0][1] / total
frac = [start_frac + r / lap_len for r in run]
sm = frac[:]
for q in range(1, len(frac) - 1):          # 3-point smoothing of GPS jitter, kept non-decreasing
    sm[q] = max(sm[q - 1], (frac[q - 1] + frac[q] + frac[q + 1]) / 3)
frac = sm
import bisect
raw_t = [t for t, _, _, _ in samples]


def interp(t):
    i = min(max(bisect.bisect_left(raw_t, t), 1), len(raw_t) - 1)
    a_, b_ = i - 1, i
    return frac[a_] + (frac[b_] - frac[a_]) * ((t - raw_t[a_]) / max(raw_t[b_] - raw_t[a_], 1e-9))


T = lap['lap_duration']
secs = [lap['duration_sector_1'], lap['duration_sector_2'], lap['duration_sector_3']]
assert abs(sum(secs) - T) < 0.002
f0 = start_frac
base, top = interp(0.0), interp(T)
assert 0.97 < (top - base) < 1.03, 'GPS lap does not cover one lap'
print(f'samples {len(samples)}; start fraction {f0:.4f}; covered {top - base:.3f} of a lap in {T}s')
# even half-second grid, exactly one lap long: 0 -> f0, T -> f0 + 1
grid = [round(x * 0.5, 2) for x in range(int(T / 0.5) + 1)] + [T]
rows = [(t, f0 + (interp(t) - base) / (top - base)) for t in grid]
for q in range(1, len(rows)):
    rows[q] = (rows[q][0], max(rows[q][1], rows[q - 1][1]))
rows[-1] = (T, f0 + 1)


def at(sec):
    for a_, b_ in zip(rows, rows[1:]):
        if a_[0] <= sec <= b_[0]:
            return a_[1] + (b_[1] - a_[1]) * ((sec - a_[0]) / max(b_[0] - a_[0], 1e-9))
    return rows[-1][1]


b1, b2 = at(secs[0]), at(secs[0] + secs[1])
corner_frac = {}
for num, cx, cy in geo['corners']:
    j = min(range(n), key=lambda q: math.hypot(P[q][0] - cx, P[q][1] - cy))
    corner_frac[num] = round(cum[j] / total, 4)

# speed profile sanity: dips at the slow corners, peaks on the straights (official lap length 5412 m)
sp = [(rows[i + 2][1] - rows[i][1]) * 5412 / max(rows[i + 2][0] - rows[i][0], 1e-6) * 3.6 for i in range(len(rows) - 2)]
print('implied speed km/h: min %.0f, median %.0f, max %.0f' % (min(sp), sorted(sp)[len(sp) // 2], max(sp)))

# ---- telemetry (OpenF1 car_data, same lap): speed, throttle, brake, gear, DRS, rpm on the same 0.5 s grid
tel_path = ROOT + 'data/circuits/source/sakhir-2025-pole-telemetry.json'
tel = []
if os.path.exists(tel_path):
    traw = json.load(open(tel_path, encoding='utf-8'))
    tt = [(datetime.fromisoformat(x['date']) - t0).total_seconds() for x in traw]

    def tl(sec, key):
        i = min(max(bisect.bisect_left(tt, sec), 1), len(tt) - 1)
        a_, b_ = traw[i - 1][key], traw[i][key]
        return a_ + (b_ - a_) * ((sec - tt[i - 1]) / max(tt[i] - tt[i - 1], 1e-9))

    def near(sec):
        return traw[min(range(len(tt)), key=lambda q: abs(tt[q] - sec))]
    # progress from integrating speed (smooth, consistent with the speed shown); compare with the GPS-based progress
    dist, cumd = 0.0, [0.0]
    for q in range(1, len(rows)):
        dt_ = rows[q][0] - rows[q - 1][0]
        dist += (tl(rows[q][0], 'speed') + tl(rows[q - 1][0], 'speed')) / 2 / 3.6 * dt_
        cumd.append(dist)
    prog = [c / dist for c in cumd]
    gps_prog = [r[1] - f0 for r in rows]
    worst = max(abs(a_ - b_) for a_, b_ in zip(prog, gps_prog))
    print(f'telemetry: {len(traw)} samples, integrated lap {dist:.0f} m; progress from speed vs from GPS differs by at most {worst * 5412:.0f} m')
    assert worst < 0.02, 'speed-based and GPS-based progress disagree'
    for (t_, _), pr in zip(rows, prog):
        n_ = near(t_)
        win = [x for x, tx in zip(traw, tt) if abs(tx - t_) <= 0.25]
        tel.append([round(tl(t_, 'speed')), round(tl(t_, 'throttle')), 1 if any(x['brake'] > 0 for x in win) else 0, n_['n_gear'], 1 if n_['drs'] in (10, 12, 14) else 0, round(tl(t_, 'rpm'))])
    rows = [(t_, round(f0 + pr, 5)) for (t_, _), pr in zip(rows, prog)]      # smoother, speed-consistent progress
    rows[-1] = (T, f0 + 1)
    b1, b2 = at(secs[0]), at(secs[0] + secs[1])    # boundaries re-read on the final progress curve

out = {
    'name': 'Bahrain International Circuit', 'location': 'Sakhir', 'lengthKm': 5.412, 'turns': 15, 'raceLaps': 57,
    'pole': {'driver': 'Oscar Piastri', 'team': 'McLaren', 'year': 2025, 'session': 'Qualifying', 'time': T, 'sectors': secs},
    'startFraction': round(f0, 4), 'sectorBoundaries': [round(b1 - f0, 4), round(b2 - f0, 4), 1.0],
    'cornerFractions': corner_frac, 'tel': tel, 'lap': [[t, round(f - f0, 4)] for t, f in rows],
    'sources': ['OpenF1 session 10010 lap 14 (GPS + sector times)', 'MultiViewer circuit map 63/2025 (outline, corners)',
                'length/turns/laps: Wikipedia, Bahrain International Circuit'],
}
os.makedirs(ROOT + 'data/circuits', exist_ok=True)
json.dump(out, open(ROOT + 'data/circuits/sakhir.json', 'w', encoding='utf-8'), separators=(',', ':'))
print('boundaries (fraction of lap):', out['sectorBoundaries'], ' file bytes:', os.path.getsize(ROOT + 'data/circuits/sakhir.json'))
