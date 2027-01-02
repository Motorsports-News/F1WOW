"""gen-circuit.py - circuit guide pages (circuit-<country>.html). Run: python scripts/gen-circuit.py   (--fetch refreshes the winners)
Words and official numbers: circuit_pages.py. Map, speed line and corner speeds: data/circuits/<track>.json, a real pole lap
(build-circuit-data.py, build-sakhir-data.py). Winners, grid places and pole times: data/circuits/<country>-results.json.
The header and footer are copied from calendar.html, so they stay the same as on the other pages."""
import html
import json
import math
import re
import sys
import time
import urllib.request
from datetime import datetime, timedelta

sys.stdout.reconfigure(encoding='utf-8')
ROOT = 'E:/Insta/'
sys.path.insert(0, ROOT + 'scripts')
from circuit_geo import Track  # noqa: E402
from circuit_pages import PAGES  # noqa: E402

VERSION = '20270102d'
esc = html.escape
name = lambda d: d['givenName'] + ' ' + d['familyName']  # noqa: E731
secs = lambda t: int(t.split(':')[0]) * 60 + float(t.split(':')[1])  # noqa: E731
clock = lambda t: f'{int(t // 60)}:{t % 60:06.3f}'  # noqa: E731
last = lambda s: s.split(' ', 1)[1]  # noqa: E731
TEAM = {'ferrari': '#F91536', 'renault': '#F2C500', 'brawn': '#B8DD5A', 'red_bull': '#3671C6', 'mercedes': '#27F4D2', 'mclaren': '#FF8700', 'williams': '#64C4FF', 'lotus_f1': '#C9A227'}
WORDS = ['no', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten', 'eleven', 'twelve']
ORD = lambda g: 'Pole' if g == 1 else f'{g}{"th" if 10 < g < 14 else {1: "st", 2: "nd", 3: "rd"}.get(g % 10, "th")}'  # noqa: E731
# fastest in qualifying where Jolpica has no qualifying data (checked on the Wikipedia race pages)
NO_QUALIFYING = {2001: ('Michael Schumacher', '1:26.892'), 2002: ('Rubens Barrichello', '1:25.843')}


def fetch(cfg):
    """Every running of this Grand Prix at this circuit, with winner, the winner's grid place and the fastest in qualifying."""
    def get(q):
        time.sleep(0.7)
        req = urllib.request.Request(f'https://api.jolpi.ca/ergast/f1/circuits/{cfg["jolpica"]}/{q}.json?limit=100', headers={'User-Agent': 'circuit-guide/1.0'})
        with urllib.request.urlopen(req, timeout=30) as r:
            return {(x['season'], x['round']): x for x in json.load(r)['MRData']['RaceTable']['Races']}
    win, pole = get('results/1'), get('qualifying/1')
    rows = []
    for k, r in win.items():
        if r['raceName'] != cfg['gp']:
            continue
        w, y = r['Results'][0], int(k[0])
        p = pole[k]['QualifyingResults'][0] if k in pole else None
        who, t = (name(p['Driver']), p.get('Q3') or p.get('Q2') or p.get('Q1')) if p else NO_QUALIFYING[y]
        rows.append({'year': y, 'winner': name(w['Driver']), 'team': w['Constructor']['name'].replace('Lotus F1', 'Lotus'), 'teamId': w['Constructor']['constructorId'], 'grid': int(w['grid']), 'pole': who, 'poleTime': t})
    json.dump(rows, open(f'{ROOT}data/circuits/{cfg["results"]}-results.json', 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, indent=1)


def colour(v):
    """Slow = F1 red, fast = white."""
    u = max(0, min(1, (v - 70) / 230))
    return '#%02x%02x%02x' % tuple(round(a + (b - a) * u) for a, b in zip((225, 6, 0), (255, 255, 255)))


def corner_list(T, cfg):
    """Corner numbers beside the track, with side, slowest speed and a short note."""
    out, angle = [], T.sides()
    wide = T.W / 807     # wider maps are drawn smaller, so their numbers need more room
    for k, f in T.frac.items():
        (xa, ya), (x, y), (xb, yb) = T.at(f - .004), T.at(f), T.at(f + .004)
        tx, ty = xb - xa, yb - ya
        L = math.hypot(tx, ty)
        sides = [(x + s * -ty / L * 25 * wide, y + s * tx / L * 25 * wide) for s in (1, -1)]
        lx, ly = max(sides, key=lambda q: min(math.hypot(q[0] - p[0], q[1] - p[1]) for p in T.P))
        v, at = T.slowest(f)
        side = cfg['sides'].get(k) or ('right' if angle[k] > 0 else 'left')
        note = cfg['notes'].get(k, '') or ('A quick bend.' if abs(angle[k]) < 25 and k not in cfg['sides'] and cfg['track'] != 'sakhir' else '')
        out.append({'n': k, 'f': round(f, 4), 'side': side, 'v': v, 'at': at, 'x': lx, 'y': ly, 'note': note})
    shown = [c for c in out if c['n'] in cfg.get('map_numbers', T.frac)]
    for _ in range(60):     # keep neighbouring numbers apart
        for i, a in enumerate(shown):
            for b in shown[i + 1:]:
                dx, dy = b['x'] - a['x'], b['y'] - a['y']
                d = math.hypot(dx, dy) or 1
                if d < 31 * wide:
                    s = (31 * wide - d) / 2 / d
                    a['x'], a['y'], b['x'], b['y'] = a['x'] - dx * s, a['y'] - dy * s, b['x'] + dx * s, b['y'] + dy * s
    return out, shown


def tick_labels(corners, major):
    """Corner numbers under the speed line: the main ones always, others where there is room."""
    keep = [c for c in corners if c['n'] in major]
    for c in corners:
        if c not in keep and all(abs(c['f'] - k['f']) >= .0145 for k in keep):
            keep.append(c)
    return ''.join(f'<span class="{"" if c["n"] in major else "cg-minor"}" style="left:{c["f"] * 100:.2f}%">{c["n"]}</span>' for c in corners if c in keep)


def build(cfg, shell):
    rows = json.load(open(f'{ROOT}data/circuits/{cfg["results"]}-results.json', encoding='utf-8'))
    T = Track(cfg['track'])
    lap, tel, geo, W, H = T.lap, T.tel, T.geo, T.W, T.H
    pole = T.data['pole']
    SEG, track = 260, ''
    for i in range(SEG):
        (x1, y1), (xm, ym), (x2, y2) = T.at(i / SEG), T.at((i + .5) / SEG), T.at((i + 1.15) / SEG)
        track += f'<path d="M{x1:.1f} {y1:.1f}L{xm:.1f} {ym:.1f} {x2:.1f} {y2:.1f}" stroke="{colour(T.speed((i + .5) / SEG))}"/>'
    corners, shown = corner_list(T, cfg)
    V = {c['n']: c['v'] for c in corners}
    xy = []
    for (t, f), m in zip(lap, tel):
        x, y = T.at(max(0, f))
        xy.append([t, round(max(0, f), 4), round(x, 1), round(y, 1), m[0], min(100, m[1]), 1 if m[2] else 0, m[3]])
    payload = {'zone': cfg['zone'], 'lap': xy, 'len': T.data['lengthKm'], 'corners': [{'n': c['n'], 'f': c['f'], 'at': round(c['at'], 4), 'side': c['side'], 'note': c['note']} for c in corners]}

    TW, TH = 1000, 150
    ty = lambda v: TH - 6 - (v - 40) / 290 * (TH - 12)  # noqa: E731
    line = 'M' + 'L'.join(f'{r[1] * TW:.1f} {max(2, ty(r[4])):.1f}' for r in xy)
    zones = []
    for a, b in zip(xy, xy[1:]):
        if a[6]:
            if zones and zones[-1][1] == a[1]:
                zones[-1][1] = b[1]
            else:
                zones.append([a[1], b[1]])
    brake = ''.join(f'<rect x="{a * TW:.1f}" y="0" width="{(b - a) * TW:.1f}" height="{TH}"/>' for a, b in zones)
    first = min(xy, key=lambda r: abs(r[1] - corners[0]['at']))
    sx, sy = T.at(0)
    ax, ay = T.at(.004)
    ang = math.degrees(math.atan2(ay - sy, ax - sx))
    btns = ''.join(f'<button type="button" class="cg-c" data-c="{c["n"]}" style="left:{c["x"] / W * 100:.2f}%;top:{c["y"] / H * 100:.2f}%" aria-label="Go to turn {c["n"]}">{c["n"]}</button>' for c in shown)
    ticks = tick_labels(corners, cfg['major'])

    # ---------------------------------------------------------------- results
    grid = {}
    for r in rows:
        grid.setdefault(r['grid'], []).append(r)
    wins = lambda k, v: sum(r[k] == v for r in rows)  # noqa: E731
    top = lambda k: max({r[k] for r in rows}, key=lambda v: wins(k, v))  # noqa: E731
    C = cfg['check']
    assert len(rows) == C['races'] and (top('winner'), wins('winner', top('winner'))) == C['driver'] and (top('team'), wins('team', top('team'))) == C['team'], (len(rows), top('winner'), top('team'))
    gridrows = ''.join(f'<div class="cg-gr"><dt>{ORD(g)} <b>{len(grid.get(g, []))}</b></dt><dd>' + (''.join(
        f'<span><i style="background:{TEAM[r["teamId"]]}"></i>{r["year"]} {esc(last(r["winner"]))}</span>' for r in grid[g]) if g in grid else 'Nobody yet') + '</dd></div>'
        for g in sorted(set(grid) | {1, 2, 3, 4}))
    if max(grid) == 4:
        gridrows += '<div class="cg-gr"><dt>5th or lower <b>0</b></dt><dd>Nobody yet</dd></div>'
    mod = [r for r in rows if r['year'] >= cfg['pole_from']]
    best = min(mod, key=lambda r: secs(r['poleTime']))
    assert (best['poleTime'], best['year']) == C['pole'], best
    lo, hi = math.floor(secs(best['poleTime'])), math.ceil(max(secs(r['poleTime']) for r in mod))
    poles = ''.join(f'<li{" class=is-best" if r is best else ""}><span>{r["year"]}</span><span>{esc(r["pole"])}</span><span class="cg-track" aria-hidden="true"><i style="left:{(secs(r["poleTime"]) - lo) / (hi - lo) * 100:.1f}%"></i></span><b>{r["poleTime"]}</b></li>' for r in mod)
    table = ''.join(f'<tr><td>{r["year"]}</td><td><i style="background:{TEAM[r["teamId"]]}"></i>{esc(r["winner"])}</td><td>{esc(r["team"])}</td><td>{r["grid"]}</td><td>{esc(r["pole"])}</td></tr>' for r in reversed(rows))
    on_pole = len(grid[1])
    word = WORDS[on_pole] if on_pole < len(WORDS) else str(on_pole)
    fill = {'races': WORDS[len(rows)] if len(rows) < 13 else len(rows), 'pole_wins': word, 'Pole_wins': word.capitalize()}

    # ---------------------------------------------------------------- weekend: track time + UTC; "Your time" is filled in by js/circuit.js
    sessions = ''
    for s, loc, off in cfg['sessions']:
        d = datetime.fromisoformat(loc)
        u = (d - timedelta(hours=off)).strftime('%Y-%m-%dT%H:%MZ')
        sessions += f'<tr><th scope="row">{s}</th><td class="cg-you" data-utc="{u}" hidden></td><td><span>{d:%a} {d.day} {d:%b}</span> <b>{d:%H:%M}</b></td></tr>'

    passing = ''.join(f'<li><button type="button" class="cg-show" data-c="{k}">Turn {k}<small>Show on the map</small></button><p><b>{T.approach(k)} down to {V[k]} km/h.</b> {t}</p></li>' for k, t in cfg['passing'])
    hist = ''.join(f'<div><dt>{y}</dt><dd>{t}</dd></div>' for y, t in cfg['hist'])
    team_of = next(r['team'] for r in rows if r is best) if best['pole'] == best['winner'] else cfg.get('best_team')
    FACTS = [('Lap length', cfg['length']), ('Corners', str(len(corners))), ('Race laps in 2027', str(cfg['laps'])), ('Race distance', cfg['distance']), ('First F1 race', str(rows[0]['year'])),
             ('Race lap record', f'{cfg["record"][0]}<small>{cfg["record"][1]}</small>'),
             ('Fastest pole lap', f'{best["poleTime"]}<small>{best["pole"]}, {team_of or pole["team"]}, {best["year"]}</small>'),
             ('Most wins', f'{C["driver"][1]}<small>{C["driver"][0]}</small>'), ('Most team wins', f'{C["team"][1]}<small>{C["team"][0]}</small>')]
    km, n_laps, dist = float(cfg['length'].split()[0]), cfg['laps'], float(cfg['distance'].split()[0])
    assert 290 - km < dist < 296 and abs(km * n_laps - dist) < .4, 'laps and distance do not fit'
    facts = ''.join(f'<div><dt>{a}</dt><dd>{b}</dd></div>' for a, b in FACTS)
    others = [f'<a href="{p["slug"]}.html">{p["crumb"]}</a>' for p in PAGES if p is not cfg]
    more = ', '.join(others[:-1]) + ' and ' + others[-1]
    width = f' style="max-width:{cfg["map_width"]}px"' if 'map_width' in cfg else ''

    main = f'''<main class="main" id="main">
    <div class="cg">
        <section class="cg-lap" aria-labelledby="cgH1">
            <div class="cg-head">
                <p class="cg-crumb"><a href="calendar.html">Calendar</a> / {cfg['crumb']}</p>
                <h1 id="cgH1">{cfg['name']}</h1>
                <p class="cg-lead">Ride along with a real pole lap. Drag the speed line, or tap a corner.</p>
            </div>
            <div class="cg-map" data-card="{cfg['card']} in {clock(pole['time'])}"{width}>
                <svg viewBox="0 0 {W:.0f} {H:.0f}" role="img" aria-label="Map of the {cfg['name']} with {len(corners)} numbered corners. Red parts are slow, white parts are fast.">
                    <path d="{geo['path']}" class="cg-bed"/>
                    <g class="cg-seg">{track}</g>
                    <g transform="translate({sx:.1f} {sy:.1f}) rotate({ang:.1f})"><path class="cg-sf" d="M0 -13V13"/></g>
                    <circle id="cgDot" class="cg-dot" r="9" cx="{first[2]}" cy="{first[3]}"/>
                </svg>
                {btns}
            </div>
            <div class="cg-read">
                <p class="cg-turn" id="cgTurn" aria-live="polite"><b>Turn 1</b> <span>{corners[0]['note'] or 'A ' + corners[0]['side'] + '-hander.'}</span></p>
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
                <p class="cg-key">Speed around the lap, corner numbers below. Shaded parts are braking. This is {esc(pole['driver'])}&rsquo;s pole lap from {pole['year']}, {clock(pole['time'])}, drawn from <a href="https://openf1.org" target="_blank" rel="noopener">OpenF1</a> car data.{cfg.get('key_note', '')}</p>
            </div>
        </section>

        <section class="cg-s" aria-labelledby="cgFacts">
            <h2 id="cgFacts">The circuit in numbers</h2>
            <dl class="cg-facts">{facts}</dl>
            <p class="cg-p">{cfg['shorter']}</p>
        </section>

        <section class="cg-s" aria-labelledby="cgWeek">
            <h2 id="cgWeek">{cfg['gp']} 2027: when to watch</h2>
            <p class="cg-p">{cfg['week']}</p>
            <div class="cg-scroll"><table class="cg-table cg-week">
                <thead><tr><th scope="col">Session</th><th scope="col" class="cg-you" hidden>Your time</th><th scope="col">At the track</th></tr></thead>
                <tbody>{sessions}</tbody>
            </table></div>
            <p class="cg-p" id="cgZone" hidden></p>
            <p class="cg-p">{cfg['week_after']}</p>
        </section>

        <section class="cg-s" aria-labelledby="cgPass">
            <h2 id="cgPass">Where the race is won and lost</h2>
            <ul class="cg-pass">{passing}</ul>
        </section>

        <section class="cg-s" aria-labelledby="cgGrid">
            <h2 id="cgGrid">{cfg['grid_h']}</h2>
            <p class="cg-p">{cfg['grid_p'].format(**fill)}</p>
            <dl class="cg-grid">{gridrows}</dl>
        </section>

        <section class="cg-s" aria-labelledby="cgPole">
            <h2 id="cgPole">{cfg['pole_h']}</h2>
            <p class="cg-p">{cfg['pole_p'].format(**fill)}</p>
            <div class="cg-axis" aria-hidden="true"><span>Faster</span><span>Slower</span></div>
            <ol class="cg-poles">{poles}</ol>
        </section>

        <section class="cg-s" aria-labelledby="cgHist">
            <h2 id="cgHist">The story so far</h2>
            <dl class="cg-hist">{hist}</dl>
        </section>

        <section class="cg-s" aria-labelledby="cgWin">
            <h2 id="cgWin">{cfg['win_h']}</h2>
            <div class="cg-scroll"><table class="cg-table cg-wins">
                <thead><tr><th scope="col">Year</th><th scope="col">Winner</th><th scope="col">Team</th><th scope="col">Started</th><th scope="col">Fastest in qualifying</th></tr></thead>
                <tbody>{table}</tbody>
            </table></div>
            <p class="cg-p">More circuit guides: {more}. Know your circuits? Try today&rsquo;s <a href="f1-quiz.html">F1 quiz</a>, or see the full <a href="calendar.html">2027 calendar</a>.</p>
        </section>
    </div>
    <script type="application/json" id="cgData">{json.dumps(payload, ensure_ascii=False, separators=(',', ':'))}</script>
</main>'''

    # ---------------------------------------------------------------- page shell
    url = f'https://f1wownews.com/{cfg["slug"]}.html'
    TITLE, DESC = cfg['title'], cfg['desc']
    assert len(TITLE) <= 60 and 140 <= len(DESC) <= 160, (len(TITLE), len(DESC))
    quiz, cal = shell
    head = quiz[:quiz.index('    <style>')]
    old_t = re.search(r'<title>(.*?) - F1wow News</title>', head).group(1)
    old_d = re.search(r'<meta name="description" content="(.*?)">', head).group(1)
    old_alt = re.search(r'og:image:alt" content="(.*?)"', head).group(1)
    head = head.replace('https://f1wownews.com/f1-quiz.html', url).replace('og-f1-quiz-wheel.jpg', f'og-{cfg["slug"]}.jpg')
    head = head.replace(old_t, TITLE).replace(old_d, DESC).replace(old_alt, f'Map of the {cfg["name"]} coloured by speed')
    head = re.sub(r'\s*<script type="application/ld\+json">.*?</script>', '', head, flags=re.S)
    ld = {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': i + 1, 'name': a, 'item': b} for i, (a, b) in enumerate(
            [('Home', 'https://f1wownews.com/'), ('Calendar', 'https://f1wownews.com/calendar.html'), (cfg['name'], url)])]}
    head += f'    <link rel="stylesheet" href="circuit.css?v={VERSION}">\n    <script type="application/ld+json">{json.dumps(ld)}</script>\n</head>\n'
    assert 'f1-quiz' not in head, 'leftover quiz text in head'
    foot = cal[cal.index('</main>') + 7:]
    ver = re.search(r'script\.js\?v=\w+', cal).group(0)
    out = head + cal[cal.index('<body'):cal.index('<main')] + main + foot[:foot.index('</footer>') + 9]
    out += f'\n\n    <script src="{ver}"></script>\n    <script src="js/circuit.js?v={VERSION}" defer></script>\n</body>\n</html>\n'
    open(f'{ROOT}{cfg["slug"]}.html', 'w', encoding='utf-8', newline='\n').write(out)
    print(f'{cfg["slug"]}.html {len(out) // 1024} KB, map {W:.0f} x {H:.0f}, {len(rows)} races, {on_pole} won from pole')


if '--fetch' in sys.argv:
    for page in PAGES:
        fetch(page)
SHELL = [open(ROOT + f, encoding='utf-8', newline='').read().replace('\r\n', '\n') for f in ('f1-quiz.html', 'calendar.html')]
for page in PAGES:
    build(page, SHELL)
