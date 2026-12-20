"""Homepage "Season Edition" (off-season): champion hero, season numbers, top stories with thumbnails, title race, tools, latest.
Owns everything inside <main> of index.html. Keeps (from the existing page) the animated car band, the next-race strip and the subscribe block.
Everything numeric is derived from data/api/2026 (official results mirror); stories come from articles.json.
Run: python scripts/gen-home-season.py     (npm run publish runs it after build-home.js)
When the 2027 season starts this page must be replaced by the race-weekend homepage (see CLAUDE.md pending queue)."""
import collections
import html
import json
import os
import re
import sys

sys.stdout.reconfigure(encoding='utf-8')
ROOT = 'E:/Insta/'
sys.path.insert(0, ROOT + 'scripts')
import article_kit as K  # noqa: E402

esc = html.escape
TEAM_COL = {'mercedes': '#27F4D2', 'red_bull': '#5B8FE0', 'mclaren': '#FF8700', 'ferrari': '#E8002D', 'alpine': '#FF87BC', 'rb': '#8ab4cf'}
DRIVER_PAGE = {'antonelli': 'antonelli', 'max_verstappen': 'max_verstappen'}
L = lambda n: json.load(open(f'{ROOT}data/api/2026/{n}.json', encoding='utf-8'))['MRData']  # noqa: E731
RACES = L('results')['RaceTable']['Races']
SPR = {int(s['round']): s for s in L('sprint')['RaceTable']['Races']}
DST = L('driverstandings')['StandingsTable']['StandingsLists'][0]['DriverStandings']
CST = L('constructorstandings')['StandingsTable']['StandingsLists'][0]['ConstructorStandings']
ART = json.load(open(ROOT + 'articles.json', encoding='utf-8'))['articles']
assert len(RACES) == 23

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
assert champ == 'antonelli' and pts[champ] == 442
second = DST[1]['Driver']['driverId']
gap = pts[champ] - pts[second]
cpts = {s['Constructor']['name']: float(s['points']) for s in CST}
# first round whose lead exceeds the points still available (25 per race + 8 per remaining sprint)
clinch = next(rd for rd in range(1, 24) if sorted(cum[rd - 1].values(), reverse=True)[0] - sorted(cum[rd - 1].values(), reverse=True)[1]
              > sum(25 + (8 if k in SPR else 0) for k in range(rd + 1, 24)))
assert clinch == 19

# ---------------------------------------------------------------- pieces
src = open(ROOT + 'index.html', encoding='utf-8').read().replace('\r\n', '\n')
m = re.search(r'(<main class="main" id="main">\n)(.*)(\n    </main>)', src, flags=re.S)
body = m.group(2)
car = body[body.index('<section class="hero-section">'):body.index('<div class="container hero-lead')]
strip = body[body.index('<!-- Broadcast strip'):body.index('<div class="container content-section front-page">')]
sub = body[body.index('<!-- Subscribe Section -->'):]
review = open(ROOT + 'f1-2026-season-review-antonelli-title-in-numbers.html', encoding='utf-8').read().replace('\r\n', '\n')
_i = review.index("(function () {\n    var fig = document.getElementById('ptsChart')")
chart_js = '<script>\n' + review[_i:review.index('})();', _i) + len('})();')] + '\n</script>'

win_tiles = ''.join(f'<li style="--team:{TEAM_COL.get(t, "#8a8a95")}"><span class="wr">R{rd}</span><b>{c}</b></li>' for rd, c, t in winners)
labels = [f'R{i}' for i in range(1, 24)]
# the same four drivers as the Season Review chart: Antonelli, Verstappen, Norris, Hamilton
series = [(name[d], TEAM_COL[t], [cum[i].get(d, 0) for i in range(23)]) for d, t in
          (('antonelli', 'mercedes'), ('max_verstappen', 'red_bull'), ('norris', 'mclaren'), ('hamilton', 'ferrari'))]
PTS_DATA = dict(labels=labels, names=[None] * 23, win=[None] * 23, series=[dict(n=n, c=c, v=[int(v) for v in vs]) for n, c, vs in series])
gp_short = {16: 'Sepang', 18: 'USA', 19: 'Mexico City', 22: 'Qatar'}
for r in RACES:
    rd = int(r['round'])
    PTS_DATA['names'][rd - 1] = gp_short.get(rd) or r['raceName'].replace(' Grand Prix', '')
    PTS_DATA['win'][rd - 1] = name[r['Results'][0]['Driver']['driverId']]
chart = K.line_chart(series, labels, 450, 50, 'Cumulative championship points after each of the 23 rounds of the 2026 season for Antonelli, Verstappen, Norris and Hamilton',
                     annotate=(clinch - 1, f'Title clinched, R{clinch}'), label_every=4, xtitle='Round, 2026 season', ytitle='Championship points')
chart = chart.replace('<figure class="duel">', '<figure class="duel" id="ptsChart" tabindex="0" aria-describedby="ptsHint">')
# the JS copied from the review page carries the review's own data literal: swap it for this page's data
chart_js = re.sub(r'var D = \{.*?\}, svg = ', lambda _: 'var D = ' + json.dumps(PTS_DATA) + ', svg = ', chart_js, count=1, flags=re.S)
assert json.dumps(PTS_DATA) in chart_js

# stories: newest first, ties broken by manifest order (same rule as build-home.js); the season review itself is the hero CTA
order = [a for _, a in sorted(enumerate(ART), key=lambda x: (x[1]['date'], x[0]), reverse=True)]
REVIEW = 'f1-2026-season-review-antonelli-title-in-numbers.html'
rest = [a for a in order if a['slug'] != REVIEW]
stories, latest = rest[:3], rest[3:9]
MON = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
sd = lambda iso: f'{MON[int(iso[5:7]) - 1]} {int(iso[8:10])}'  # noqa: E731
sdl = lambda iso: f'{MON[int(iso[5:7]) - 1]} {int(iso[8:10])}, {iso[:4]}'  # noqa: E731


def thumb(a):
    p = f"images/lead/{a['slug'][:-5]}.jpg"
    if os.path.exists(ROOT + p) and a.get('visual') is not False:
        return f'<span class="story-thumb hs-thumb" aria-hidden="true"><img src="{p}" alt="" loading="lazy" decoding="async" width="480" height="240"></span>'
    return f'<span class="story-thumb story-thumb--tile hs-thumb" aria-hidden="true"><b>{esc(a.get("event") or a["label"])}</b><i>{esc(a["label"])}</i></span>'


story_cards = ''.join(f'''                    <article class="hs-story"><a href="{a['slug']}">{thumb(a)}<span class="hs-kick">{esc(a['label'])}</span><h3>{esc(a.get('featuredTitle') or a['title'])}</h3><p>{esc(a['excerpt'])}</p><time datetime="{a['date']}">{sdl(a['date'])}</time></a></article>
''' for a in stories)
latest_rows = ''.join(f'''                        <li class="latest-item"><time datetime="{a['date']}" class="latest-date">{sd(a['date'])}</time><a href="{a['slug']}" class="latest-title">{esc(a.get('featuredTitle') or a['title'])}</a><span class="latest-label">{esc(a['label'])}</span></li>
''' for a in latest)

TEAMNAME = {'mercedes': 'Mercedes', 'red_bull': 'Red Bull', 'mclaren': 'McLaren', 'ferrari': 'Ferrari', 'rb': 'Racing Bulls', 'alpine': 'Alpine'}
last_team = {}
for r in RACES:
    for e in r['Results']:
        last_team[e['Driver']['driverId']] = e['Constructor']['constructorId']
stand_rows = ''
for i, s in enumerate(DST[:10], 1):
    d = s['Driver']['driverId']
    page = f'driver-{d}.html'
    assert os.path.exists(ROOT + page), page
    stand_rows += (f'                        <li><a href="{page}"><span class="hs-pos">{i}</span><span class="hs-nm">{esc(name[d])}<small>{esc(TEAMNAME.get(last_team[d], last_team[d]))}</small></span>'
                   f'<span class="hs-bar"><i style="width:{pts[d] / pts[champ] * 100:.1f}%;background:{TEAM_COL.get(last_team[d], "#8a8a95")}"></i></span><span class="hs-pts">{pts[d]:g}</span></a></li>\n')

tools = [
    ('compare.html', 'Head-to-Head', 'Pick any two drivers: qualifying, race and points battles, round by round.', f'{len(DST)} drivers raced'),
    ('calendar.html', '2027 Calendar', 'All 24 rounds, ten Sprint weekends. Add any race to your calendar.', 'Opens March 12'),
    ('race-hub.html', 'Race Hub', 'Session times in your timezone, and the final 2026 result.', f"Abu Dhabi: {name[RACES[-1]['Results'][0]['Driver']['driverId']]}"),
    ('drivers.html', 'Drivers', 'Every driver with points, wins, podiums and poles.', f'{len(DST)} on the table'),
    ('teams.html', 'Teams', 'Eleven teams, with wins, podiums and points per round.', f"Mercedes {cpts['Mercedes']:g}"),
    ('championship-calculator.html', 'Title Calculator', 'Returns when the 2027 season starts. The final table is here.', 'Back in March'),
]
tool_cards = ''.join(f'                    <a class="hs-tool" href="{h}"><b>{t}</b><span>{d}</span><em>{m}</em></a>\n' for h, t, d, m in tools)

HERO = f'''<div class="container hero-lead hs-lead">
                <h1 class="visually-hidden">F1wow News: Formula 1 news, results and analysis</h1>
                <div>
                    <p class="hs-kicker">2026 World Champion</p>
                    <p class="hs-name">Antonelli</p>
                    <p class="hs-sub">Mercedes, #12, aged 20. Clinched the title at the Mexico City Grand Prix with {23 - clinch} rounds to spare, and the youngest champion in Formula 1 history.</p>
                    <div class="hs-stats"><div><b>{pts[champ]:g}</b><span>Points</span></div><div><b>{wins[champ]}</b><span>Wins</span></div><div><b>{poles[champ]}</b><span>Poles</span></div><div><b>{pod[champ]}</b><span>Podiums</span></div></div>
                    <div class="hs-cta"><a href="{REVIEW}">Read the season review</a><a href="championship.html">Final standings</a></div>
                </div>
                <div class="hs-board">
                    <h2>Every 2026 winner</h2>
                    <ol class="hs-win" aria-label="Winner of each of the 23 rounds">{win_tiles}</ol>
                    <p class="hs-key">Mercedes won {team_wins['Mercedes']} of 23, Red Bull {team_wins['Red Bull']}, McLaren {team_wins['McLaren']}, Ferrari {team_wins['Ferrari']}. Bar colour is the winning team.</p>
                </div>
            </div>
        </section>
'''

BODY = f'''
        <div class="container content-section front-page">
            <section class="hs-facts" aria-label="The season in four numbers">
                <a href="{REVIEW}"><b>{gap:g}</b><span>points between Antonelli and Verstappen, the champion&rsquo;s margin</span></a>
                <a href="{REVIEW}"><b>{team_wins['Mercedes']} of 23</b><span>Grands Prix won by Mercedes, who took the constructors&rsquo; title on {cpts['Mercedes']:g}</span></a>
                <a href="{REVIEW}"><b>{abs(cpts['Red Bull'] - cpts['McLaren']):g} pt</b><span>separated Red Bull ({cpts['Red Bull']:g}) and McLaren ({cpts['McLaren']:g}) for third in the teams&rsquo; table</span></a>
                <a href="{REVIEW}"><b>{len(wins)}</b><span>different drivers won a race: Antonelli, Verstappen, Russell, Norris, Hamilton, Leclerc</span></a>
            </section>

            <!-- Top stories: the three newest articles after the season review (builder: gen-home-season.py) -->
            <section aria-labelledby="hsStories">
                <div class="hs-h"><h2 id="hsStories">Top stories</h2><a href="stories.html">All {len(ART)} articles</a></div>
                <div class="hs-stories">
{story_cards}                </div>
            </section>

            <section aria-labelledby="hsTitle">
                <div class="hs-h"><h2 id="hsTitle">The title race</h2><a href="championship.html">Full standings &amp; graph</a></div>
                <div class="hs-title">
                    <ol class="hs-rank" aria-label="Final 2026 drivers' standings, top ten">
{stand_rows}                    </ol>
                    <div class="hs-chartbox">
                        <h3><span class="y">2026</span> championship points after each round</h3>
{chart}
                        <p class="chart-note"><span id="ptsHint">2026 season, sprint points included. Hover, tap or use the arrow keys on the chart to read any round.</span><span class="only-m"> Swipe the chart sideways to see the whole season.</span></p>
                    </div>
                </div>
            </section>

            <section aria-labelledby="hsTools">
                <div class="hs-h"><h2 id="hsTools">Explore</h2></div>
                <div class="hs-tools">
{tool_cards}                </div>
            </section>

            <section class="front-latest" aria-labelledby="latestHeading">
                <div class="hs-h"><h2 id="latestHeading">Latest</h2><a href="stories.html">All {len(ART)} articles</a></div>
                <ol class="latest-list">
{latest_rows}                </ol>
            </section>
        </div>

        '''

new_main = ('        ' + car + HERO + '        ' + strip + BODY + sub).rstrip('\n') + '\n' + chart_js
out = src[:m.start(2)] + new_main + src[m.end(2):]
# the chart script goes inside <main>, before </main>; keep the page's CRLF/LF style
nl = '\r\n' if '\r\n' in open(ROOT + 'index.html', encoding='utf-8', newline='').read() else '\n'
open(ROOT + 'index.html', 'w', encoding='utf-8', newline='').write(out.replace('\n', nl))
print(f'index.html: season edition written ({len(stories)} stories, {len(latest)} latest, champion {name[champ]} {pts[champ]:g})')
