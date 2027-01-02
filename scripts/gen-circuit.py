"""gen-circuit.py - circuit guide pages (circuit-<key>.html). Run: python scripts/gen-circuit.py
Map, speed line and corner speeds come from data/circuits/<track>.json (a real pole lap: OpenF1 GPS + telemetry, see build-sakhir-data.py).
Winners, grid places and pole times come from data/circuits/<key>-results.json (Jolpica; refresh with --fetch). Text lives in this file.
The header and footer are copied from calendar.html, so they stay the same as on the other pages."""
import html
import json
import math
import re
import sys
import time
import urllib.request

sys.stdout.reconfigure(encoding='utf-8')
ROOT = 'E:/Insta/'
sys.path.insert(0, ROOT + 'scripts/hero')
from bahrain_track import load  # noqa: E402

VERSION = '20270102a'
RESULTS = ROOT + 'data/circuits/bahrain-results.json'
esc = html.escape
name = lambda d: d['givenName'] + ' ' + d['familyName']  # noqa: E731
TEAM = {'ferrari': '#F91536', 'renault': '#F2C500', 'brawn': '#B8DD5A', 'red_bull': '#3671C6', 'mercedes': '#27F4D2', 'mclaren': '#FF8700'}


def fetch():
    """Every Bahrain Grand Prix raced at Sakhir on any layout, with winner, winner's grid place and pole. The 2020 Sakhir GP is another race."""
    def get(q):
        time.sleep(0.7)
        with urllib.request.urlopen(f'https://api.jolpi.ca/ergast/f1/circuits/bahrain/{q}.json?limit=100', timeout=30) as r:
            return {(x['season'], x['round']): x for x in json.load(r)['MRData']['RaceTable']['Races']}
    win, pole = get('results/1'), get('qualifying/1')
    rows = []
    for k, r in win.items():
        if r['raceName'] != 'Bahrain Grand Prix':
            continue
        w, p = r['Results'][0], pole[k]['QualifyingResults'][0]
        rows.append({'year': int(k[0]), 'winner': name(w['Driver']), 'team': w['Constructor']['name'], 'teamId': w['Constructor']['constructorId'],
                     'grid': int(w['grid']), 'pole': name(p['Driver']), 'poleTime': p.get('Q3') or p.get('Q2') or p.get('Q1')})
    json.dump(rows, open(RESULTS, 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, indent=1)


if '--fetch' in sys.argv:
    fetch()
rows = json.load(open(RESULTS, encoding='utf-8'))
secs = lambda t: int(t.split(':')[0]) * 60 + float(t.split(':')[1])  # noqa: E731

# ------------------------------------------------------------------ lap data -> map
C = json.load(open(ROOT + 'data/circuits/sakhir.json', encoding='utf-8'))
PAD = 46
geo = load(height=560, pad=PAD)
W, H = geo['box']
P = geo['raw_points']
n = len(P)
cum = [0.0]
for i in range(n):
    a, b = P[i], P[(i + 1) % n]
    cum.append(cum[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))


def at(f):
    """Point on the track and direction at fraction f of the lap."""
    d = (f % 1) * cum[-1]
    lo, hi = 0, n
    while hi - lo > 1:
        mid = (lo + hi) // 2
        lo, hi = (mid, hi) if cum[mid] <= d else (lo, mid)
    a, b = P[lo], P[(lo + 1) % n]
    u = (d - cum[lo]) / ((cum[lo + 1] - cum[lo]) or 1)
    return a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u


lap, tel = C['lap'], C['tel']


def speed(f):
    for i in range(1, len(lap)):
        if lap[i][1] >= f:
            u = (f - lap[i - 1][1]) / ((lap[i][1] - lap[i - 1][1]) or 1)
            return tel[i - 1][0] + (tel[i][0] - tel[i - 1][0]) * u
    return tel[-1][0]


def colour(v):
    """Slow = F1 red, fast = white."""
    u = max(0, min(1, (v - 70) / 230))
    return '#%02x%02x%02x' % tuple(round(a + (b - a) * u) for a, b in zip((225, 6, 0), (255, 255, 255)))


SEG = 260
track = ''
for i in range(SEG):
    (x1, y1), (xm, ym), (x2, y2) = at(i / SEG), at((i + .5) / SEG), at((i + 1.15) / SEG)
    track += f'<path d="M{x1:.1f} {y1:.1f}L{xm:.1f} {ym:.1f} {x2:.1f} {y2:.1f}" stroke="{colour(speed((i + .5) / SEG))}"/>'

LEFT = {2, 5, 7, 9, 10, 11}    # read off the map, lap runs clockwise
corners = []
for k, f in C['cornerFractions'].items():
    (xa, ya), (x, y), (xb, yb) = at(f - .004), at(f), at(f + .004)
    tx, ty = xb - xa, yb - ya
    L = math.hypot(tx, ty)
    sides = [(x + s * -ty / L * 25, y + s * tx / L * 25) for s in (1, -1)]
    lx, ly = max(sides, key=lambda q: min(math.hypot(q[0] - p[0], q[1] - p[1]) for p in P))
    # slowest moment near the corner; where the car is only passing through (speed still rising or falling), the corner point itself
    near = [(tel[i][0], lap[i][1]) for i in range(1, len(lap) - 1) if abs(lap[i][1] - f) < .012 and tel[i - 1][0] >= tel[i][0] <= tel[i + 1][0]] or [(round(speed(f)), f)]
    corners.append({'n': int(k), 'f': round(f, 4), 'side': 'left' if int(k) in LEFT else 'right', 'v': min(near)[0], 'at': min(near)[1], 'x': lx, 'y': ly})
# keep neighbouring numbers apart
for _ in range(60):
    for i, a in enumerate(corners):
        for b in corners[i + 1:]:
            dx, dy = b['x'] - a['x'], b['y'] - a['y']
            d = math.hypot(dx, dy) or 1
            if d < 31:
                s = (31 - d) / 2 / d
                a['x'], a['y'], b['x'], b['y'] = a['x'] - dx * s, a['y'] - dy * s, b['x'] + dx * s, b['y'] + dy * s
V = {c['n']: c['v'] for c in corners}
approach = lambda k: max(tel[i][0] for i in range(len(lap)) if C['cornerFractions'][str(k)] - .13 < lap[i][1] < C['cornerFractions'][str(k)])  # noqa: E731

NOTE = {1: 'The Michael Schumacher corner, and the biggest stop of the lap.', 4: 'Hard braking after a long straight. The second big passing place.',
        8: 'A slow hairpin.', 10: 'Downhill, and you brake while still turning. One of the hardest corners to get right.',
        11: 'The start of the fast, flowing part of the lap.', 14: 'The exit matters most: it leads on to the main straight.'}
xy = []
for (t, f), m in zip(lap, tel):
    x, y = at(max(0, f))
    xy.append([t, round(max(0, f), 4), round(x, 1), round(y, 1), m[0], min(100, m[1]), 1 if m[2] else 0, m[3]])
payload = {'zone': 'Asia/Bahrain', 'lap': xy, 'len': C['lengthKm'], 'corners': [{'n': c['n'], 'f': c['f'], 'at': round(c['at'], 4), 'side': c['side'], 'note': NOTE.get(c['n'], '')} for c in corners]}

TW, TH = 1000, 150
ty = lambda v: TH - 6 - (v - 40) / 290 * (TH - 12)  # noqa: E731
line = 'M' + 'L'.join(f'{r[1] * TW:.1f} {ty(r[4]):.1f}' for r in xy)
zones = []
for a, b in zip(xy, xy[1:]):
    if a[6]:
        if zones and zones[-1][1] == a[1]:
            zones[-1][1] = b[1]
        else:
            zones.append([a[1], b[1]])
brake = ''.join(f'<rect x="{a * TW:.1f}" y="0" width="{(b - a) * TW:.1f}" height="{TH}"/>' for a, b in zones)
first = min(xy, key=lambda r: abs(r[1] - corners[0]['at']))
sx, sy = at(0)
ax, ay = at(.004)
ang = math.degrees(math.atan2(ay - sy, ax - sx))
clock = lambda t: f'{int(t // 60)}:{t % 60:06.3f}'  # noqa: E731

MAJOR = {1, 4, 8, 10, 11, 13, 14}
btns = ''.join(f'<button type="button" class="cg-c" data-c="{c["n"]}" style="left:{c["x"] / W * 100:.2f}%;top:{c["y"] / H * 100:.2f}%" aria-label="Go to turn {c["n"]}">{c["n"]}</button>' for c in corners)
ticks = ''.join(f'<span class="{"" if c["n"] in MAJOR else "cg-minor"}" style="left:{c["f"] * 100:.2f}%">{c["n"]}</span>' for c in corners)

# ------------------------------------------------------------------ results
grid = {}
for r in rows:
    grid.setdefault(r['grid'], []).append(r)
assert len(rows) == 21 and max(grid) == 4 and sum(len(v) for v in grid.values()) == 21
wins = lambda k, v: sum(r[k] == v for r in rows)  # noqa: E731
assert (wins('winner', 'Lewis Hamilton'), wins('winner', 'Sebastian Vettel'), wins('winner', 'Fernando Alonso'), wins('team', 'Ferrari'), wins('team', 'Mercedes')) == (5, 4, 3, 7, 6)
ORD = {1: 'Pole', 2: '2nd', 3: '3rd', 4: '4th'}
WORDS = {11: 'eleven', 5: 'five', 3: 'three', 2: 'two'}
last = lambda s: s.split(' ', 1)[1]  # noqa: E731
gridrows = ''.join(f'<div class="cg-gr"><dt>{ORD[g]} <b>{len(grid[g])}</b></dt><dd>' + ''.join(
    f'<span><i style="background:{TEAM[r["teamId"]]}"></i>{r["year"]} {esc(last(r["winner"]))}</span>' for r in grid[g]) + '</dd></div>' for g in sorted(grid))
gridrows += '<div class="cg-gr"><dt>5th or lower <b>0</b></dt><dd>Nobody yet</dd></div>'
mod = [r for r in rows if r['year'] >= 2012]
best = min(mod, key=lambda r: secs(r['poleTime']))
assert best['year'] == 2020 and best['poleTime'] == '1:27.264' and len(mod) == 14
poles = ''.join(f'<li{" class=is-best" if r is best else ""}><span>{r["year"]}</span><span>{esc(r["pole"])}</span><span class="cg-track" aria-hidden="true"><i style="left:{(secs(r["poleTime"]) - 87) / 7 * 100:.1f}%"></i></span><b>{r["poleTime"]}</b></li>' for r in mod)
table = ''.join(f'<tr><td>{r["year"]}</td><td><i style="background:{TEAM[r["teamId"]]}"></i>{esc(r["winner"])}</td><td>{esc(r["team"])}</td><td>{r["grid"]}</td><td>{esc(r["pole"])}</td></tr>' for r in reversed(rows))

# ------------------------------------------------------------------ weekend (formula1.com/en/racing/2027/bahrain, read 2 Jan 2027: local times, +03:00)
SES = [('Practice 1', 'Fri 12 Mar', '14:30', '2027-03-12T11:30Z'), ('Sprint Qualifying', 'Fri 12 Mar', '18:30', '2027-03-12T15:30Z'),
       ('Sprint', 'Sat 13 Mar', '15:00', '2027-03-13T12:00Z'), ('Qualifying', 'Sat 13 Mar', '19:00', '2027-03-13T16:00Z'),
       ('Grand Prix', 'Sun 14 Mar', '18:00', '2027-03-14T15:00Z')]
for _, _, loc, utc in SES:
    m = int(utc[11:13]) * 60 + int(utc[14:16]) + 180
    assert loc == f'{m // 60:02d}:{m % 60:02d}'
# "Your time" is filled in by js/circuit.js from the visitor's own clock; without JavaScript only the track time shows
sessions = ''.join(f'<tr><th scope="row">{s}</th><td class="cg-you" data-utc="{u}" hidden></td><td><span>{d}</span> <b>{l}</b></td></tr>' for s, d, l, u in SES)

pas = lambda k, h, t: f'<li><button type="button" class="cg-show" data-c="{k}">Turn {k}<small>Show on the map</small></button><p><b>{h}</b> {t}</p></li>'  # noqa: E731
passing = ''.join([
    pas(1, f'{approach(1)} down to {V[1]} km/h.', 'The longest straight ends in the slowest corner, so this is where most moves are tried. A car that gets a clean run out of Turn 15 has the whole pit straight to catch up.'),
    pas(4, f'{approach(4)} down to {V[4]} km/h.', 'Hard braking again after a long straight. If a move at Turn 1 fails, the driver who lost out often gets another go here.'),
    pas(10, f'{approach(10)} down to {V[10]} km/h.', 'Not a place to pass, but a place to lose time. The corner drops downhill and the car is already turning left through Turn 9 when the braking starts.'),
    pas(11, f'{approach(11)} down to {V[11]} km/h.', 'The third chance, at the end of the back straight. It is a faster corner, so cars slow down less and the move is harder.')])

HIST = [('2004', 'Bahrain hosts the first Formula 1 race in the Middle East. Michael Schumacher wins it from pole for Ferrari.'),
        ('2010', 'A longer layout is used once: 6.299 km a lap and 49 laps. Fernando Alonso wins on his Ferrari debut.'),
        ('2011', 'The race is cancelled because of the protests in the country.'),
        ('2014', 'The first Bahrain Grand Prix under floodlights. Lewis Hamilton beats his Mercedes team-mate Nico Rosberg.'),
        ('2020', 'Two races on back-to-back weekends. In the first, Romain Grosjean escapes from a burning car on lap one with burns to his hands. The second, called the Sakhir Grand Prix, uses the short 3.543 km outer track, and Sergio P&eacute;rez takes his first win.'),
        ('2026', 'No race at Sakhir. The event is moved to Sepang and run as the &ldquo;Bahrain Grand Prix in Malaysia&rdquo;, so it does not count in the numbers on this page.'),
        ('2027', 'Bahrain is back as the season opener, with a Sprint for the first time.')]
hist = ''.join(f'<div><dt>{y}</dt><dd>{t}</dd></div>' for y, t in HIST)
FACTS = [('Lap length', '5.412 km'), ('Corners', '15'), ('Race laps in 2027', '54'), ('Race distance', '292.002 km'), ('First Grand Prix', '2004'),
         ('Race lap record', '1:31.447<small>Pedro de la Rosa, McLaren, 2005, current layout</small>'), ('Fastest pole lap', '1:27.264<small>Lewis Hamilton, Mercedes, 2020</small>'),
         ('Most wins', '5<small>Lewis Hamilton</small>'), ('Most team wins', '7<small>Ferrari</small>')]
facts = ''.join(f'<div><dt>{a}</dt><dd>{b}</dd></div>' for a, b in FACTS)

TITLE = 'Bahrain F1 Circuit Guide: Map, Lap, Times and Winners'
DESC = 'Bahrain International Circuit explained: a pole lap you can drag through, the 2027 race weekend times on your clock, where drivers overtake and every winner.'
assert len(TITLE) <= 60 and 140 <= len(DESC) <= 160, len(DESC)
URL = 'https://f1wownews.com/circuit-bahrain.html'
MAIN = f'''<main class="main" id="main">
    <div class="cg">
        <section class="cg-lap" aria-labelledby="cgH1">
            <div class="cg-head">
                <p class="cg-crumb"><a href="calendar.html">Calendar</a> / Bahrain</p>
                <h1 id="cgH1">Bahrain International Circuit</h1>
                <p class="cg-lead">Ride along with a real pole lap. Drag the speed line, or tap a corner.</p>
            </div>
            <div class="cg-map">
                <svg viewBox="0 0 {W:.0f} {H:.0f}" role="img" aria-label="Map of the Bahrain International Circuit with 15 numbered corners. Red parts are slow, white parts are fast.">
                    <path d="{geo['path']}" class="cg-bed"/>
                    <g class="cg-seg">{track}</g>
                    <g transform="translate({sx:.1f} {sy:.1f}) rotate({ang:.1f})"><path class="cg-sf" d="M0 -13V13"/></g>
                    <circle id="cgDot" class="cg-dot" r="9" cx="{first[2]}" cy="{first[3]}"/>
                </svg>
                {btns}
            </div>
            <div class="cg-read">
                <p class="cg-turn" id="cgTurn" aria-live="polite"><b>Turn 1</b> <span>{NOTE[1]}</span></p>
                <p class="cg-speed"><b id="cgSpeed">{first[4]}</b> km/h</p>
                <dl class="cg-tel">
                    <div><dt>Gear</dt><dd id="cgGear">{first[7]}</dd></div>
                    <div><dt>Lap time</dt><dd id="cgTime">{clock(first[0])}</dd></div>
                    <div><dt>Throttle</dt><dd class="cg-bar"><i id="cgThr" style="transform:scaleX({first[5] / 100})"></i></dd></div>
                    <div><dt>Brake</dt><dd class="cg-bar cg-bar-b"><i id="cgBrk" style="transform:scaleX({first[6]})"></i></dd></div>
                </dl>
                <button type="button" class="cg-play" id="cgPlay" hidden>Play the lap</button>
            </div>
            <div class="cg-trace">
                <div class="cg-plot">
                    <svg viewBox="0 0 {TW} {TH}" preserveAspectRatio="none" aria-hidden="true"><g class="cg-brk">{brake}</g><path class="cg-line" d="{line}"/></svg>
                    <span class="cg-ymax" aria-hidden="true">300 <em>km/h</em></span><span class="cg-ymin" aria-hidden="true">100</span>
                    <i class="cg-cur" id="cgCur" style="left:{first[1] * 100:.2f}%"></i>
                    <input type="range" id="cgRange" min="0" max="1000" step="1" value="{first[1] * 1000:.0f}" aria-label="Position on the lap">
                </div>
                <div class="cg-ticks" aria-hidden="true">{ticks}</div>
                <p class="cg-key">Speed around the lap, corner numbers below. Shaded parts are braking. This is Oscar Piastri&rsquo;s pole lap from 2025, 1:29.841, drawn from <a href="https://openf1.org" target="_blank" rel="noopener">OpenF1</a> car data.</p>
            </div>
        </section>

        <section class="cg-s" aria-labelledby="cgFacts">
            <h2 id="cgFacts">The circuit in numbers</h2>
            <dl class="cg-facts">{facts}</dl>
            <p class="cg-p">The race is three laps shorter than last time. In 2025 it was 57 laps, but <a href="f1-2027-engine-rules-explained.html">the 2027 rules</a> cut most Grands Prix from 305 to 290 km for this season, and 54 laps is enough here.</p>
        </section>

        <section class="cg-s" aria-labelledby="cgWeek">
            <h2 id="cgWeek">Bahrain Grand Prix 2027: when to watch</h2>
            <p class="cg-p">Round 1 of the season, March 12 to 14, and a Sprint weekend. That means only one practice session before the times count.</p>
            <div class="cg-scroll"><table class="cg-table cg-week">
                <thead><tr><th scope="col">Session</th><th scope="col" class="cg-you" hidden>Your time</th><th scope="col">At the track</th></tr></thead>
                <tbody>{sessions}</tbody>
            </table></div>
            <p class="cg-p" id="cgZone" hidden></p>
            <p class="cg-p">These are the official times published by Formula 1, read on January 2. All teams test at this track first, from February 24 to 27. See the <a href="f1-2027-pre-season-guide-launches-testing-opener.html">pre-season guide</a>, or <a href="how-to-watch-f1.html">how to watch F1</a> in your country.</p>
        </section>

        <section class="cg-s" aria-labelledby="cgPass">
            <h2 id="cgPass">Where the race is won and lost</h2>
            <ul class="cg-pass">{passing}</ul>
        </section>

        <section class="cg-s" aria-labelledby="cgGrid">
            <h2 id="cgGrid">You have to start near the front</h2>
            <p class="cg-p">Passing is possible here, yet nobody has won the Bahrain Grand Prix from lower than fourth on the grid. In 21 races, {WORDS[len(grid[1])]} winners started from pole.</p>
            <dl class="cg-grid">{gridrows}</dl>
        </section>

        <section class="cg-s" aria-labelledby="cgPole">
            <h2 id="cgPole">Pole times since 2012</h2>
            <p class="cg-p">The quickest pole lap is still from 2020. The cars that followed in 2022, built to new rules, have not matched it.</p>
            <div class="cg-axis" aria-hidden="true"><span>Faster</span><span>Slower</span></div>
            <ol class="cg-poles">{poles}</ol>
        </section>

        <section class="cg-s" aria-labelledby="cgHist">
            <h2 id="cgHist">The story so far</h2>
            <dl class="cg-hist">{hist}</dl>
        </section>

        <section class="cg-s" aria-labelledby="cgWin">
            <h2 id="cgWin">Every Bahrain Grand Prix winner at Sakhir</h2>
            <div class="cg-scroll"><table class="cg-table cg-wins">
                <thead><tr><th scope="col">Year</th><th scope="col">Winner</th><th scope="col">Team</th><th scope="col">Started</th><th scope="col">Fastest in qualifying</th></tr></thead>
                <tbody>{table}</tbody>
            </table></div>
            <p class="cg-p">Know your circuits? Try today&rsquo;s <a href="f1-quiz.html">F1 quiz</a>, or see the full <a href="calendar.html">2027 calendar</a>.</p>
        </section>
    </div>
    <script type="application/json" id="cgData">{json.dumps(payload, ensure_ascii=False, separators=(',', ':'))}</script>
</main>'''

# ------------------------------------------------------------------ page shell
s = open(ROOT + 'calendar.html', encoding='utf-8', newline='').read().replace('\r\n', '\n')
quiz = open(ROOT + 'f1-quiz.html', encoding='utf-8').read().replace('\r\n', '\n')
head = quiz[:quiz.index('    <style>')]
head = head.replace('https://f1wownews.com/f1-quiz.html', URL).replace('og-f1-quiz-wheel.jpg', 'og-circuit-bahrain.jpg')
old_t = re.search(r'<title>(.*?) - F1wow News</title>', head).group(1)
old_d = re.search(r'<meta name="description" content="(.*?)">', head).group(1)
old_alt = re.search(r'og:image:alt" content="(.*?)"', head).group(1)
head = head.replace(old_t, TITLE).replace(old_d, DESC).replace(old_alt, 'Map of the Bahrain International Circuit coloured by speed')
head = re.sub(r'\s*<script type="application/ld\+json">.*?</script>', '', head, flags=re.S)
ld = {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
    {'@type': 'ListItem', 'position': i + 1, 'name': a, 'item': b} for i, (a, b) in enumerate(
        [('Home', 'https://f1wownews.com/'), ('Calendar', 'https://f1wownews.com/calendar.html'), ('Bahrain International Circuit', URL)])]}
head += f'    <link rel="stylesheet" href="circuit.css?v={VERSION}">\n    <script type="application/ld+json">{json.dumps(ld)}</script>\n</head>\n'
body = s[s.index('<body'):s.index('<main')]
foot = s[s.index('</main>') + 7:]
footer = foot[:foot.index('</footer>') + 9]
ver = re.search(r'script\.js\?v=\w+', s).group(0)
out = head + body + MAIN + footer + f'\n\n    <script src="{ver}"></script>\n    <script src="js/circuit.js?v={VERSION}" defer></script>\n</body>\n</html>\n'
assert 'quiz' not in head.lower() or 'f1-quiz' not in head, 'leftover quiz text in head'
open(ROOT + 'circuit-bahrain.html', 'w', encoding='utf-8', newline='\n').write(out)
print('circuit-bahrain.html', len(out) // 1024, 'KB; map', round(W), 'x', round(H), '; corners', [(c['n'], c['side'][0], c['v']) for c in corners])
