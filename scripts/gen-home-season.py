"""Homepage bottom blocks for the off-season: "The title race" (final top 10 + points chart with hover tooltip) and "Explore" (tools).
Owns <!-- BUILD:SEASONBOTTOM:START/END --> in index.html (first run replaces the old Championship Battle band). The hero, top stories and
latest list stay builder-owned (scripts/build-home.js: lead, secondary, latest). Numbers come from data/api/2026.
Run: python scripts/gen-home-season.py     (npm run publish runs it after build-home.js)
When the 2027 season starts, retire this block together with the 2026-only content."""
import collections
import html
import json
import os
import re
import sys

sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from season import CURRENT_YEAR, RESULTS_YEAR as YEAR, ROOT, season_complete  # noqa: E402
sys.path.insert(0, ROOT + 'scripts')
import article_kit as K  # noqa: E402

esc = html.escape
TEAM_COL = {'mercedes': '#27F4D2', 'red_bull': '#5B8FE0', 'mclaren': '#FF8700', 'ferrari': '#E8002D', 'alpine': '#FF87BC', 'rb': '#8ab4cf'}
DRIVER_PAGE = {'antonelli': 'antonelli', 'max_verstappen': 'max_verstappen'}
L = lambda n: json.load(open(f'{ROOT}data/api/{YEAR}/{n}.json', encoding='utf-8'))['MRData']  # noqa: E731
RACES = L('results')['RaceTable']['Races']
SPR = {int(s['round']): s for s in L('sprint')['RaceTable']['Races']}
DST = L('driverstandings')['StandingsTable']['StandingsLists'][0]['DriverStandings']
CST = L('constructorstandings')['StandingsTable']['StandingsLists'][0]['ConstructorStandings']
ART = json.load(open(ROOT + 'articles.json', encoding='utf-8'))['articles']
TOTAL = len(json.load(open(f'{ROOT}data/api/{YEAR}.json', encoding='utf-8'))['MRData']['RaceTable']['Races'])
DONE, OVER = len(RACES), season_complete(YEAR)
sched_spr = {int(r['round']) for r in json.load(open(f'{ROOT}data/api/{YEAR}.json', encoding='utf-8'))['MRData']['RaceTable']['Races'] if 'Sprint' in r}

# ---------------------------------------------------------------- numbers (cross-checked against the official standings)
pts, cum = collections.Counter(), []
wins, poles, pod = collections.Counter(), collections.Counter(), collections.Counter()
team_wins = collections.Counter()
winners = []
code, name = {}, {}
for r in RACES:
    rd = int(r['round'])
    for e in r['Results']:
        d = e['Driver']['driverId']
        code[d] = e['Driver']['code']
        name[d] = e['Driver']['familyName']
        pts[d] += float(e['points'])
        if e['position'] == '1':
            wins[d] += 1
            team_wins[e['Constructor']['name']] += 1
            winners.append((rd, e['Driver']['code'], e['Constructor']['constructorId']))
        if e['position'] in ('1', '2', '3'):
            pod[d] += 1
        if e['grid'] == '1':
            poles[d] += 1
    if rd in SPR:
        for e in SPR[rd]['SprintResults']:
            pts[e['Driver']['driverId']] += float(e['points'])
    cum.append(dict(pts))
for s in DST:
    assert float(s['points']) == pts[s['Driver']['driverId']]
champ = DST[0]['Driver']['driverId']
assert YEAR != 2026 or (champ == 'antonelli' and pts[champ] == 442)
second = DST[1]['Driver']['driverId']
gap = pts[champ] - pts[second]
cpts = {s['Constructor']['name']: float(s['points']) for s in CST}
# first round whose lead exceeds the points still available (25 per race + 8 per remaining sprint)
clinch = next((rd for rd in range(2, DONE + 1) if sorted(cum[rd - 1].values(), reverse=True)[0] - sorted(cum[rd - 1].values(), reverse=True)[1]
              > sum(25 + (8 if k in sched_spr else 0) for k in range(rd + 1, TOTAL + 1))), None)
assert YEAR != 2026 or clinch == 19

# ---------------------------------------------------------------- pieces
src = open(ROOT + 'index.html', encoding='utf-8').read().replace('\r\n', '\n')
review = open(ROOT + 'f1-2026-season-review-antonelli-title-in-numbers.html', encoding='utf-8').read().replace('\r\n', '\n')
_i = review.index("(function () {\n    var fig = document.getElementById('ptsChart')")
chart_js = '<script>\n' + review[_i:review.index('})();', _i) + len('})();')] + '\n</script>'

win_tiles = ''.join(f'<li style="--team:{TEAM_COL.get(t, "#8a8a95")}"><span class="wr">R{rd}</span><b>{c}</b></li>' for rd, c, t in winners)
labels = [f'R{i}' for i in range(1, DONE + 1)]
# 2026: the same four drivers as the Season Review chart. Later seasons: the top four in the standings.
latest = {e['Driver']['driverId']: e['Constructor']['constructorId'] for r in RACES for e in r['Results']}
FOUR = (('antonelli', 'mercedes'), ('max_verstappen', 'red_bull'), ('norris', 'mclaren'), ('hamilton', 'ferrari')) if YEAR == 2026 else \
    tuple((s['Driver']['driverId'], latest[s['Driver']['driverId']]) for s in DST[:4])
series = [(name[d], TEAM_COL.get(t, '#8a8a95'), [cum[i].get(d, 0) for i in range(DONE)]) for d, t in FOUR]
_seen = set()
for _i, (_n, _c, _v) in enumerate(series):      # team-mates share a team colour: the lower-placed one gets a lighter shade
    if _c in _seen:
        series[_i] = (_n, '#' + ''.join(f'{round(int(_c[k:k + 2], 16) + (255 - int(_c[k:k + 2], 16)) * .6):02x}' for k in (1, 3, 5)), _v)
    _seen.add(_c)
PTS_DATA = dict(labels=labels, names=[None] * DONE, win=[None] * DONE, series=[dict(n=n, c=c, v=[int(v) for v in vs]) for n, c, vs in series])
gp_short = {} if YEAR != 2026 else {16: 'Sepang', 18: 'USA', 19: 'Mexico City', 22: 'Qatar'}
for r in RACES:
    rd = int(r['round'])
    PTS_DATA['names'][rd - 1] = gp_short.get(rd) or r['raceName'].replace(' Grand Prix', '')
    PTS_DATA['win'][rd - 1] = name[r['Results'][0]['Driver']['driverId']]
top = max(v[-1] for _, _, v in series)
step = 50 if top > 200 else 25 if top > 100 else 10 if top > 40 else 5
ymax = int(-(-top // step) * step)
who = ', '.join(n for n, _, _ in series[:-1]) + ' and ' + series[-1][0]
LINES = DONE >= 2      # one race is a point, not a line: the chart starts after round 2
chart = K.line_chart(series, labels, ymax, step, f'Cumulative championship points after each of the {DONE} rounds of the {YEAR} season for {who}',
                     annotate=(clinch - 1, f'Title clinched, R{clinch}') if clinch else None, label_every=4 if DONE > 8 else 1, xtitle=f'Round, {YEAR} season',
                     ytitle='Championship points') if LINES else ''
chart = chart.replace('<figure class="duel">', '<figure class="duel" id="ptsChart" tabindex="0" aria-describedby="ptsHint">')
# the JS copied from the review page carries the review's own data literal: swap it for this page's data
chart_js = re.sub(r'var D = \{.*?\}, svg = ', lambda _: 'var D = ' + json.dumps(PTS_DATA) + ', svg = ', chart_js, count=1, flags=re.S)
assert json.dumps(PTS_DATA) in chart_js

TEAMNAME = {'mercedes': 'Mercedes', 'red_bull': 'Red Bull', 'mclaren': 'McLaren', 'ferrari': 'Ferrari', 'rb': 'Racing Bulls', 'alpine': 'Alpine',
            'haas': 'Haas', 'williams': 'Williams', 'audi': 'Audi', 'aston_martin': 'Aston Martin', 'cadillac': 'Cadillac'}
last_team = {}
for r in RACES:
    for e in r['Results']:
        last_team[e['Driver']['driverId']] = e['Constructor']['constructorId']
stand_rows = ''
for i, st in enumerate(DST[:10], 1):
    d = st['Driver']['driverId']
    page = f'driver-{d}.html'
    assert os.path.exists(ROOT + page), page
    stand_rows += (f'                        <li><a href="{page}"><span class="hs-pos">{i}</span><span class="hs-nm">{esc(name[d])}<small>{esc(TEAMNAME.get(last_team[d], last_team[d]))}</small></span>'
                   f'<span class="hs-bar"><i style="width:{pts[d] / pts[champ] * 100:.1f}%;background:{TEAM_COL.get(last_team[d], "#8a8a95")}"></i></span><span class="hs-pts">{pts[d]:g}</span></a></li>\n')

last = RACES[-1]
last_win = f"{last['raceName'].replace(' Grand Prix', '')}: {name[last['Results'][0]['Driver']['driverId']]}"
lead_team = CST[0]['Constructor']['name']
tools = [
    ('compare.html', 'Head-to-Head', 'Pick any two drivers: qualifying, race and points battles, round by round.', f'{len(DST)} drivers raced'),
    ('calendar.html', '2027 Calendar', 'All 24 rounds, ten Sprint weekends. Add any race to your calendar.', 'Opens March 12' if YEAR == 2026 else f'{DONE} of {TOTAL} rounds done'),
    ('race-hub.html', 'Race Hub', f'Session times in your timezone, and the {"final " + str(YEAR) if OVER else "latest"} result.', last_win),
    ('drivers.html', 'Drivers', 'Every driver with points, wins, podiums and poles.', f'{len(DST)} on the table'),
    ('teams.html', 'Teams', 'Eleven teams, with wins, podiums and points per round.', f'{lead_team} {cpts[lead_team]:g}'),
    ('championship-calculator.html', 'Title Calculator', f'Returns when the {YEAR + 1} season starts. The final table is here.' if OVER else 'Set the remaining results and see who can still win the title.', 'Back in March' if OVER else f'{TOTAL - DONE} rounds left'),
]
tool_cards = ''.join(f'                    <a class="hs-tool" href="{h}"><b>{t}</b><span>{d}</span><em>{m}</em></a>\n' for h, t, d, m in tools)

HINT = f'{YEAR} season, sprint points included. Hover, tap or use the arrow keys on the chart to read any round.'
CHARTBOX = f'''                    <div class="hs-chartbox">
                        <h3><span class="y">{YEAR}</span> championship points after each round</h3>
{chart}
                        <p class="chart-note"><span id="ptsHint">{HINT}</span><span class="only-m"> Swipe the chart sideways to see the whole season.</span></p>
                    </div>''' if LINES else f'''                    <div class="hs-chartbox">
                        <h3><span class="y">{YEAR}</span> championship points after each round</h3>
                        <p class="chart-note">The points chart starts after round 2. Winner of round 1: {name[last['Results'][0]['Driver']['driverId']]}.</p>
                    </div>'''

# Between seasons the finished title race is old news: hidden once every round is done, back by itself after round 1 of the next season
TITLE_RACE = '' if OVER else f'''            <section aria-labelledby="hsTitle">
                <div class="hs-h"><h2 id="hsTitle">The title race</h2><a href="championship.html">Full standings &amp; graph</a></div>
                <div class="hs-title">
                    <ol class="hs-rank" aria-label="{"Final " if OVER else ""}{YEAR} drivers' standings, top ten">
{stand_rows}                    </ol>
{CHARTBOX}
                </div>
            </section>

'''

BOTTOM = f'''<!-- BUILD:SEASONBOTTOM:START -->
            <a class="quiz-strip" href="f1-quiz.html">
                <span class="quiz-strip-lights" aria-hidden="true"><i></i><i></i><i></i><i></i><i></i></span>
                <span class="quiz-strip-text"><b>Today's F1 quiz</b><span>Five tricky questions, new every day. Can you get all 500 points?</span></span>
                <span class="quiz-strip-go">Play</span>
            </a>
{TITLE_RACE}            <section aria-labelledby="hsTools" class="hs-explore">
                <div class="hs-h"><h2 id="hsTools">Explore</h2></div>
                <div class="hs-tools">
{tool_cards}                </div>
            </section>
{chart_js if LINES and not OVER else ''}
            <!-- BUILD:SEASONBOTTOM:END -->'''

p = ROOT + 'index.html'
raw = open(p, encoding='utf-8', newline='').read()
nl = '\r\n' if '\r\n' in raw else '\n'
idx = raw.replace('\r\n', '\n')
if '<!-- BUILD:SEASONBOTTOM:START -->' in idx:
    idx = re.sub(r'<!-- BUILD:SEASONBOTTOM:START -->.*?<!-- BUILD:SEASONBOTTOM:END -->', lambda _: BOTTOM, idx, flags=re.S)
else:
    idx, n = re.subn(r'<section class="battle-band" aria-label="Championship battle">.*?</section>', lambda _: BOTTOM, idx, count=1, flags=re.S)
    assert n == 1, 'battle-band section not found'
open(p, 'w', encoding='utf-8', newline='').write(idx.replace('\n', nl))
print(f'index.html: season bottom blocks written (champion {name[champ]} {pts[champ]:g}, {len(DST[:10])} standings rows)')
