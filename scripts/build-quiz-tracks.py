"""build-quiz-tracks.py - data/quiz-tracks.json: circuit outlines for f1-quiz.html, drawn from car positions.

Source: OpenF1 (fastest 2025 qualifying lap of each circuit; Baku 2025 has no lap data there). Raw answers are cached in scripts/scratch-daily/trk/."""
import json
import math
import os
import sys
import time
import urllib.parse
import urllib.request
from datetime import datetime, timedelta

from season import ROOT
CACHE = ROOT + 'scripts/scratch-daily/trk/'
SESSIONS = {9689: 'Melbourne', 9994: 'Shanghai', 10002: 'Suzuka', 10010: 'Sakhir', 10018: 'Jeddah', 10029: 'Miami', 9983: 'Imola', 9975: 'Monaco',
            9967: 'Barcelona', 9959: 'Montreal', 9951: 'Spielberg', 9943: 'Silverstone', 9935: 'Spa', 9924: 'Budapest', 9916: 'Zandvoort', 9908: 'Monza',
            9892: 'Singapore', 9884: 'Austin', 9873: 'Mexico City', 9865: 'Interlagos', 9854: 'Las Vegas', 9846: 'Lusail', 9835: 'Yas Marina'}
START, BUDGET = time.time(), 95


def get(name, url):
    p = CACHE + name
    if not os.path.exists(p):
        if time.time() - START > BUDGET:
            sys.exit('time budget used, run again to continue')
        for k in range(4):
            try:
                body = urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'site-builder/1.0'}), timeout=30).read()
                break
            except OSError as e:
                if k == 3:
                    raise
                print(name, e)
                time.sleep(4 * (k + 1))
        open(p, 'wb').write(body)
        time.sleep(1.2)
    return json.load(open(p, encoding='utf-8'))


def simplify(pts, tol):
    """Douglas-Peucker"""
    if len(pts) < 3:
        return pts
    (x1, y1), (x2, y2) = pts[0], pts[-1]
    n = math.hypot(x2 - x1, y2 - y1)
    far, at = max((abs((x2 - x1) * (y1 - y) - (x1 - x) * (y2 - y1)) / n if n else math.hypot(x - x1, y - y1), i) for i, (x, y) in enumerate(pts))
    return simplify(pts[:at + 1], tol)[:-1] + simplify(pts[at:], tol) if far > tol else [pts[0], pts[-1]]


out = {}
for key, name in SESSIONS.items():
    laps = [x for x in get(f'{key}-laps.json', f'https://api.openf1.org/v1/laps?session_key={key}') if x.get('lap_duration') and x.get('date_start')]
    best = min(laps, key=lambda x: x['lap_duration'])
    t0 = datetime.fromisoformat(best['date_start'])
    t1 = t0 + timedelta(seconds=best['lap_duration'] + 0.4)
    f = lambda t: urllib.parse.quote(t.replace(tzinfo=None).isoformat(timespec='milliseconds'))
    loc = get(f'{key}-loc.json', f"https://api.openf1.org/v1/location?session_key={key}&driver_number={best['driver_number']}&date%3E={f(t0)}&date%3C={f(t1)}")
    pts = [(p['x'], -p['y']) for p in sorted(loc, key=lambda p: p['date']) if p['x'] or p['y']]
    w, h = (max(c) - min(c) for c in zip(*pts))
    s, x0, y0 = 1000 / max(w, h), min(p[0] for p in pts), min(p[1] for p in pts)
    scaled = [((x - x0) * s, (y - y0) * s) for x, y in pts]
    gap = math.dist(scaled[0], scaled[-1])
    line = simplify(scaled, 1.5)
    out[name] = {'w': round(w * s), 'h': round(h * s), 'p': [[round(x), round(y)] for x, y in line]}
    print(f"{name:12} {best['lap_duration']:.3f}s {len(pts)} points -> {len(line)}, gap at the line {gap:.0f}/1000")
json.dump(out, open(ROOT + 'data/quiz-tracks.json', 'w', encoding='utf-8', newline='\n'), separators=(',', ':'))
