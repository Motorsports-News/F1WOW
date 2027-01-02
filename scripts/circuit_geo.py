"""circuit_geo.py - shared by the circuit guide builder: a track outline with its pole lap, corner sides and corner speeds."""
import json
import math
import sys

ROOT = 'E:/Insta/'
sys.path.insert(0, ROOT + 'scripts/hero')
from bahrain_track import load  # noqa: E402


class Track:
    def __init__(self, key, height=560, pad=46):
        raw = f'{ROOT}data/circuits/{key}-raw.json'
        self.data = json.load(open(f'{ROOT}data/circuits/{key}.json', encoding='utf-8'))
        h = height
        self.geo = load(height=h, pad=pad, src=raw)
        self.W, self.H = self.geo['box']
        self.P = self.geo['raw_points']
        n = len(self.P)
        self.cum = [0.0]
        for i in range(n):
            self.cum.append(self.cum[-1] + math.dist(self.P[i], self.P[(i + 1) % n]))
        self.lap, self.tel = self.data['lap'], self.data['tel']
        self.frac = {int(k): f for k, f in self.data['cornerFractions'].items()}

    def at(self, f):
        """Point on the track at fraction f of the lap."""
        n, d = len(self.P), (f % 1) * self.cum[-1]
        lo, hi = 0, n
        while hi - lo > 1:
            mid = (lo + hi) // 2
            lo, hi = (mid, hi) if self.cum[mid] <= d else (lo, mid)
        a, b = self.P[lo], self.P[(lo + 1) % n]
        u = (d - self.cum[lo]) / ((self.cum[lo + 1] - self.cum[lo]) or 1)
        return a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u

    def speed(self, f):
        for i in range(1, len(self.lap)):
            if self.lap[i][1] >= f:
                a, b = self.lap[i - 1][1], self.lap[i][1]
                return self.tel[i - 1][0] + (self.tel[i][0] - self.tel[i - 1][0]) * ((f - a) / ((b - a) or 1))
        return self.tel[-1][0]

    def turn(self, a, b):
        """Heading change in degrees from fraction a to b (positive = right)."""
        pts = [self.at(a + (b - a) * i / 40) for i in range(41)]
        h = [math.atan2(q[1] - p[1], q[0] - p[0]) for p, q in zip(pts, pts[1:])]
        return math.degrees(sum(math.remainder(y - x, math.tau) for x, y in zip(h, h[1:])))

    def sides(self):
        ks, out = sorted(self.frac), {}
        for i, k in enumerate(ks):
            f = self.frac[k]
            lo = (self.frac[ks[i - 1]] + f) / 2 if i else f - .012
            hi = (self.frac[ks[i + 1]] + f) / 2 if i + 1 < len(ks) else f + .012
            out[k] = self.turn(max(lo, f - .012), min(hi, f + .012))
        return out

    def slowest(self, f, reach=.012):
        """(speed, fraction) of the slowest moment near a corner; if the car is only passing through, the corner point itself."""
        t, v = self.lap, [x[0] for x in self.tel]
        near = [(v[i], t[i][1]) for i in range(1, len(t) - 1) if abs(t[i][1] - f) < reach and v[i - 1] >= v[i] <= v[i + 1]]
        return min(near) if near else (round(self.speed(f)), f)

    def approach(self, k):
        """Highest speed on the way to the slowest point of corner k: walk back while the car was faster before."""
        at = self.slowest(self.frac[k])[1]
        i = min(range(len(self.lap)), key=lambda q: abs(self.lap[q][1] - at))
        best = self.tel[i][0]
        while i > 0 and self.tel[i - 1][0] >= best - 3:
            i -= 1
            best = max(best, self.tel[i][0])
        return best
