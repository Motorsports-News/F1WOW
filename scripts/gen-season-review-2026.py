"""2026 season review article, built entirely from the official data mirror in data/api/2026 (verified, see build-api-snapshot.py).
Every number in the prose is computed here and interpolated; the asserts pin the headline facts.
Also writes scripts/scratch-audit/season-review-facts.json (every figure used) for scripts/verify-season-review.py.
Run:  python scripts/gen-season-review-2026.py      (then gen-lead-visuals, npm run publish)"""
import collections
import html
import json
import sys

sys.path.insert(0, 'E:/Insta/scripts')
import article_kit as K  # noqa: E402

SLUG = 'f1-2026-season-review-antonelli-title-in-numbers.html'
TEAM_COL = {'Mercedes': '#27F4D2', 'Red Bull': '#5B8FE0', 'McLaren': '#FF8700', 'Ferrari': '#E8002D'}
DRV_COL = {'ANT': '#27F4D2', 'VER': '#5B8FE0', 'NOR': '#FF8700', 'HAM': '#E8002D'}
TEAM_NAME = {'RB F1 Team': 'Racing Bulls', 'Alpine F1 Team': 'Alpine', 'Haas F1 Team': 'Haas', 'Cadillac F1 Team': 'Cadillac'}
tn = lambda t: TEAM_NAME.get(t, t)  # noqa: E731
FACTS = {}


def load(name):
    return json.load(open(f'E:/Insta/data/api/2026/{name}.json', encoding='utf-8'))['MRData']


RACES = load('results')['RaceTable']['Races']
QUALI = load('qualifying')['RaceTable']['Races']
SPRINTS = {int(s['round']): s for s in load('sprint')['RaceTable']['Races']}
assert len(RACES) == 23 and len(QUALI) == 23 and sorted(SPRINTS) == [2, 4, 5, 9, 12, 17]

# ---- base aggregation --------------------------------------------------------------------------------
pts, cpts = collections.Counter(), collections.Counter()
hist_d, hist_c = [], []
names, full_names, teams_of = {}, {}, collections.defaultdict(list)
winners, pole_of = [], {}
for r in RACES:
    rd = int(r['round'])
    for e in r['Results']:
        c = e['Driver']['code']
        names[c] = e['Driver']['familyName']
        full_names[c] = e['Driver']['givenName'] + ' ' + e['Driver']['familyName']
        t = e['Constructor']['name']
        if t not in teams_of[c]:
            teams_of[c].append(t)
        pts[c] += float(e['points'])
        cpts[t] += float(e['points'])
    if rd in SPRINTS:
        for e in SPRINTS[rd]['SprintResults']:
            pts[e['Driver']['code']] += float(e['points'])
            cpts[e['Constructor']['name']] += float(e['points'])
    hist_d.append(dict(pts))
    hist_c.append(dict(cpts))
    w = r['Results'][0]
    assert w['position'] == '1'
    short = {16: 'Sepang', 18: 'USA', 19: 'Mexico City', 22: 'Qatar'}.get(rd) or r['raceName'].replace(' Grand Prix', '')
    winners.append((rd, short, w['Driver']['code'], w['Constructor']['name']))
    pole_of[rd] = next(e['Driver']['code'] for e in r['Results'] if e['grid'] == '1')  # official pole = P1 starter

ds = load('driverstandings')['StandingsTable']['StandingsLists'][0]['DriverStandings']
for s in ds:
    assert float(s['points']) == pts[s['Driver']['code']], s['Driver']['code']
    assert int(s['wins']) == sum(1 for _, _, c, _ in winners if c == s['Driver']['code'])
cs = load('constructorstandings')['StandingsTable']['StandingsLists'][0]['ConstructorStandings']
for s in cs:
    assert float(s['points']) == cpts[s['Constructor']['name']], s['Constructor']['name']
    assert int(s['wins']) == sum(1 for _, _, _, t in winners if t == s['Constructor']['name'])
order_d = [s['Driver']['code'] for s in ds]
order_c = [s['Constructor']['name'] for s in cs]

wins = collections.Counter(c for _, _, c, _ in winners)
team_wins = collections.Counter(t for _, _, _, t in winners)
poles = collections.Counter(pole_of.values())
podiums = collections.Counter(e['Driver']['code'] for r in RACES for e in r['Results'] if e['position'] in ('1', '2', '3'))
team_pod = collections.Counter(e['Constructor']['name'] for r in RACES for e in r['Results'] if e['position'] in ('1', '2', '3'))
is_ret = lambda e: e['status'] == 'Retired' or e['positionText'] == 'R'  # noqa: E731  classified retirees (status Retired) AND unclassified (positionText R, status can say Lapped)
retire = collections.Counter(e['Constructor']['name'] for r in RACES for e in r['Results'] if is_ret(e))
dns = [(int(r['round']), e['Driver']['code']) for r in RACES for e in r['Results'] if e['status'] == 'Did not start']
fastest = collections.Counter(e['Driver']['code'] for r in RACES for e in r['Results'] if e.get('FastestLap', {}).get('rank') == '1')
assert sum(fastest.values()) == 23 and sum(poles.values()) == 23 and sum(wins.values()) == 23 and sum(team_pod.values()) == 69
assert pts['ANT'] == 442 and wins['ANT'] == 10 and poles['ANT'] == 7 and podiums['ANT'] == 18
assert pts['VER'] == 341 and wins['VER'] == 5 and len(wins) == 6 and len(poles) == 7
assert dict(team_wins) == {'Mercedes': 13, 'Red Bull': 5, 'McLaren': 3, 'Ferrari': 2}
assert sorted(dns) == [(1, 'HUL'), (1, 'PIA'), (2, 'ALB'), (2, 'BOR'), (2, 'NOR'), (2, 'PIA'), (5, 'LIN'), (20, 'BOT'), (21, 'ALB')]
assert retire['Aston Martin'] > retire['Cadillac F1 Team'] > 0
assert retire['Mercedes'] == retire['McLaren'] == retire['Ferrari'] == min(retire.values()) and len(retire) == 11 and sorted(retire.values())[-3:] == [10, 17, 24]

lead_gap, clinch = {}, None
for i, h in enumerate(hist_d):
    rd = i + 1
    top = sorted(h.values(), reverse=True)
    lead_gap[rd] = top[0] - top[1]
    left = sum(25 + (8 if k in SPRINTS else 0) for k in range(rd + 1, 24))
    if clinch is None and lead_gap[rd] > left:
        clinch = rd
assert clinch == 19 and max(lead_gap.values()) == lead_gap[18] == 123
leader_after = {i + 1: max(h, key=h.get) for i, h in enumerate(hist_d)}
assert leader_after[1] == leader_after[2] == 'RUS' and all(leader_after[k] == 'ANT' for k in range(3, 24))

base_d, end_d, base_c, end_c = hist_d[14], hist_d[-1], hist_c[14], hist_c[-1]
late_d = sorted(((c, end_d[c] - base_d.get(c, 0)) for c in end_d), key=lambda x: -x[1])
late_c = dict((t, end_c[t] - base_c.get(t, 0)) for t in end_c)
early_team_win = collections.Counter(t for rd, _, _, t in winners if rd <= 15)
late_team_win = collections.Counter(t for rd, _, _, t in winners if rd > 15)
assert early_team_win == {'Mercedes': 11, 'Ferrari': 2, 'McLaren': 2} and late_team_win == {'Red Bull': 5, 'Mercedes': 2, 'McLaren': 1}
assert [rd for rd, _, c, _ in winners if c == 'VER'] == [16, 17, 19, 21, 23]
win_of = {rd: c for rd, _, c, _ in winners}
mcl_win_gps = [GPN for rd, GPN, c, t in winners if t == 'McLaren']
ferrari_winners = {(c, GPN) for rd, GPN, c, t in winners if t == 'Ferrari'}
assert mcl_win_gps == ['Hungarian', 'Dutch', 'Brazilian'] and ferrari_winners == {('HAM', 'Barcelona'), ('LEC', 'British')}

# ---- extra stats ------------------------------------------------------------------------------------
from_pole = [rd for rd in win_of if pole_of[rd] == win_of[rd]]
ant_from_pole = [rd for rd in from_pole if win_of[rd] == 'ANT']
sprint_rows = [(rd, SPRINTS[rd]['raceName'].replace(' Grand Prix', ''), SPRINTS[rd]['SprintResults'][0]['Driver']['code'], win_of[rd]) for rd in sorted(SPRINTS)]
sprint_wins = collections.Counter(c for _, _, c, _ in sprint_rows)
assert dict(sprint_wins) == {'RUS': 3, 'NOR': 1, 'ANT': 1, 'VER': 1}
double_wins = [(rd, n) for rd, n, sw, gw in sprint_rows if sw == gw]
assert double_wins == [(17, 'Singapore')]

margins = sorted((float(r['Results'][1]['Time']['time'].lstrip('+')), int(r['round']), r['Results'][1]['Driver']['code']) for r in RACES)
tight, widest = margins[:4], margins[-1]

gains = sorted(((int(e['grid']) - int(e['position']), int(r['round']), e['Driver']['code'], int(e['grid']), int(e['position']))
                for r in RACES for e in r['Results'] if e['status'] in ('Finished', 'Lapped') and int(e['grid']) >= 1),
               key=lambda x: (-x[0], x[1]))
cut = gains[7][0]
top_gains = [g for g in gains if g[0] >= cut]


def duel(a, b):
    qa = qb = ra = rb = nq = nr = 0
    for r, q in zip(RACES, QUALI):
        qm = {e['Driver']['code']: e for e in q['QualifyingResults']}
        rm = {e['Driver']['code']: e for e in r['Results']}
        if a in qm and b in qm and rm[a]['Constructor']['name'] == rm[b]['Constructor']['name']:
            nq += 1
            if int(qm[a]['position']) < int(qm[b]['position']):
                qa += 1
            else:
                qb += 1
        if a in rm and b in rm and rm[a]['Constructor']['name'] == rm[b]['Constructor']['name']:
            nr += 1
            # site rule (js/compare.js): compare classified positions (unclassified retirements and non-starts count as 99); if neither is classified nobody scores
            fa = int(rm[a]['position']) if rm[a]['positionText'].isdigit() else None
            fb = int(rm[b]['position']) if rm[b]['positionText'].isdigit() else None
            if fa or fb:
                if (fa or 99) < (fb or 99):
                    ra += 1
                else:
                    rb += 1
    return dict(a=a, b=b, qa=qa, qb=qb, nq=nq, ra=ra, rb=rb, nr=nr)


duels = [duel('ANT', 'RUS'), duel('VER', 'HAD'), duel('NOR', 'PIA'), duel('HAM', 'LEC')]
D = {(d['a'], d['b']): d for d in duels}
assert D[('ANT', 'RUS')]['qa'] == 13

scorers = sum(1 for c in order_d if pts[c] > 0)
FACTS.update(dict(points=dict(pts), wins=dict(wins), poles=dict(poles), podiums=dict(podiums), team_points=dict(cpts), team_wins=dict(team_wins),
                  team_podiums=dict(team_pod), retire_team=dict(retire), fastest=dict(fastest), clinch=clinch, lead_gap=lead_gap,
                  late_d=dict(late_d), pole_of=[pole_of[i] for i in range(1, 24)], all_margins=margins, late_c=late_c, from_pole=from_pole, ant_from_pole=ant_from_pole, sprint_rows=sprint_rows, tight=tight,
                  widest=widest, top_gains=top_gains, duels=duels, dns=dns, order_d=order_d, order_c=order_c, scorers=scorers,
                  n_drivers=len(order_d), retire_total=sum(retire.values())))
json.dump(FACTS, open('E:/Insta/scripts/scratch-audit/season-review-facts.json', 'w', encoding='utf-8'), indent=1, default=str)

# ---- tables / charts -------------------------------------------------------------------------------
GP = lambda rd: winners[rd - 1][1]  # noqa: E731


def team_dot(t):
    return f'<i class="tdot" style="background:{TEAM_COL.get(t, "#8a8a95")}"></i>'


def drv_table():
    rows = ''
    for i, c in enumerate(order_d, 1):
        tm = ', '.join(tn(t) for t in teams_of[c])
        rows += (f'<tr><td class="rk">{i}</td><td>{team_dot(teams_of[c][-1])}{html.escape(full_names[c])}<span class="tm-sub">{html.escape(tm)}</span></td><td class="tm">{html.escape(tm)}</td>'
                 f'<td class="n">{pts[c]:g}</td><td class="n">{wins.get(c, 0)}</td><td class="n">{podiums.get(c, 0)}</td><td class="n">{poles.get(c, 0)}</td></tr>')
    return f'''                    <div class="table-wrap"><table class="stand-table" id="driverTable">
                        <caption class="sr-only">Final 2026 drivers&rsquo; standings with wins, podiums and poles</caption>
                        <thead><tr><th scope="col">Pos</th><th scope="col">Driver</th><th scope="col" class="tmh">Team</th><th scope="col" class="n">Pts</th><th scope="col" class="n">Wins</th><th scope="col" class="n">Podiums</th><th scope="col" class="n">Poles</th></tr></thead>
                        <tbody>{rows}</tbody>
                    </table></div>
'''


def con_table():
    rows = ''
    for i, t in enumerate(order_c, 1):
        rows += (f'<tr><td class="rk">{i}</td><td>{team_dot(t)}{html.escape(tn(t))}</td><td class="n">{cpts[t]:g}</td><td class="n">{team_wins.get(t, 0)}</td>'
                 f'<td class="n">{team_pod.get(t, 0)}</td><td class="n">{retire.get(t, 0)}</td></tr>')
    return f'''                    <div class="table-wrap"><table class="stand-table" id="teamTable">
                        <caption class="sr-only">Final 2026 constructors&rsquo; standings</caption>
                        <thead><tr><th scope="col">Pos</th><th scope="col">Team</th><th scope="col" class="n">Pts</th><th scope="col" class="n">Wins</th><th scope="col" class="n">Podiums</th><th scope="col" class="n">Retirements</th></tr></thead>
                        <tbody>{rows}</tbody>
                    </table></div>
'''


def sprint_table():
    rows = ''.join(f'<tr><td class="rk">R{rd}</td><td>{html.escape(n)}</td><td>{html.escape(names[sw])}</td><td>{html.escape(names[gw])}</td></tr>' for rd, n, sw, gw in sprint_rows)
    return f'''                    <div class="table-wrap"><table class="stand-table" id="sprintTable">
                        <caption class="sr-only">Sprint winners and Grand Prix winners at the six sprint weekends</caption>
                        <thead><tr><th scope="col">Round</th><th scope="col">Grand Prix</th><th scope="col">Sprint winner</th><th scope="col">Race winner</th></tr></thead>
                        <tbody>{rows}</tbody>
                    </table></div>
'''


STAND_CSS = '''
.stand-table{width:100%;border-collapse:collapse;font-size:.92rem}
.stand-table th{font-weight:600;text-align:left;color:rgba(255,255,255,.6);font-size:.78rem;letter-spacing:.04em;text-transform:uppercase;padding:8px 10px;border-bottom:1px solid rgba(255,255,255,.16)}
.stand-table td{padding:8px 10px;border-bottom:1px solid rgba(255,255,255,.07);color:rgba(255,255,255,.88)}
.stand-table .n{text-align:right;font-variant-numeric:tabular-nums}
.stand-table th.n{text-align:right}
.stand-table .rk{width:2.6em;color:rgba(255,255,255,.55);font-variant-numeric:tabular-nums}
.stand-table .tm{color:rgba(255,255,255,.68)}
.stand-table .tdot{display:inline-block;width:10px;height:10px;border-radius:50%;margin-right:8px;vertical-align:baseline}
.stand-table tbody tr:first-child td{color:#fff;font-weight:600}
.stand-table .tm-sub{display:none}
.stand-table tbody tr:nth-child(-n+3) .rk{color:#27F4D2;font-weight:700}
@media (max-width:600px){.stand-table{font-size:.84rem}.stand-table th,.stand-table td{padding:7px 6px}.stand-table .tm,.stand-table th.tmh{display:none}.stand-table .tm-sub{display:block;font-size:.8rem;color:rgba(255,255,255,.6);margin:1px 0 0 18px}}
'''
WIN_CSS = '''
.winstrip{list-style:none;margin:20px 0 6px;padding:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(74px,1fr));gap:8px}
.winstrip li{background:#14141a;border:1px solid rgba(255,255,255,.08);border-bottom:4px solid var(--team);padding:8px 8px 7px;display:flex;flex-direction:column;gap:2px;min-width:0}
.winstrip .wr{font-size:.78rem;color:rgba(255,255,255,.55);letter-spacing:.04em}
.winstrip b{font-family:'Barlow Condensed',sans-serif;font-size:1.45rem;line-height:1;color:#fff}
.winstrip .wn{font-size:.78rem;color:rgba(255,255,255,.62);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
'''

tiles = ''.join(f'<li style="--team:{TEAM_COL.get(t, "#888")}"><span class="wr">R{rd}</span><b>{c}</b><span class="wn">{html.escape(n)}</span></li>' for rd, n, c, t in winners)
win_strip = f'''                    <ol class="winstrip" id="winStrip" role="list" aria-label="Winner of each of the 23 rounds of 2026: Mercedes 13, Red Bull 5, McLaren 3, Ferrari 2">{tiles}</ol>
                    <p class="chart-note">Bar colour = winning team: <span style="color:{TEAM_COL['Mercedes']}">Mercedes</span>, <span style="color:{TEAM_COL['Red Bull']}">Red Bull</span>, <span style="color:{TEAM_COL['McLaren']}">McLaren</span>, <span style="color:#FF5A69">Ferrari</span>.</p>
'''
labels = [f'R{i}' for i in range(1, 24)]
series = [(names[c], DRV_COL[c], [h.get(c, 0) for h in hist_d]) for c in ('ANT', 'VER', 'NOR', 'HAM')]
PTS_DATA = dict(labels=labels, names=[w[1] for w in winners], win=[names[w[2]] for w in winners],
                series=[dict(n=nm, c=col, v=[int(v) for v in vals]) for nm, col, vals in series])
progress = K.line_chart(series, labels, 450, 50, 'Cumulative championship points after each of the 23 rounds of the 2026 season for Antonelli, Verstappen, Norris and Hamilton',
                        annotate=(clinch - 1, f'Title clinched, R{clinch}'), label_every=4, xtitle='Round, 2026 season', ytitle='Championship points')
progress = progress.replace('<figure class="duel">', '<figure class="duel" id="ptsChart" tabindex="0" aria-describedby="ptsHint">')
assert 'id="ptsChart"' in progress
_code = {names[c]: c for c in names}
for _s in PTS_DATA['series']:   # the tooltip repeats the chart numbers: they must equal the official totals
    assert _s['v'][-1] == pts[_code[_s['n']]]
late_chart = K.bar_list([(names[c], v, f'{v:g}', tn(teams_of[c][-1]), c == 'VER') for c, v in late_d[:6]],
                        'Points scored by each driver over rounds 16 to 23', 'lateBars',
                        'Points scored in rounds 16&ndash;23 (Sepang to Abu Dhabi), sprint points included.')
pole_chart = K.bar_list([(names[c], n, str(n), tn(teams_of[c][-1]), c == 'ANT') for c, n in poles.most_common()],
                        'Pole positions by driver, 2026', 'poleBars', 'Official poles: the driver who actually started from the front of the grid.')
ret_chart = K.bar_list([(tn(t), n, str(n), '', n == min(retire.values())) for t, n in retire.most_common()],
                       'Race retirements by team across 23 Grands Prix', 'retBars',
                       'A retirement is a race a driver started and did not finish under the flag, including drivers who were still classified (a retirement in the official classification). Did-not-starts are not counted.')
gain_rows = [(names[c], g, f'+{g}', f'{GP(rd)} &middot; P{gr} to P{fi}', k == 0) for k, (g, rd, c, gr, fi) in enumerate(top_gains)]
gain_chart = K.bar_list(gain_rows, 'Biggest grid-to-flag gains of the 2026 season', 'gainBars',
                        'Places gained from the official grid slot to the flag. Only drivers who finished (including lapped finishers) count; pit-lane starts and retirements are excluded.')

# ---- prose helpers -----------------------------------------------------------------------------------
rd_ant = hist_d[clinch - 1]
assert sorted(rd_ant.items(), key=lambda x: -x[1])[1][0] == 'VER'
left_at_clinch = sum(25 + (8 if k in SPRINTS else 0) for k in range(clinch + 1, 24))
ver_late, ant_late = dict(late_d)['VER'], dict(late_d)['ANT']
tight_txt = ', '.join(f'{GP(rd)} ({m:.3f} s over {names[c]})' for m, rd, c in tight)
wide_m, wide_rd, wide_c = widest
_n = [n for _, n, _, _ in sprint_rows]
sprint_gps = ', '.join(_n[:-1]) + ' and ' + _n[-1]
top6_min = min(pts[c] for c in order_d[:6])
a_r, v_h, n_p, h_l = D[('ANT', 'RUS')], D[('VER', 'HAD')], D[('NOR', 'PIA')], D[('HAM', 'LEC')]


def duel_line(d, a_name, b_name):
    return (f'{a_name} finished {pts[d["a"]]:g} points to {b_name}&rsquo;s {pts[d["b"]]:g}; '
            f'{a_name} qualified ahead {d["qa"]} times to {d["qb"]} and finished ahead {d["ra"]} times to {d["rb"]} '
            f'(races with both on the grid for the same team, by classified result).')


TIP_CSS = '''
#ptsChart{position:relative;outline-offset:4px}
#ptsChart:focus-visible{outline:2px solid #27F4D2}
#ptsChart text{font-size:12px}
.only-m{display:none}
@media (max-width:600px){.only-m{display:inline}}
@media (max-width:600px){#ptsChart{overflow-x:auto}#ptsChart svg{min-width:720px}}
.pt-tip{position:absolute;top:6px;left:0;background:#0e0e12;border:1px solid rgba(255,255,255,.2);padding:8px 11px;font-size:.8rem;line-height:1.35;display:flex;flex-direction:column;gap:2px;pointer-events:none;z-index:3;min-width:150px}
.pt-tip[hidden]{display:none}
.pt-tip b{color:#fff;font-weight:600;margin-bottom:2px}
.pt-guide{stroke:rgba(255,255,255,.5);stroke-width:1;stroke-dasharray:3 3}
'''
PTS_JS = '''
(function () {
    var fig = document.getElementById('ptsChart'); if (!fig) return;
    var D = __DATA__, svg = fig.querySelector('svg'), geom = svg.dataset.geom.split(',').map(Number), W = geom[0], L = geom[1], R = geom[2], n = D.labels.length, cur = n - 1;
    var tip = document.createElement('div'); tip.className = 'pt-tip'; tip.hidden = true; fig.appendChild(tip);
    var g = document.createElementNS('http://www.w3.org/2000/svg', 'line'); g.setAttribute('class', 'pt-guide'); g.setAttribute('y1', geom[3]); g.setAttribute('y2', geom[4]); g.style.display = 'none'; svg.appendChild(g);
    function hide() { tip.hidden = true; g.style.display = 'none'; }
    function show(i) {
        cur = Math.max(0, Math.min(n - 1, i));
        var x = L + (W - L - R) * (cur / (n - 1)); g.setAttribute('x1', x); g.setAttribute('x2', x); g.style.display = '';
        var rows = D.series.map(function (s) { return {n: s.n, c: s.c, v: s.v[cur]}; }).sort(function (a, b) { return b.v - a.v; });
        tip.innerHTML = '<b>' + D.labels[cur] + ' ' + D.names[cur] + ' &middot; won by ' + D.win[cur] + '</b>' +
            rows.map(function (r) { return '<span style="color:' + r.c + '">' + r.n + ' ' + r.v + '</span>'; }).join('');
        tip.hidden = false;
        var sr = svg.getBoundingClientRect(), fr = fig.getBoundingClientRect(), px = (x / W) * sr.width + (sr.left - fr.left);
        var left = px + 12; if (left + tip.offsetWidth > fr.width - 4) left = px - tip.offsetWidth - 12;
        tip.style.left = Math.max(4, left) + 'px';
    }
    function idx(e) { var r = svg.getBoundingClientRect(); return Math.round(((e.clientX - r.left) / r.width * W - L) / (W - L - R) * (n - 1)); }
    fig.addEventListener('pointermove', function (e) { show(idx(e)); });
    fig.addEventListener('pointerdown', function (e) { show(idx(e)); });
    fig.addEventListener('pointerleave', hide);
    fig.addEventListener('keydown', function (e) {
        if (e.key === 'ArrowLeft') { show(cur - 1); e.preventDefault(); }
        else if (e.key === 'ArrowRight') { show(cur + 1); e.preventDefault(); }
        else if (e.key === 'Escape') { hide(); }
    });
})();
'''.replace('__DATA__', json.dumps(PTS_DATA))

# ---- page ---------------------------------------------------------------------------------------------
a = K.Article(SLUG)
a.meta(title="F1 2026 Season Review: Antonelli's Title in Numbers",
       h1="Antonelli's Title Year: The 2026 F1 Season in Numbers",
       desc="Kimi Antonelli won the 2026 F1 title with 442 points, 10 wins and a clinch in Mexico City. Every winner, the points race and the late Red Bull surge.",
       date='2026-12-18', crumb='2026 Season Review', event='2026 Formula 1 season')
a.accent('#27F4D2').css(K.CHART_CSS + WIN_CSS + STAND_CSS + TIP_CSS)

body = (
    K.hero('Season Review', '2026-12-18', 'December 18, 2026', 'Antonelli&rsquo;s Title Year: The 2026 F1 Season in Numbers',
           'Ten wins, a title clinched with four rounds to spare, and a Red Bull comeback that came too late. The whole 23-round season in data.', 9)
    + K.intro('December 18',
              f'Kimi Antonelli is the 2026 Formula 1 world champion. He finished on <strong>{pts["ANT"]:g} points</strong>, {pts["ANT"] - pts["VER"]:g} clear of Max Verstappen, '
              f'with {wins["ANT"]} wins from 23 rounds, and Mercedes took the constructors&rsquo; title with {cpts["Mercedes"]:g}. But the season had two halves: Mercedes won '
              f'{early_team_win["Mercedes"]} of the first 15 rounds, and Red Bull won {late_team_win["Red Bull"]} of the last eight.')
    + K.stat_slate('Final points', f'{pts["ANT"]:g}', f'{pts["ANT"] - pts["VER"]:g} clear of Verstappen ({pts["VER"]:g}) and {pts["ANT"] - pts["RUS"]:g} clear of Russell ({pts["RUS"]:g})',
                   [('Wins', str(wins['ANT'])), ('Poles', str(poles['ANT'])), ('Podiums', f'{podiums["ANT"]} of 23')])
    + K.section('The final standings',
                f'{len(order_d)} drivers raced across the 23 rounds and {scorers} of them scored points. Behind the champion, Verstappen, Russell, Norris, Hamilton and Leclerc all finished on {top6_min:g} points or more, '
                f'and Piastri was seventh on {pts["PIA"]:g}. Each driver is listed with every team they drove for; points include sprint races.',
                drv_table())
    + K.section('Twenty-three rounds, six winners',
                f'Mercedes won {team_wins["Mercedes"]} of the 23 Grands Prix, Red Bull {team_wins["Red Bull"]}, McLaren {team_wins["McLaren"]} and Ferrari {team_wins["Ferrari"]}. '
                f'Six different drivers won: Antonelli {wins["ANT"]}, Verstappen {wins["VER"]}, Russell and Norris {wins["RUS"]} each, Hamilton and Leclerc one apiece. '
                'Antonelli won China, Japan, Miami, Canada and Monaco in a row after George Russell took the opener in Australia.',
                win_strip)
    + K.section('The points race',
                f'Russell led the standings for two rounds, then Antonelli took the lead for good after Japan and never gave it back. His biggest cushion was {lead_gap[18]:g} points after round 18. '
                f'He became champion at the Mexico City Grand Prix on November 1: with {rd_ant["ANT"]:g} points to Verstappen&rsquo;s {rd_ant["VER"]:g} and {left_at_clinch} left on the table, '
                f'nobody could catch him, with {23 - clinch} rounds still to run. At 20 years and 68 days he is the youngest world champion in history, ahead of Sebastian Vettel&rsquo;s '
                '23 years and four months (Formula1.com, Al Jazeera), and the first Italian champion since Alberto Ascari in 1953.',
                progress,
                K.note(f'Cumulative points after each round, sprint points included. Four of the top six drivers are shown; Russell finished third on {pts["RUS"]:g}. <span id="ptsHint">Hover, tap or use the arrow keys on the chart to read any round.</span><span class="only-m"> Swipe the chart sideways to see the whole season.</span>'))
    + K.section('Sprint weekends',
                f'There were six sprint weekends, at the {sprint_gps} Grands Prix. Russell won three of the six sprints; Norris, Antonelli and Verstappen won one each. '
                f'Only at Singapore did the sprint winner also win the Grand Prix, which Verstappen did on both days.',
                sprint_table())
    + K.section('Poles and the front row',
                f'Seven drivers took pole position, and {len(from_pole)} of the 23 poles ended in a win for the driver who started from the front of the grid. Antonelli converted {len(ant_from_pole)} of his {poles["ANT"]} poles. '
                'Pierre Gasly took a surprise first pole at Monza, and Isack Hadjar took his first at the Abu Dhabi finale. '
                'Poles here follow the official rule: a driver who qualifies fastest but takes a grid penalty is not credited with it.',
                pole_chart)
    + K.section('Teammate battles',
                f'{duel_line(a_r, "Antonelli", "Russell")} '
                f'At Red Bull, {duel_line(v_h, "Verstappen", "Hadjar")} '
                f'At McLaren, {duel_line(n_p, "Norris", "Piastri")} '
                f'At Ferrari, {duel_line(h_l, "Hamilton", "Leclerc")} Leclerc was the better qualifier of the two, but Hamilton took more points.')
    + K.section('Two seasons in one',
                f'The first fifteen rounds belonged to Mercedes: they won {early_team_win["Mercedes"]} times and led the constructors&rsquo; table {base_c["Mercedes"]:g} to {base_c["Ferrari"]:g} over Ferrari. '
                f'Red Bull had not won once. Then Verstappen won the relocated Bahrain Grand Prix at Sepang, the first of five wins in the last eight rounds, scoring {ver_late:g} points in that stretch to Antonelli&rsquo;s {ant_late:g}. '
                f'Red Bull outscored Mercedes {late_c["Red Bull"]:g} to {late_c["Mercedes"]:g} over those eight races. It was not enough to change the championship, but it was enough to pass McLaren for third in the teams&rsquo; standings.',
                late_chart)
    + K.section('The constructors&rsquo; table',
                f'Mercedes finished on {cpts["Mercedes"]:g}, Ferrari {cpts["Ferrari"]:g}, Red Bull {cpts["Red Bull"]:g} and McLaren {cpts["McLaren"]:g}: Red Bull took third by a single point. '
                f'McLaren&rsquo;s {team_wins["McLaren"]} wins came in Hungary, the Netherlands and Brazil, all by Lando Norris. Red Bull collected {team_pod["Red Bull"]} podium finishes to McLaren&rsquo;s {team_pod["McLaren"]}, '
                f'Ferrari&rsquo;s {team_pod["Ferrari"]} and Mercedes&rsquo; {team_pod["Mercedes"]}. Behind the top four, Racing Bulls were fifth on {cpts["RB F1 Team"]:g}, and the newest team, Cadillac, finished on zero.',
                con_table())
    + K.section('Reliability',
                f'Across 23 races the grid recorded {sum(retire.values())} retirements. Mercedes, McLaren and Ferrari were the most reliable with {retire["Mercedes"]} each, '
                f'while Aston Martin had the most, {retire["Aston Martin"]}, followed by Cadillac on {retire["Cadillac F1 Team"]} and Williams on {retire["Williams"]}. There were also {len(dns)} did-not-starts, including Piastri in both of the first two rounds: Hulkenberg missed round 1, '
                'and Norris, Bortoleto and Albon missed round 2.',
                ret_chart)
    + K.section('Fastest laps and close finishes',
                f'Antonelli set the fastest lap {fastest["ANT"]} times, ahead of Leclerc on {fastest["LEC"]} and Verstappen on {fastest["VER"]}; Norris, Hamilton and Russell had {fastest["NOR"]} each and Lawson one. '
                f'The fastest lap has been worth no point since 2025. The closest finishes were {tight_txt}. '
                f'The widest margin was {GP(wide_rd)}, where {names[win_of[wide_rd]]} won by {wide_m:.3f} seconds.')
    + K.section('Comebacks',
                f'The biggest climb of the year was {names[top_gains[0][2]]} at the {GP(top_gains[0][1])} Grand Prix, from P{top_gains[0][3]} to P{top_gains[0][4]}. '
                f'The chart lists every drive that gained {cut} or more places.',
                gain_chart)
    + K.section('Firsts and finale',
                f'Ferrari&rsquo;s two wins came from Hamilton in Barcelona and Leclerc at Silverstone. Aston Martin finished tenth on {cpts["Aston Martin"]:g} points, Williams ninth on {cpts["Williams"]:g}, '
                f'Audi eighth on {cpts["Audi"]:g} and Haas seventh on {cpts["Haas F1 Team"]:g}; Cadillac scored no points in its first season. '
                'Read more on <a href="championship.html">the championship graph</a>, the <a href="f1-2026-mid-season-review.html">mid-season review</a>, '
                'the <a href="antonelli-maiden-win.html">win in China that started the run</a> and <a href="compare.html">the driver head-to-head tool</a>.')
    + K.section('What comes next',
                'The 2027 season opens in Bahrain on March 12&ndash;14. The full schedule is on the <a href="calendar.html">calendar page</a>, and the standings and race hub '
                'will switch to 2027 once round one is run.')
    + K.end_content())

a.body(body)
a.related([
    ('abu-dhabi-gp-2026-race-report-verstappen-red-bull-third.html', 'Race Report', 'Abu Dhabi GP 2026: Verstappen Wins, Red Bull Pip McLaren'),
    ('f1-2026-mid-season-review.html', 'Season Review', 'F1 2026 Mid-Season Review'),
    ('antonelli-maiden-win.html', 'Driver', 'Antonelli&rsquo;s Maiden Win in China'),
    ('verstappen-error-free-streak-2026.html', 'Stat Attack', 'The 219 Races Since Verstappen Last Crashed Alone'),
])
a.share('Antonelli&rsquo;s title year in numbers: 10 wins, 442 points, and the Red Bull late surge.')
a.js(K.COUNTDOWN_JS + '\n' + K.STRIP_JS + '\n' + PTS_JS)
a.write()
_f = 'E:/Insta/' + SLUG  # the cloned shell carries the previous article's tag: set the right one
_t = open(_f, encoding='utf-8', newline='').read()
assert _t.count('<meta property="article:tag" content="Pierre Gasly">') == 1
open(_f, 'w', encoding='utf-8', newline='').write(_t.replace('<meta property="article:tag" content="Pierre Gasly">', '<meta property="article:tag" content="Kimi Antonelli">'))

K.add_to_manifest({
    'slug': SLUG,
    'title': "F1 2026 Season Review: Antonelli's Title in Numbers",
    'featuredTitle': "Antonelli's Title Year: The 2026 F1 Season in Numbers",
    'excerpt': 'Ten wins, a title clinched with four rounds to spare and a late Red Bull surge that took third in the teams\u2019 table by one point. Every winner and the full points race.',
    'date': '2026-12-18', 'category': 'news', 'label': 'Season Review',
    'driver': 'Kimi Antonelli', 'event': '2026 Season',
    'visualSelector': '#winStrip',
    'visualAlt': 'Winners of all 23 rounds of the 2026 Formula 1 season, coloured by team: Mercedes 13, Red Bull 5, McLaren 3, Ferrari 2',
})
print('ok clinch', clinch, 'from_pole', len(from_pole), 'ant_from_pole', len(ant_from_pole), 'cut', cut, 'scorers', scorers, 'n', len(order_d))
print('tight', tight, 'widest', widest)
print('duels', duels)
