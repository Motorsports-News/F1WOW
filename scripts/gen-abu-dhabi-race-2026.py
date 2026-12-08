"""Abu Dhabi GP 2026 race report: Verstappen wins from fourth; a post-race Norris penalty hands Red Bull
third in the constructors' championship by one point.
Data: Jolpica was down after the race, so round 23 comes from OpenF1 (session 11436) via
scripts/build-api-snapshot.py -> data/api/. Lap chart from OpenF1 position + lap timing
(scripts/scratch-ad-race/lapchart.json, positions at each lap's end; pit-cycle dips included).
Colour + quotes: Sky Sports, The Race, Autosport (Dec 6-7 2026)."""
import json
import sys
sys.path.insert(0, 'E:/Insta/scripts')
import article_kit as K

sys.stdout.reconfigure(encoding='utf-8')
ROOT = 'E:/Insta/'
SLUG = 'abu-dhabi-gp-2026-race-report-verstappen-red-bull-third.html'
RB, MCL, MER = '#5B8FE0', '#FF8000', '#27F4D2'

# ---------------------------------------------------------------- data
races = json.load(open(ROOT + 'data/api/2026/results.json', encoding='utf-8'))['MRData']['RaceTable']['Races']
r23 = races[-1]
assert r23['round'] == '23' and r23['Results'][0]['Driver']['code'] == 'VER'
gap_rows = json.load(open(ROOT + 'scripts/scratch-ad-race/rbmcl.json'))     # (rd, name, rb, mcl, diff, rb_rd, mcl_rd)
assert gap_rows[-1][2:5] == [485.0, 484.0, 1.0]
lap = json.load(open(ROOT + 'scripts/scratch-ad-race/lapchart.json'))['pos']


# ---------------------------------------------------------------- charts
def lap_chart():
    """Position at the end of every lap, P1 at the top. Pit-stop dips are real (cars cycling through stops)."""
    W, H, L, R, T, B = 720, 340, 34, 92, 34, 36
    n, PMAX = 58, 9
    x = lambda i: L + (W - L - R) * (i / (n - 1))
    y = lambda p: T + (H - T - B) * ((min(p, PMAX) - 1) / (PMAX - 1))
    grid = ''.join(f'<line x1="{L}" x2="{W - R}" y1="{y(p):.1f}" y2="{y(p):.1f}"/><text class="ylab" x="{L - 8}" y="{y(p) + 4:.1f}" text-anchor="end">P{p}</text>'
                   for p in range(1, PMAX + 1))
    xl = ''.join(f'<text class="xlab" x="{x(i - 1):.1f}" y="{H - 14}" text-anchor="middle">{"Lap " if i == 1 else ""}{i}</text>'
                 for i in (1, 10, 20, 30, 40, 50, 58))
    series = [('HAD', 'Hadjar', RB, '2 5', 2), ('RUS', 'Russell', MER, '6 4', 2), ('ANT', 'Antonelli', MER, '', 2.5),
              ('NOR', 'Norris', MCL, '6 4', 2.5), ('PIA', 'Piastri', MCL, '', 2.5), ('VER', 'Verstappen', RB, '', 4)]
    lines, ends = '', ''
    final = {c: lap[c][-1] for c, *_ in series}
    for code, name, col, dash, w in series:
        pts = ' '.join(f'{x(i):.1f},{y(p):.1f}' for i, p in enumerate(lap[code]))
        d = f' stroke-dasharray="{dash}"' if dash else ''
        lines += f'<polyline points="{pts}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linejoin="round"{d}/>'
        ends += f'<text class="end" x="{x(n - 1) + 8:.1f}" y="{y(final[code]) + 5:.1f}" fill="{col}">{name}</text>'
    marks = [(14, 'VER stops'), (34, 'VER fresh softs'), (56, 'Pass for the lead')]
    ann = ''.join(f'<line class="gapline" x1="{x(i):.1f}" x2="{x(i):.1f}" y1="{T - 26}" y2="{H - B}"/>'
                  f'<text class="ann" x="{x(i) - 5:.1f}" y="{T - 14}" text-anchor="end">{t}</text>' for i, t in marks)
    aria = ('Lap chart, positions 1 to 9 at the end of each of 58 laps. Antonelli leads the first stint, Piastri and Norris '
            'lead on a one-stop strategy, Verstappen drops to eighth after his second stop on lap 35, climbs back, passes '
            'Norris on lap 53 and Piastri on lap 57 to win.')
    return f'''                    <figure class="duel lapchart" id="lapChart"><svg viewBox="0 0 {W} {H}" role="img" aria-label="{aria}">
                        <g class="grid">{grid}</g>{xl}{ann}{lines}{ends}
                    </svg></figure>
'''


def gap_chart():
    """Red Bull minus McLaren after every round: below the line McLaren ahead, above Red Bull ahead."""
    W, H, L, R, T, B = 720, 300, 46, 24, 20, 40
    lo, hi = -90, 20
    n = len(gap_rows)
    bw = (W - L - R) / n
    y = lambda v: T + (H - T - B) * (hi - v) / (hi - lo)
    grid = ''.join(f'<line x1="{L}" x2="{W - R}" y1="{y(v):.1f}" y2="{y(v):.1f}"/><text class="ylab" x="{L - 8}" y="{y(v) + 4:.1f}" text-anchor="end">{"+" if v > 0 else ""}{v}</text>'
                   for v in (-80, -60, -40, -20, 0, 20))
    bars, xl = '', ''
    for i, (rd, name, rb, mc, diff, *_r) in enumerate(gap_rows):
        x0 = L + i * bw + bw * 0.15
        top, bot = (y(diff), y(0)) if diff >= 0 else (y(0), y(diff))
        hgt = max(bot - top, 2 if diff == 0 else 0)
        col = RB if diff > 0 else (MCL if diff < 0 else 'rgba(255,255,255,0.6)')
        bars += f'<rect x="{x0:.1f}" y="{top - (1 if diff == 0 else 0):.1f}" width="{bw * 0.7:.1f}" height="{hgt:.1f}" rx="2" fill="{col}"><title>Round {rd}, {name}: Red Bull {rb:g}, McLaren {mc:g}</title></rect>'
        if rd in (1, 5, 10, 15, 20, 23):
            xl += f'<text class="xlab" x="{x0 + bw * 0.35:.1f}" y="{H - 18}" text-anchor="middle">R{rd}</text>'
    cx = lambda rd: L + (rd - 1) * bw + bw * 0.5
    notes = (f'<text class="ann" x="{cx(13):.1f}" y="{y(-83) + 18:.1f}" text-anchor="middle">McLaren +83 after Monza</text>'
             f'<text class="ann" x="{cx(18) + bw * 0.3:.1f}" y="{y(0) - 10:.1f}" text-anchor="end">Level</text>'
             f'<text class="ann strong" x="{cx(23) + bw * 0.35:.1f}" y="{y(0) + 22:.1f}" text-anchor="end">Red Bull +1</text>')
    zero = f'<line x1="{L}" x2="{W - R}" y1="{y(0):.1f}" y2="{y(0):.1f}" stroke="rgba(255,255,255,0.55)"/>'
    leg = (f'<text class="xlab" x="{L}" y="{H - 2}"><tspan fill="{RB}">&#9632;</tspan> Red Bull ahead   '
           f'<tspan fill="{MCL}">&#9632;</tspan> McLaren ahead   (points gap after each round)</text>')
    aria = ('Bar chart of the points gap between Red Bull and McLaren after each of the 23 rounds. McLaren led all season, '
            'by as much as 83 points after round 13 in Monza. Red Bull drew level in Austin, led after Mexico, were level '
            'again after Qatar and finished one point ahead after Abu Dhabi.')
    return f'''                    <figure class="duel gapchart" id="gapChart"><svg viewBox="0 0 {W} {H}" role="img" aria-label="{aria}">
                        <g class="grid">{grid}</g>{zero}{bars}{notes}{xl}{leg}
                    </svg></figure>
'''


TEAMCOL = {'red_bull': RB, 'mclaren': MCL, 'mercedes': MER, 'ferrari': '#E8002D', 'alpine': '#FF87BC', 'haas': '#B6BABD'}


def result_table():
    rows = []
    for e in r23['Results'][:10]:
        d = e['Driver']
        name = f"{d['givenName'].split()[-1]} {d['familyName']}"
        team = {'RB F1 Team': 'Racing Bulls', 'Alpine F1 Team': 'Alpine', 'Haas F1 Team': 'Haas'}.get(e['Constructor']['name'], e['Constructor']['name'])
        gap = None if e['position'] == '1' else float(e['Time']['time'].lstrip('+'))
        rows.append((e['position'], name, team, TEAMCOL.get(e['Constructor']['constructorId'], '#888'),
                     f"P{e['grid']} &rarr; P{e['position']}", gap))
    return K.gap_table(rows, 'Abu Dhabi Grand Prix 2026, top ten after penalties', time_head='Grid &rarr; finish')


# ---------------------------------------------------------------- page
EXTRA_CSS = '''
        .lapchart .end { font-size: 14px; }
        .duel .ylab, .duel .xlab { font-size: 12px; }
        .duel .ann { fill: rgba(255, 255, 255, 0.85); font-size: 12px; font-family: 'Chakra Petch', sans-serif; }
        .duel .ann.strong { fill: #fff; font-weight: 600; font-size: 13px; }
        .gapchart rect { transition: opacity 0.2s ease; }
        .gapchart rect:hover { opacity: 0.8; }
        /* phones: keep chart text readable, let the chart scroll sideways inside its own box */
        @media (max-width: 600px) {
            .duel.lapchart, .duel.gapchart { overflow-x: auto; overscroll-behavior-x: contain; padding-bottom: 6px; }
            .duel.lapchart svg, .duel.gapchart svg { min-width: 620px; }
            .duel .ylab, .duel .xlab, .duel .ann { font-size: 13px; }
            .lapchart .end { font-size: 15px; }
        }'''

a = K.Article(SLUG)
a.meta(title='Abu Dhabi GP 2026: Verstappen Wins, Red Bull Pip McLaren',
       h1='Verstappen wins the finale, and a penalty hands Red Bull third by one point',
       desc=("Verstappen passed Piastri with two laps left to win the 2026 Abu Dhabi GP. A post-race Norris "
             "penalty then gave Red Bull third in the standings by one point."),
       date='2026-12-08', crumb='Abu Dhabi GP 2026 Race Report', event='2026 Abu Dhabi Grand Prix')
a.accent(RB)
a.css(K.CHART_CSS + EXTRA_CSS)

body = K.hero('Race Report', '2026-12-08', 'December 8, 2026',
              'Verstappen Wins the Finale, and a Penalty Hands Red Bull Third by One Point',
              ("Max Verstappen passed Oscar Piastri with two laps left to win in Abu Dhabi. Three hours later, a "
               "five-second penalty for Lando Norris moved third place in the constructors' championship, and around "
               "$10 million in prize money, from McLaren to Red Bull."), 6)
body += K.intro('ABU DHABI, December 6',
                ("Verstappen started fourth, fell to eighth after his second pit stop and still won the last race of 2026 "
                 "by 1.672 seconds, from Piastri and the new world champion Kimi Antonelli. Lando Norris crossed the line "
                 "fourth, which would have put McLaren one point clear of Red Bull for third. The stewards then ruled he "
                 "had kept that place by cutting a chicane, added five seconds, and dropped him to fifth. McLaren lost two "
                 "points. Red Bull finish the season on 485, McLaren on 484."))
body += K.stat_slate("Constructors' championship, third place", '1 pt', 'Red Bull 485 &middot; McLaren 484',
                     [('Norris on the road', 'P4, 12 pts'), ('After the penalty', 'P5, 10 pts'), ('Gap in prize money', 'about $10m')])

body += K.section('How Verstappen won from fourth',
    ("Isack Hadjar's first pole lasted a few hundred metres. Antonelli went down the inside at Turn 1, and Verstappen, "
     "who had already passed George Russell, took Hadjar at Turn 12 before the lap was out. Arvid Lindblad's race ended on "
     "the opening lap after contact with Pierre Gasly, which brought out a Virtual Safety Car and earned Gasly a "
     "five-second penalty."),
    ("Red Bull pitted Verstappen first, on lap 15. Mercedes brought Antonelli in a lap later, and Sky Sports timed his stop "
     "at a slow 4.1 seconds, partly because Hadjar was pitting alongside. That was enough to put Verstappen ahead. McLaren "
     "went the other way: both cars ran long on a single stop, Norris until lap 32 and Piastri until lap 35, and for most "
     "of the second half they ran first and second."),
    lap_chart(),
    K.note("Position at the end of each lap, P1 to P9 (swipe the chart on a phone). The dips are pit stops. Dashed lines are the second car of each team. "
           "Source: OpenF1 timing data."),
    ("Verstappen stopped a second time on lap 35 and rejoined eighth, about ten seconds behind Norris with 23 laps left, "
     "but on new soft tyres against the McLarens' ageing mediums. He passed Russell on lap 41, then Antonelli into Turn 12. "
     "Norris let Piastri through to lead, then held Verstappen off for a few laps before a late-braking move into Turn 9 on "
     "lap 53. Piastri lasted until lap 57, when Verstappen made the same move at the same corner. He led only the last two "
     "laps of the race, and set its fastest lap, a 1:27.335."),
    ("\"Crazy, crazy race,\" Verstappen said. He dedicated the win to his late uncle: \"I promised my family, my aunt and my "
     "cousins, that I was going to win for him,\" he told Sky Sports. It was his fifth win of 2026 and the 76th of his "
     "career, and it made him <a href=\"championship.html\">runner-up</a> on 341 points, 101 behind Antonelli."))

body += K.section('Three hours later: the penalty that moved $10 million',
    ("Norris and Russell fought over fourth for several laps. On the penultimate lap Russell went down the inside at the "
     "Turn 6-7 chicane and Norris went straight across it, staying ahead. \"Should I let him past or not? Let me know,\" he "
     "asked on the radio, according to Autosport. McLaren told him to stay where he was. Norris backed off over the next "
     "seven corners, cutting his lead from 1.1 seconds to 0.3. Russell got past on the final lap, and Norris passed him "
     "back before the flag."),
    ("Just over three hours after the race, the stewards gave Norris five seconds for leaving the track and gaining a "
     "lasting advantage. They accepted that he went off to avoid a collision, but said Russell's move was a legitimate "
     "overtake and that \"a driver who leaves the track whilst defending, should generally concede the position.\" Because "
     "Norris had given back some of the time, they cut the standard penalty to five seconds. He had finished 8.79 seconds "
     "behind Verstappen; with the penalty he was 13.79 behind, and behind Russell."),
    ("\"I couldn't afford risking contact with him, simple as that,\" Norris told The Race. Fifth instead of fourth is worth "
     "two points: McLaren went from 486, one ahead of Red Bull, to 484, one behind. Autosport puts the difference between "
     "third and fourth at about $10 million in prize money, and reports that McLaren is considering a right of review, a "
     "request for the stewards to look again that is only granted if there is significant new evidence."))

body += K.section('How Red Bull came back from 83 points down',
    ("For most of the year this was not a fight. McLaren were ahead of Red Bull from the first round, and after Monza, "
     "round 13, they were 83 points clear. Red Bull outscored them in seven of the last ten rounds, by 281 points to 197, drew level "
     "in Austin and went 17 ahead in Mexico City. McLaren clawed that back in Las Vegas and Qatar, and the two arrived in "
     "Abu Dhabi tied on 456. Our "
     "<a href=\"abu-dhabi-2026-finale-what-is-at-stake.html\">pre-race explainer</a> said the team that scored more on "
     "Sunday would take third. Red Bull scored 29 and McLaren 28."),
    gap_chart(),
    K.note("Red Bull's points minus McLaren's after each round, including sprints. Hover a bar for the totals."),
    ("Hadjar's four points for eighth mattered as much as Verstappen's 25. He had damage from the first lap, stayed in the "
     "points, and gave Red Bull the margin that the penalty later decided. <a href=\"team-red_bull.html\">Red Bull</a> "
     "take third; <a href=\"team-mclaren.html\">McLaren</a>, the 2025 constructors' champions, drop to fourth."))

body += K.section('The result',
    result_table(),
    K.note("Verstappen's race time: 1:27:36.635. Gaps include time penalties. Liam Lawson crossed the line tenth but a five-second track-limits penalty "
           "dropped him to 13th, which gave Oliver Bearman the last point. Retired: Gabriel Bortoleto, Valtteri Bottas, Lindblad."),
    ("Antonelli's third place took his title-winning total to 442 points. Russell held third in the drivers' standings on "
     "294. Norris's ten points were still enough to pass Lewis Hamilton for fourth, 284 to 283, and Piastri's second place "
     "got him to exactly 200. Further back, Bearman's point kept Haas seventh, three clear of Audi, and Cadillac finish "
     "their first season without a point after Bottas retired and Sergio Perez came home 19th."),
    ("Compare any two drivers' seasons, race by race, in our <a href=\"compare.html?a=norris&amp;b=piastri\">head-to-head "
     "tool</a>, now updated with Abu Dhabi."))

a.body(body + K.end_content())
a.related([('abu-dhabi-2026-finale-what-is-at-stake.html', 'Explainer', 'Every championship fight still open before Abu Dhabi'),
           ('hadjar-maiden-pole-abu-dhabi-gp-2026.html', 'Qualifying', 'Hadjar takes his first F1 pole'),
           ('championship.html', 'Standings', '2026 final championship standings'),
           ('compare.html?a=max_verstappen&amp;b=hadjar', 'Head-to-Head', 'Verstappen v Hadjar, every race of 2026')])
a.share('Verstappen wins Abu Dhabi, and a Norris penalty hands Red Bull third by one point')
a.js(K.STRIP_JS)
a.write()

K.add_to_manifest({
    'slug': SLUG,
    'title': 'Abu Dhabi GP 2026: Verstappen Wins, Red Bull Pip McLaren',
    'featuredTitle': 'Verstappen wins the finale, and a penalty hands Red Bull third by one point',
    'excerpt': ("Verstappen passed Piastri with two laps left. Three hours later, a Norris penalty moved third in the "
                "constructors' championship, and about $10 million, from McLaren to Red Bull."),
    'date': '2026-12-08', 'category': 'race', 'label': 'Race Report',
    'driver': 'Max Verstappen', 'event': '2026 Abu Dhabi Grand Prix',
    'visualSelector': '#gapChart',
    'visualAlt': ("Bar chart of the Red Bull minus McLaren points gap after every round of 2026: McLaren up to 83 ahead "
                  "after Monza, Red Bull finishing one point ahead after Abu Dhabi."),
})
