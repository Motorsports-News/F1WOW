"""build-profile-text.py — end-of-2026 text + season log for the 8 driver profiles that had mid-season copy.

Every number is filled from verified data (data/compare-2026.json: official results + reference career
totals, see verify-compare-data.py). History sentences were checked against per-season Jolpica records
(scripts/build-profile-stats.py seasons()) on 2026-12-12. Run after `npm run compare-data`.
"""
import json
import re
import sys

sys.stdout.reconfigure(encoding='utf-8')
ROOT = 'E:/Insta/'
D = json.load(open(ROOT + 'data/compare-2026.json', encoding='utf-8'))
R = D['rounds']
CS = json.load(open(ROOT + 'data/api/2026/constructorstandings.json', encoding='utf-8'))
CS = {x['Constructor']['constructorId']: (int(x['position']), float(x['points']))
      for x in CS['MRData']['StandingsTable']['StandingsLists'][0]['ConstructorStandings']}
LOC = {r['round']: ('Sepang' if r['loc'] == 'Kuala Lumpur' else r['loc']) for r in R}
WORD = {1: 'one', 2: 'two', 3: 'three', 4: 'four', 5: 'five', 6: 'six', 7: 'seven', 8: 'eight', 9: 'nine', 10: 'ten'}
ORD = {1: 'first', 2: 'second', 3: 'third', 4: 'fourth', 5: 'fifth', 6: 'sixth', 7: 'seventh', 18: 'eighteenth'}


def w(n):
    return WORD.get(n, str(n))


def f(x):
    return f'{x:g}'


def stats(did):
    d = D['drivers'][did]
    rs = d['rounds']
    out = {'d': d, 'c': d['career'], 'pos': d['pos'], 'pts': d['pts']}
    out['wins'] = [LOC[R[i]['round']] for i, x in enumerate(rs) if x and not x['st'] and x['f'] == 1]
    out['pods'] = sum(1 for x in rs if x and not x['st'] and x['f'] and x['f'] <= 3)
    out['poles'] = [LOC[R[i]['round']] for i, x in enumerate(rs) if x and x.get('pole')]
    out['dnf'] = [LOC[R[i]['round']] for i, x in enumerate(rs) if x and x['st'] in ('R', 'D', 'N')]
    out['dns'] = [LOC[R[i]['round']] for i, x in enumerate(rs) if x and x['st'] == 'W']
    out['first11'] = sum(x['p'] for x in rs[:11] if x)
    return out


def h2h(a, b):
    ra, rb = D['drivers'][a]['rounds'], D['drivers'][b]['rounds']
    pairs = [(x, y) for x, y in zip(ra, rb) if x and y]
    q = (sum(1 for x, y in pairs if x['q'] and y['q'] and x['q'] < y['q']), sum(1 for x, y in pairs if x['q'] and y['q'] and y['q'] < x['q']))
    r = (sum(1 for x, y in pairs if (x['f'] or 99) < (y['f'] or 99)), sum(1 for x, y in pairs if (y['f'] or 99) < (x['f'] or 99)))
    return q, r


def lst(items):
    return items[0] if len(items) == 1 else ', '.join(items[:-1]) + ' and ' + items[-1]


S = {k: stats(k) for k in ('antonelli', 'russell', 'max_verstappen', 'hadjar', 'hamilton', 'leclerc', 'norris', 'piastri', 'alonso', 'stroll')}
A, RU, V, HA, HM, LE, NO, PI, AL, ST = (S[k] for k in ('antonelli', 'russell', 'max_verstappen', 'hadjar', 'hamilton', 'leclerc', 'norris', 'piastri', 'alonso', 'stroll'))
# hard guards on facts used in the prose below
assert A['pos'] == 1 and V['pos'] == 2 and RU['pos'] == 3 and NO['pos'] == 4 and HM['pos'] == 5 and LE['pos'] == 6 and PI['pos'] == 7
assert CS['red_bull'][0] == 3 and CS['mclaren'][0] == 4 and CS['red_bull'][1] - CS['mclaren'][1] == 1
assert len(V['wins']) == 5 and all(R[i]['round'] >= 16 for i, x in enumerate(V['d']['rounds']) if x and x['f'] == 1 and not x['st'])
assert NO['pts'] - HM['pts'] == 1 and PI['pts'] == 200 and len(PI['wins']) == 0

MID = 'f1-2026-mid-season-review.html'
TEXT = {
 'antonelli': (
  f'''Antonelli arrived in Formula 1 in 2025 with the shortest runway modern rules allow: a teenager promoted to Mercedes straight from the junior formulae, into the seat Hamilton vacated. The rookie year was solid rather than seismic, with three podiums, a best of second and no wins. Everything that was promised arrived in 2026 instead.''',
  f'''The season began with second in Melbourne, then his <a href="antonelli-maiden-win.html">maiden victory at the Chinese Grand Prix</a> opened a run of five straight wins. He finished the year with {w(len(A['wins']))} wins, {A['pods']} podiums and {w(len(A['poles']))} poles, and he turned 20 in August, months before taking the title. The only real stumbles were a retirement in Barcelona and fifteenth at Silverstone.''',
  f'''Antonelli is the 2026 world champion with {f(A['pts'])} points, {f(A['pts'] - V['pts'])} clear of Max Verstappen. His {w(len(A['wins']))} wins came in {lst(A['wins'])}, and he out-qualified team-mate George Russell {h2h('antonelli', 'russell')[0][0]} times to {h2h('antonelli', 'russell')[0][1]}, and finished ahead of him in {h2h('antonelli', 'russell')[1][0]} of their races. Barcelona was his only retirement of the year.''',
  f'''Mercedes won the constructors' championship on {f(CS['mercedes'][1])} points, {f(CS['mercedes'][1] - CS['ferrari'][1])} ahead of Ferrari. Compare his season with any driver's, race by race, in our <a href="compare.html?a=antonelli&amp;b=russell">head-to-head tool</a>, or read how the title was built in the <a href="{MID}">mid-season review</a>.'''),
 'max_verstappen': (
  f'''No driver has dominated an era quite like Verstappen dominated his. Promoted to Red Bull in 2016 as an 18-year-old, he won his very first race for the team and has won at least one Grand Prix in every season since, from 2016 to 2026. The peak came in 2023, when he won 19 of 22 Grands Prix. Four consecutive world titles followed between 2021 and 2024, and his {V['c']['wins']} career wins put him third on the all-time list behind Lewis Hamilton and Michael Schumacher.''',
  f'''2026 started slowly and finished strongly. He had {f(V['first11'])} points and no wins after eleven rounds, then scored {f(V['pts'] - V['first11'])} in the last twelve. Red Bull's answer to the slow start was to double down: a contract extension to the end of 2030, framed by both sides as the rest of his career.''',
  f'''Verstappen finished runner-up on {f(V['pts'])} points. All {w(len(V['wins']))} of his wins came in the last eight rounds: {lst(V['wins'])}, the last of them by passing Oscar Piastri with two laps to go in the finale. Before that run he had retired four times, in {lst(V['dnf'])}.''',
  f'''His points carried Red Bull to third in the constructors' championship, {f(CS['red_bull'][1])} to McLaren's {f(CS['mclaren'][1])}, settled by a post-race penalty in the <a href="abu-dhabi-gp-2026-race-report-verstappen-red-bull-third.html">Abu Dhabi race report</a>. Team-mate Isack Hadjar scored {f(HA['pts'])}. See every race of the pair in our <a href="compare.html?a=max_verstappen&amp;b=hadjar">head-to-head tool</a>.'''),
 'russell': (
  f'''Russell's route to the front was the slow build. Three seasons at Williams from 2019 yielded one famous footnote, second place in the rain-shortened 2021 Belgian Grand Prix, but his stand-in drive for a COVID-struck Hamilton at the 2020 Sakhir Grand Prix had already announced him to the paddock. Promoted to Mercedes in 2022, he won that first season, added two wins in each of 2024 and 2025, and now has {RU['c']['wins']} career victories from {RU['c']['starts']} starts.''',
  f'''2026 was his strongest championship challenge yet. The Melbourne win launched his year, and he took {w(len(RU['poles']))} poles, but his teenage team-mate took control of the title fight and kept it.''',
  f'''Russell finished third on {f(RU['pts'])} points with {w(len(RU['wins']))} wins, in {lst(RU['wins'])}, and {RU['pods']} podiums. Three retirements, in {lst(RU['dnf'])}, cost him heavily. Against Antonelli he lost the qualifying head-to-head {h2h('russell', 'antonelli')[0][0]} to {h2h('russell', 'antonelli')[0][1]} and the race head-to-head {h2h('russell', 'antonelli')[1][0]} to {h2h('russell', 'antonelli')[1][1]}.''',
  f'''Mercedes won the constructors' championship on {f(CS['mercedes'][1])} points. Compare his season with Antonelli's, race by race, in our <a href="compare.html?a=russell&amp;b=antonelli">head-to-head tool</a>.'''),
 'norris': (
  f'''Norris has raced only for McLaren since his 2019 debut as a 19-year-old. His first five seasons brought no wins; Miami in 2024 finally broke the seal, four victories followed that year, and in 2025 seven wins and eighteen podiums carried him to the world championship, McLaren's first drivers' title since Lewis Hamilton in 2008. He now has {NO['c']['wins']} career wins, {NO['c']['podiums']} podiums and {NO['c']['poles']} poles from {NO['c']['starts']} starts.''',
  f'''The title defence was harder. A did-not-start in Shanghai and retirements in Montreal and Monte Carlo left three zero scores in the first six rounds, and McLaren did not have the answer to Mercedes' pace. The Budapest pole and win started the recovery.''',
  f'''Norris finished fourth on {f(NO['pts'])} points, one ahead of Lewis Hamilton, with {w(len(NO['wins']))} wins in {lst(NO['wins'])} and {w(len(NO['poles']))} poles. He beat team-mate Oscar Piastri {f(NO['pts'])} points to {f(PI['pts'])} and out-qualified him {h2h('norris', 'piastri')[0][0]} times to {h2h('norris', 'piastri')[0][1]}.''',
  f'''The finale cost McLaren dearly: a post-race penalty for Norris dropped the team to fourth in the constructors' championship, one point behind Red Bull, as our <a href="abu-dhabi-gp-2026-race-report-verstappen-red-bull-third.html">Abu Dhabi race report</a> explains. Compare the McLaren pair in our <a href="compare.html?a=norris&amp;b=piastri">head-to-head tool</a>.'''),
 'hamilton': (
  f'''Hamilton's is the most decorated career the sport has known. Seven world titles, one with McLaren in 2008 and six with Mercedes, stand alongside {HM['c']['wins']} Grand Prix wins and {HM['c']['poles']} pole positions, both all-time records. He announced himself in 2007 with four wins as a rookie and lost that year's title by a single point; eleven-win seasons followed in 2014, 2018, 2019 and 2020.''',
  f'''The final chapter was always going to be Ferrari, and it started quietly: his first season in red, 2025, produced no Grand Prix podiums and a best finish of fourth. 2026 was the turnaround, with his first Ferrari win in Barcelona and a pole in Mexico City, at 41 years old.''',
  f'''Hamilton finished fifth on {f(HM['pts'])} points, one behind Lando Norris, with {HM['pods']} podiums and a single retirement, in {lst(HM['dnf'])}. He beat team-mate Charles Leclerc on points, {f(HM['pts'])} to {f(LE['pts'])}, and in the race head-to-head, {h2h('hamilton', 'leclerc')[1][0]} to {h2h('hamilton', 'leclerc')[1][1]}, while Leclerc won qualifying {h2h('leclerc', 'hamilton')[0][0]} to {h2h('leclerc', 'hamilton')[0][1]}.''',
  f'''Ferrari finished second in the constructors' championship on {f(CS['ferrari'][1])} points, {f(CS['mercedes'][1] - CS['ferrari'][1])} behind Mercedes. Compare the Ferrari pair race by race in our <a href="compare.html?a=hamilton&amp;b=leclerc">head-to-head tool</a>.'''),
 'leclerc': (
  f'''Leclerc has been Ferrari's standard-bearer since 2019, when he arrived from Sauber and won twice, at Spa and at Monza, the latter ending a nine-year wait for a Ferrari home win. All {LE['c']['wins']} of his career wins have come in red. His defining statistic is qualifying: {LE['c']['poles']} career poles, more than any driver who has never won the world title.''',
  f'''His seasons follow a familiar arc of blistering Saturdays and podium-heavy stretches, with winless years in machinery that could not sustain a challenge, as in 2020, 2021, 2023 and 2025. In 2026 the win came at Silverstone.''',
  f'''Leclerc finished sixth on {f(LE['pts'])} points with one win and {LE['pods']} podiums. Three retirements, in {lst(LE['dnf'])}, including his home race, cost him most. He out-qualified team-mate Lewis Hamilton {h2h('leclerc', 'hamilton')[0][0]} times to {h2h('leclerc', 'hamilton')[0][1]} but finished behind him in the standings, {f(LE['pts'])} points to {f(HM['pts'])}.''',
  f'''Ferrari finished second in the constructors' championship on {f(CS['ferrari'][1])} points. Compare the Ferrari pair race by race in our <a href="compare.html?a=leclerc&amp;b=hamilton">head-to-head tool</a>.'''),
 'piastri': (
  f'''Piastri's stock rose on a strict schedule after his 2023 debut: a steady rookie year, his first two wins in 2024, then a genuine title tilt in 2025 with seven victories and sixteen podiums that ended with team-mate Lando Norris taking the crown. He has {PI['c']['wins']} career wins, {PI['c']['podiums']} podiums and {PI['c']['poles']} poles from {PI['c']['starts']} starts.''',
  f'''2026 began with did-not-starts in both Melbourne and Shanghai. Once racing he was quick at once, second at Suzuka and third in Miami, but the first win of the season never came.''',
  f'''Piastri finished seventh on exactly {f(PI['pts'])} points, with {w(PI['pods'])} podiums and no wins. His strongest run came at the end: third in Las Vegas and Qatar and second in Abu Dhabi, where Max Verstappen passed him with two laps left. Team-mate Lando Norris beat him {f(NO['pts'])} points to {f(PI['pts'])} and out-qualified him {h2h('norris', 'piastri')[0][0]} times to {h2h('norris', 'piastri')[0][1]}.''',
  f'''McLaren finished fourth in the constructors' championship, one point behind Red Bull. Compare the McLaren pair race by race in our <a href="compare.html?a=piastri&amp;b=norris">head-to-head tool</a>.'''),
 'alonso': (
  f'''Alonso is F1's living bridge to another century. He debuted in 2001, won back-to-back world championships with Renault in 2005 and 2006, with seven wins in each of those seasons, and has since raced for McLaren, Ferrari and Alpine before landing at Aston Martin. The totals tell the story: {AL['c']['wins']} wins, {AL['c']['podiums']} podiums and {AL['c']['starts']} starts, more starts than any other driver in the championship's history.''',
  f'''The late-career Indian summer came in 2023, when eight podiums made Aston Martin a front-runner. Since then the car has receded and the points have dried up, with no podium in 2024, 2025 or 2026. In 2026 the highlights were acts of survival as much as racing, including a Chinese Grand Prix retirement he ended with "I couldn't feel my hands" after crippling vibrations.''',
  f'''Alonso scored {w(int(AL['pts']))} points in 2026 and finished 18th, with a best result of eighth in round 16 at Sepang. He retired {w(len(AL['dnf']))} times. Team-mate Lance Stroll did not score, so Aston Martin finished tenth in the constructors' championship on {f(CS['aston_martin'][1])} points, ahead only of Cadillac.''',
  f'''Alonso turned 45 in July and remains one of the sharpest racers on the grid; the car, not the driver, is the constraint. Compare him with Stroll race by race in our <a href="compare.html?a=alonso&amp;b=stroll">head-to-head tool</a>.'''),
}
assert AL['pts'] == 7 and len(AL['dnf']) == 9 and AL['pos'] == 18 and CS['aston_martin'][0] == 10


def result_cell(x):
    if not x:
        return 'Did not race'
    if x['st']:
        lab = {'R': 'Retired', 'W': 'Did not start', 'D': 'Disqualified', 'N': 'Not classified'}.get(x['st'], x['st'])
        return lab + (f' (classified P{x["f"]})' if x['f'] else '')
    return f'P{x["f"]}'


for did, (bio1, bio2, sea1, sea2) in TEXT.items():
    p = f'{ROOT}driver-{did}.html'
    s = open(p, encoding='utf-8').read()
    # 1) two bio paragraphs after the first subhead
    m = re.search(r'(<h2 class="profile-subhead">[^<]+</h2>\n\s*)<p>.*?</p>(\n\s*)<p>.*?</p>', s, flags=re.S)
    assert m and s.index(m.group(0)) < s.index('2026 Season Log'), did
    s = s.replace(m.group(0), f'{m.group(1)}<p>{bio1}</p>{m.group(2)}<p>{bio2}</p>', 1)
    # 2) "The 2026 Season So Far" -> "The 2026 Season"
    m = re.search(r'<h2 class="profile-subhead">The 2026 Season(?: So Far)?</h2>(\n\s*)<p>.*?</p>(\n\s*)<p>.*?</p>', s, flags=re.S)
    assert m, did
    s = s.replace(m.group(0), f'<h2 class="profile-subhead">The 2026 Season</h2>{m.group(1)}<p>{sea1}</p>{m.group(2)}<p>{sea2}</p>', 1)
    # 3) season log: every round
    d = D['drivers'][did]
    rows = '\n'.join(f'<tr class="standings-row"><td>{r["round"]}</td><td>{r["loc"]}</td><td>{result_cell(x)}</td><td>{f(x["p"]) if x else "&ndash;"}</td></tr>'
                     for r, x in zip(R, d['rounds']))
    m = re.search(r'(aria-label="[^"]*2026 season results">.*?<tbody>\n).*?(\n\s*</tbody>)', s, flags=re.S)
    assert m, did
    s = s.replace(m.group(0), m.group(1) + rows + m.group(2), 1)
    # 4) static fallback of the live header numbers
    s = re.sub(r'(id="statPos">)[^<]*', rf'\g<1>P{d["pos"]}', s, count=1)
    s = re.sub(r'(id="statPts">)[^<]*', rf'\g<1>{f(d["pts"])}', s, count=1)
    s = re.sub(r'(id="statWins">)[^<]*', rf'\g<1>{len(S[did]["wins"])}', s, count=1)
    for bad in ('So Far', 'from eleven rounds', 'run-in', 'remaining rounds'):
        assert bad not in s.split('<div class="profile-links">')[0].split('<main')[1], (did, bad)
    open(p, 'w', encoding='utf-8', newline='').write(s)
    print('updated', did)
