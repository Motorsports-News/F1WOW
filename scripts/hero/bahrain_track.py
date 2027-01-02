"""bahrain_track.py - Bahrain International Circuit (Sakhir) as SVG geometry, from real track coordinates.

Source: MultiViewer circuit map (api.multiviewer.app/api/v1/circuits/63/2025): 730 centre-line points + 15 corner
positions. Cross-checked 2026-12-17 against OpenF1 car GPS of the 2025 race (identical bounding box) and the
published corner count (15); path length 5.34 km vs official 5.412 km (centre line is slightly simplified).
Usage: from bahrain_track import load, ...  ->  dict(path, corners=[(n, x, y)], start=(x, y, angle), box=(w, h))."""
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = HERE + '/../../data/circuits/sakhir-raw.json'


def rdp(pts, eps):
    """Ramer-Douglas-Peucker on an open polyline."""
    if len(pts) < 3:
        return pts
    (x1, y1), (x2, y2) = pts[0], pts[-1]
    dx, dy = x2 - x1, y2 - y1
    n = math.hypot(dx, dy) or 1e-9
    dmax, idx = 0, 0
    for i in range(1, len(pts) - 1):
        d = abs(dy * pts[i][0] - dx * pts[i][1] + x2 * y1 - y2 * x1) / n
        if d > dmax:
            dmax, idx = d, i
    if dmax > eps:
        return rdp(pts[:idx + 1], eps)[:-1] + rdp(pts[idx:], eps)
    return [pts[0], pts[-1]]


def catmull(pts, closed=True):
    """Closed Catmull-Rom spline through pts -> cubic Bezier path data."""
    n = len(pts)
    d = f'M{pts[0][0]:.1f} {pts[0][1]:.1f}'
    for i in range(n if closed else n - 1):
        p0, p1, p2, p3 = pts[(i - 1) % n], pts[i], pts[(i + 1) % n], pts[(i + 2) % n]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d += f'C{c1[0]:.1f} {c1[1]:.1f} {c2[0]:.1f} {c2[1]:.1f} {p2[0]:.1f} {p2[1]:.1f}'
    return d + 'Z'


def load(width=None, height=None, pad=0, eps=0.45, rotate_extra=0, src=SRC):
    """Fit the circuit into width x height (either may be None: keep aspect from the other). Returns geometry."""
    raw = json.load(open(src, encoding='utf-8'))
    theta = math.radians(raw['rotation'] + rotate_extra)
    cs, sn = math.cos(theta), math.sin(theta)
    rot = lambda x, y: (x * cs - y * sn, -(x * sn + y * cs))          # rotate as the official map, then SVG y-down
    P = [rot(x, y) for x, y in zip(raw['x'], raw['y'])]
    C = [(c['number'], *rot(c['trackPosition']['x'], c['trackPosition']['y'])) for c in raw['corners']]
    xs, ys = [p[0] for p in P], [p[1] for p in P]
    x0, y0, bw, bh = min(xs), min(ys), max(xs) - min(xs), max(ys) - min(ys)
    k = min((width - 2 * pad) / bw if width else 1e9, (height - 2 * pad) / bh if height else 1e9)
    W, H = bw * k + 2 * pad, bh * k + 2 * pad
    T = lambda p: ((p[0] - x0) * k + pad, (p[1] - y0) * k + pad)
    P = [T(p) for p in P]
    corners = [(n, *T((x, y))) for n, x, y in C]
    # keep the sampled order starting at the start/finish line; simplify, then smooth
    m = max(range(len(P)), key=lambda i: math.hypot(P[i][0] - P[0][0], P[i][1] - P[0][1]))   # split the loop at its far point
    simp = rdp(P[:m + 1], eps)[:-1] + rdp(P[m:] + [P[0]], eps)[:-1]
    path = catmull(simp)
    sx, sy = P[0]
    nx, ny = P[3]
    return {'path': path, 'corners': corners, 'start': (sx, sy, math.degrees(math.atan2(ny - sy, nx - sx))),
            'box': (W, H), 'scale': k, 'points': len(simp), 'raw_points': P}
