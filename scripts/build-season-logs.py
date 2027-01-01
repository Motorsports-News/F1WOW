"""build-season-logs.py — the season log table on every driver-*.html, from the official results
mirror (data/api, built by build-api-snapshot.py). Retirements follow the race status, so a classified
retirement reads "Retired (classified P16)". Points = Grand Prix + sprint. Run after `npm run compare-data`."""
import collections
import glob
import json
import re
import sys

sys.stdout.reconfigure(encoding='utf-8')
from season import RESULTS_YEAR as YEAR, ROOT  # noqa: E402
races = json.load(open(f'{ROOT}data/api/{YEAR}/results.json', encoding='utf-8'))['MRData']['RaceTable']['Races']
sprints = json.load(open(f'{ROOT}data/api/{YEAR}/sprint.json', encoding='utf-8'))['MRData']['RaceTable']['Races']
stand = json.load(open(f'{ROOT}data/api/{YEAR}/driverstandings.json', encoding='utf-8'))['MRData']['StandingsTable']['StandingsLists'][0]['DriverStandings']
last_round = max(int(r['round']) for r in races)
OFFICIAL = {x['Driver']['driverId']: float(x['points']) for x in stand}
FINISHED = re.compile(r'^(Finished|Lapped|\+\d+ Laps?)$')
LOC = lambda r: 'Sepang' if r['Circuit']['Location']['locality'] == 'Kuala Lumpur' else r['Circuit']['Location']['locality']
spr = collections.defaultdict(float)
for r in sprints:
    for e in r['SprintResults']:
        spr[(int(r['round']), e['Driver']['driverId'])] += float(e['points'])


def label_year(text):
    """Season in the log heading and the table label of a profile page."""
    text = re.sub(r'(<h2 class="profile-subhead"><span data-log-season>)\d{4}', rf'\g<1>{YEAR}', text)
    return re.sub(r'\d{4}( season (?:results|points log)">)', rf'{YEAR}\1', text)


def is_finish(e):
    return e['positionText'].isdigit() and FINISHED.match(e['status'])


def cell(e):
    """Same labels as the live renderer in script.js (initProfileSeasonLog)."""
    if is_finish(e):
        return 'P' + e['positionText']
    if e['status'] in ('Did not start', 'Withdrew'):
        return '<abbr title="Did not start">DNS</abbr>'
    if e['status'] == 'Disqualified':
        return '<abbr title="Disqualified">DSQ</abbr>'
    return f'<abbr title="{e["status"]}">DNF</abbr>' + (f' (P{e["positionText"]})' if e['positionText'].isdigit() else '')



# ---------------------------------------------------------------- points-per-round bar charts (static SVG, native hover titles)
TEAMCOL = dict(re.findall(r'href="team-([a-z_]+)\.html" class="roster-card" style="--team:(#[0-9A-Fa-f]{6})"', open(ROOT + 'teams.html', encoding='utf-8').read()))


def lighten(h, p):
    r, g, b = (int(h[i:i + 2], 16) for i in (1, 3, 5))
    return '#%02x%02x%02x' % tuple(int(c + (255 - c) * p) for c in (r, g, b))


def bars_svg(rounds, aria):
    """rounds: [(round, place, tooltip, [(points, colour), ...])] -> inline SVG; one stacked bar per round."""
    W, H, L, R, T, B = 720, 170, 8, 8, 16, 26
    slot = (W - L - R) / len(rounds)
    top = max(sum(p for p, _ in st) for _, _, _, st in rounds) or 1
    ymax = int(-(-top // 5) * 5)
    y = lambda v: T + (H - T - B) * (1 - v / ymax)
    out = [f'<line x1="{L}" x2="{W - R}" y1="{y(0):.1f}" y2="{y(0):.1f}" stroke="rgba(255,255,255,.22)"/>',
           f'<line x1="{L}" x2="{W - R}" y1="{y(ymax / 2):.1f}" y2="{y(ymax / 2):.1f}" stroke="rgba(255,255,255,.07)"/>']
    for i, (rd, place, tip, stack) in enumerate(rounds):
        x = L + i * slot + slot * 0.19
        w = slot * 0.62
        total = sum(p for p, _ in stack)
        g = [f'<title>{tip}</title>']
        base = 0.0
        for pts, col in stack:
            if pts > 0:
                g.append(f'<rect x="{x:.1f}" y="{y(base + pts):.1f}" width="{w:.1f}" height="{y(base) - y(base + pts):.1f}" fill="{col}"/>')
                base += pts
        if total == 0:
            g.append(f'<rect x="{x:.1f}" y="{y(0) - 2:.1f}" width="{w:.1f}" height="2" fill="rgba(255,255,255,.28)"/>')
        else:
            g.append(f'<text x="{x + w / 2:.1f}" y="{y(total) - 4:.1f}" text-anchor="middle" font-size="10" fill="rgba(255,255,255,.8)">{total:g}</text>')
        g.append(f'<text x="{x + w / 2:.1f}" y="{H - 9}" text-anchor="middle" font-size="10" fill="rgba(255,255,255,.5)">{rd}</text>')
        g.append(f'<rect x="{L + i * slot:.1f}" y="{T}" width="{slot:.1f}" height="{H - T - B + 20}" fill="transparent"/>')
        out.append('<g>' + ''.join(g) + '</g>')
    return (f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="{aria}" style="min-width:560px;width:100%;height:auto;display:block">'
            + ''.join(out) + '</svg>')


def put_chart(page_text, table_label, svg, caption, through):
    fig = (f'<figure class="log-bars" data-through="{through}" style="margin:6px 0 22px;overflow-x:auto">{svg}'
           f'<figcaption class="chart-note">{caption}</figcaption></figure>\n            ')
    page_text = re.sub(r'<figure class="log-bars".*?</figure>\s*', '', page_text, flags=re.S)
    pat = re.compile(r'(<div class="standings-container season-log-scroll">\s*<table[^>]*' + re.escape(table_label) + ')')
    assert pat.search(page_text), table_label
    return pat.sub(lambda m: fig + m.group(1), page_text, count=1)


cstand = json.load(open(f'{ROOT}data/api/{YEAR}/constructorstandings.json', encoding='utf-8'))['MRData']['StandingsTable']['StandingsLists'][0]['ConstructorStandings']
COFFICIAL = {x['Constructor']['constructorId']: float(x['points']) for x in cstand}
nt = 0
for page in sorted(glob.glob(ROOT + 'team-*.html')):
    tid = page.split('team-', 1)[1][:-5]
    s = open(page, encoding='utf-8').read()
    m = re.search(r'(season points log">.*?<tbody>\n).*?(\n\s*</tbody>)', s, flags=re.S)
    if not m:
        continue
    rows, total = [], 0.0
    for r in races:
        cars = [x for x in r['Results'] if x['Constructor']['constructorId'] == tid]
        if not cars:
            continue
        pts = sum(float(x['points']) + spr[(int(r['round']), x['Driver']['driverId'])] for x in cars)
        total += pts
        fin = [int(x['positionText']) for x in cars if is_finish(x)]
        best = 'P%d' % min(fin) if fin else ('DNS' if all(x['status'] in ('Did not start', 'Withdrew') for x in cars) else 'DNF')
        rows.append(f'<tr class="standings-row"><td>{r["round"]}</td><td>{LOC(r)}</td><td>{best}</td><td>{pts:g}</td></tr>')
    if not rows:      # not racing this season: the page keeps its last log
        continue
    if abs(total - COFFICIAL.get(tid, 0)) > 0.01:
        raise SystemExit(f'{tid}: team log adds up to {total:g}, official {COFFICIAL.get(tid)} - not written')
    s = label_year(s.replace(m.group(0), m.group(1) + '\n'.join(rows) + m.group(2), 1))
    # chart: one stacked bar per round, one segment per driver who raced for the team (team colour, lighter shades for further drivers)
    order, rr = [], []
    for r in races:
        for x in r['Results']:
            if x['Constructor']['constructorId'] == tid and x['Driver']['driverId'] not in order:
                order.append(x['Driver']['driverId'])
    shade = {d: lighten(TEAMCOL[tid], [0, 0.45, 0.7, 0.85][min(i, 3)]) for i, d in enumerate(order)}
    surname = {}
    for r in races:
        for x in r['Results']:
            surname[x['Driver']['driverId']] = x['Driver']['familyName']
    for r in races:
        cars = [x for x in r['Results'] if x['Constructor']['constructorId'] == tid]
        if not cars:
            continue
        stack = [(float(x['points']) + spr[(int(r['round']), x['Driver']['driverId'])], shade[x['Driver']['driverId']]) for x in cars]
        tip = f"R{r['round']} {LOC(r)}: " + ' + '.join(f"{surname[x['Driver']['driverId']]} {st[0]:g}" for x, st in zip(cars, stack)) + f" = {sum(p for p, _ in stack):g}"
        rr.append((r['round'], LOC(r), tip, stack))
    legend = ' &middot; '.join(f'<i style="display:inline-block;width:10px;height:10px;background:{shade[d]};margin:0 6px 0 1px"></i>{surname[d]}' for d in order)
    s = put_chart(s, 'season points log', bars_svg(rr, f'Points scored by {tid.replace("_", " ")} in each round of {YEAR}'),
                  f'Team points per round (sprint points included), by driver: {legend}. Hover a bar for the split.', last_round)
    open(page, 'w', encoding='utf-8', newline='').write(s)
    nt += 1
    print(f'  {tid:16} {len(rows):2} races, {total:g} pts = official')
print(nt, 'team logs written')


n = 0
for page in sorted(glob.glob(ROOT + 'driver-*.html')):
    did = page.split('driver-', 1)[1][:-5]
    s = open(page, encoding='utf-8').read()
    m = re.search(r'(\d{4} season results">.*?<tbody>\n).*?(\n\s*</tbody>)', s, flags=re.S)
    if not m:
        continue
    rows, total = [], 0.0
    for r in races:
        e = next((x for x in r['Results'] if x['Driver']['driverId'] == did), None)
        if not e:
            continue
        pts = float(e['points']) + spr[(int(r['round']), did)]
        total += pts
        rows.append(f'<tr class="standings-row"><td>{r["round"]}</td><td>{LOC(r)}</td><td>{cell(e)}</td><td>{pts:g}</td></tr>')
    if not rows:
        continue
    if abs(total - OFFICIAL.get(did, 0)) > 0.01:
        raise SystemExit(f'{did}: season log adds up to {total:g}, official standings say {OFFICIAL.get(did)} — not written')
    s = label_year(s.replace(m.group(0), m.group(1) + '\n'.join(rows) + m.group(2), 1))
    rr = []
    for r in races:
        e = next((x for x in r['Results'] if x['Driver']['driverId'] == did), None)
        if not e:
            continue
        pts = float(e['points']) + spr[(int(r['round']), did)]
        label = re.sub(r'<[^>]+>', '', cell(e))
        rr.append((r['round'], LOC(r), f"R{r['round']} {LOC(r)}: {label}, {pts:g} pts", [(pts, TEAMCOL.get(e['Constructor']['constructorId'], '#8a8a95'))]))
    s = put_chart(s, f'{YEAR} season results', bars_svg(rr, f'Points scored in each round of {YEAR}'),
                  'Points scored per round, sprint points included. Hover a bar for the result.', last_round)
    open(page, 'w', encoding='utf-8', newline='').write(s)
    n += 1
    print(f'  {did:16} {len(rows):2} races, {total:g} pts = official')
print(n, 'season logs written; every one adds up to the official points total')
