"""Generate abu-dhabi-2026-finale-what-is-at-stake.html: every open championship fight before the finale,
and what each place is worth. Shell = Hadjar pole article (header/footer/share). Facts:
standings after round 22 (Jolpica), countback from scripts/scratch-finale-stakes.py, money/ATR from cited sources."""
import re
import sys
sys.path.insert(0, "E:/Insta/scripts")
from finale_charts import CHART_CSS, reach, duel, butterfly

sys.stdout.reconfigure(encoding='utf-8')
ROOT = 'E:/Insta/'
SLUG = 'abu-dhabi-2026-finale-what-is-at-stake.html'
SRC = 'hadjar-maiden-pole-abu-dhabi-gp-2026.html'
s = open(ROOT + SRC, encoding='utf-8').read()

TITLE = 'Abu Dhabi 2026: Every Championship Fight Still Open, and What Each Place Is Worth'
H1 = 'The Title Is Settled. These Fights Are Not.'
DESC = ("Antonelli is champion, but third in the drivers' standings, a Red Bull-McLaren tie worth millions, and seven "
        "constructors' places are decided in Abu Dhabi. What every place is worth, explained.")

# ---------------------------------------------------------------- head
old_title = re.search(r'<title>(.*?) - F1wow News</title>', s).group(1)
s = s.replace(old_title + ' - F1wow News', TITLE + ' - F1wow News')
s = s.replace(SRC[:-5], SLUG[:-5])
for prop in ('<meta name="description" content="', '<meta property="og:description" content="', '<meta name="twitter:description" content="'):
    s = re.sub(re.escape(prop) + r'[^"]*', lambda m: prop + DESC, s, count=1)
s = re.sub(r'"headline": "[^"]*"', '"headline": "' + TITLE + '"', s, count=1)
s = re.sub(r'("@type": "NewsArticle".*?"description": ")[^"]*', lambda m: m.group(1) + DESC, s, count=1, flags=re.S)
s = s.replace('"datePublished": "2026-12-05"', '"datePublished": "2026-12-06"').replace('"dateModified": "2026-12-05"', '"dateModified": "2026-12-06"')
s = s.replace('"name": "Abu Dhabi GP 2026 Qualifying"', '"name": "Abu Dhabi 2026: What Is at Stake"')
s = s.replace('<span aria-current="page">Abu Dhabi GP 2026 Qualifying</span>', '<span aria-current="page">Abu Dhabi 2026: What Is at Stake</span>')

# ---------------------------------------------------------------- CSS (replace the story CSS block)
CSS = '''<style>/* IMP:CSS:START */
        .article-full { --rule: rgba(255, 255, 255, 0.10); --ink-2: rgba(255, 255, 255, 0.74); }
        .sr-only { position: absolute; width: 1px; height: 1px; padding: 0; margin: -1px; overflow: hidden; clip: rect(0 0 0 0); white-space: nowrap; border: 0; }

        /* at-a-glance list of every open fight */
        .glance { margin: 28px 0 8px; padding: 0; list-style: none; border-top: 1px solid var(--rule); }
        .glance li { display: grid; grid-template-columns: minmax(0, 1fr) auto; gap: 16px; padding: 12px 0; border-bottom: 1px solid var(--rule); }
        .glance b { color: var(--f1-white); font-weight: 600; }
        .glance span { color: var(--ink-2); font-size: 0.92rem; text-align: right; }

        /* a battle: who, points, grid slot */
        .battle { margin: 22px 0 10px; }
        .bt-row {
            display: grid; grid-template-columns: 26px 4px minmax(0, 1fr) auto auto;
            gap: 14px; align-items: center; padding: 11px 0; border-bottom: 1px solid var(--rule);
        }
        .bt-row:first-child { border-top: 1px solid var(--rule); }
        .bt-pos { color: rgba(255, 255, 255, 0.6); font-family: 'Barlow Condensed', sans-serif; font-weight: 700; font-size: 1.1rem; }
        .bt-bar { width: 4px; height: 30px; border-radius: 2px; background: var(--team, #888); }
        .bt-name { color: var(--f1-white); font-weight: 500; }
        .bt-name small { display: block; color: rgba(255, 255, 255, 0.6); font-size: 0.8rem; font-weight: 400; }
        .bt-grid { color: rgba(255, 255, 255, 0.62); font-size: 0.85rem; white-space: nowrap; }
        .bt-pts { font-family: 'Barlow Condensed', sans-serif; font-weight: 800; font-size: 1.4rem; color: var(--f1-white); font-variant-numeric: tabular-nums; min-width: 3ch; text-align: right; }
        .needs { margin: 14px 0 0; padding-left: 0; list-style: none; }
        .needs li { padding: 6px 0; color: var(--ink-2); line-height: 1.6; }
        .needs li b { color: var(--f1-white); }
        .needs + p { margin-top: 18px; }

        /* what a place is worth */
        .worth { width: 100%; border-collapse: collapse; margin: 18px 0 6px; font-variant-numeric: tabular-nums; }
        .worth th, .worth td { padding: 10px 12px; text-align: left; border-bottom: 1px solid var(--rule); }
        .worth thead th { color: rgba(255, 255, 255, 0.7); font-weight: 600; font-size: 0.85rem; border-bottom: 1px solid rgba(255, 255, 255, 0.3); }
        .worth td:first-child { color: rgba(255, 255, 255, 0.6); font-family: 'Barlow Condensed', sans-serif; font-weight: 700; width: 48px; }
        .worth .money { font-family: 'Barlow Condensed', sans-serif; font-weight: 700; font-size: 1.15rem; color: var(--f1-white); }
        .worth .atr { display: flex; align-items: center; gap: 10px; }
        .worth .atr i { display: block; height: 6px; border-radius: 3px; background: rgba(255, 255, 255, 0.35); width: calc(var(--p) * 1px); }
        .worth .atr b { color: var(--f1-white); font-weight: 600; min-width: 4ch; }
        .worth tr.live td { background: rgba(255, 255, 255, 0.035); }
        .worth .who { color: var(--ink-2); font-size: 0.88rem; }
        .table-wrap { overflow-x: auto; -webkit-overflow-scrolling: touch; }
        .chart-note { color: rgba(255, 255, 255, 0.6); font-size: 0.82rem; margin: 6px 0 0; line-height: 1.5; }

        /* lights out (from the pole article) */
        .lights-out {
            display: flex; flex-wrap: wrap; align-items: baseline; gap: 8px 20px;
            padding: 18px 22px; margin: 4px 0 24px; border-radius: 12px;
            background: var(--f1-dark); border: 1px solid var(--rule);
        }
        .lo-label { font-family: 'Barlow Condensed', sans-serif; font-weight: 700; text-transform: uppercase; letter-spacing: 0.06em; font-size: 0.9rem; color: var(--red-text); }
        .lo-clock { font-family: 'Barlow Condensed', sans-serif; font-weight: 800; font-size: 1.5rem; color: var(--f1-white); font-variant-numeric: tabular-nums; }
        @media (max-width: 600px) {
            .bt-row { grid-template-columns: 22px 4px minmax(0, 1fr) auto; }
            .bt-grid { grid-column: 3; grid-row: 2; }
            .glance li { grid-template-columns: minmax(0, 1fr); gap: 2px; }
            .glance span { text-align: left; }
        }
''' + CHART_CSS + '''/* IMP:CSS:END */</style>'''
a = s.index('<style>/* IMP:CSS:START */')
b = s.index('/* IMP:CSS:END */</style>') + len('/* IMP:CSS:END */</style>')
s = s[:a] + CSS + s[b:]

TEAM = {'Mercedes': '#27F4D2', 'Ferrari': '#F91536', 'Red Bull': '#3671C6', 'McLaren': '#FF8700',
        'Racing Bulls': '#6692FF', 'Alpine': '#FF87BC', 'Haas': '#B6BABD', 'Audi': '#C92D4B',
        'Williams': '#64C4FF', 'Aston Martin': '#229971', 'Cadillac': '#A7A9AC'}


def battle(rows, needs):
    r = []
    for pos, name, team, pts, grid in rows:
        sub = f'<small>{team}</small>' if name != team else ''
        g = f'starts {grid}' if grid else 'not racing'
        r.append(f'<div class="bt-row" style="--team:{TEAM[team]}"><span class="bt-pos">{pos}</span><span class="bt-bar"></span>'
                 f'<span class="bt-name">{name}{sub}</span><span class="bt-grid">{g}</span><span class="bt-pts">{pts}</span></div>')
    n = ''.join(f'<li>{x}</li>' for x in needs)
    if not r:
        return f'''<ul class="needs">{n}</ul>'''
    return f'''<div class="battle">{''.join(r)}</div>
                    <ul class="needs">{n}</ul>'''


B_DRIVERS = battle([],
    ['<b>Russell keeps third</b> unless someone outscores him by enough. A tie goes his way: he has more wins than Hamilton (3&ndash;1), and the same number as Norris but more second places (5&ndash;2).',
     '<b>Hamilton</b> needs to finish at least <b>8 points</b> ahead of Russell on Sunday &mdash; for example, Hamilton second (18) and Russell sixth (8) or lower.',
     '<b>Norris</b> needs to finish at least <b>9 points</b> ahead of Russell. Against Hamilton it is simpler: Norris finishes ahead of him in the standings if he scores even one point more, because a tie goes to Norris on wins (3&ndash;1).',
     '<b>Leclerc</b> can still climb, but only by winning. A Leclerc win (25) takes him past Norris if Norris finishes seventh or lower, and past Hamilton if Hamilton finishes seventh or lower &mdash; a tie there would go to Leclerc, on two wins to one.'])

B_RBMCL = battle([
    ('3', 'Red Bull', 'Red Bull', 456, 'P1 &amp; P4'),
    ('4', 'McLaren', 'McLaren', 456, 'P5 &amp; P7')],
    ['<b>Level on points, Red Bull ahead on countback</b>: four wins to McLaren\'s three.',
     '<b>McLaren must outscore Red Bull</b> on Sunday, by any margin. A tie on the day keeps Red Bull third.',
     'Red Bull start with Isack Hadjar on pole and Max Verstappen fourth. McLaren start fifth and seventh, so they need to overtake to turn this around.'])

B_MID = battle([
    ('5', 'Racing Bulls', 'Racing Bulls', 116, 'P9 &amp; P10'),
    ('6', 'Alpine', 'Alpine', 87, 'P11 &amp; P13')],
    ['<b>Alpine need to outscore Racing Bulls by 29 points</b> &mdash; a tie would go to Alpine on countback. That means something like a second and a fourth for Alpine with no points for Racing Bulls. Possible, very unlikely.'])

B_BOTTOM = battle([],
    ['<b>Haas vs Audi:</b> two points apart. Audi go seventh if they outscore Haas by three or more; a one- or two-point swing leaves Haas ahead (a tie goes to Haas on its better best finish).',
     '<b>Williams</b> need to outscore Audi by at least 14 to reach eighth, and Haas by 16 to reach seventh.',
     '<b>Aston Martin</b> need ten points more than Williams to climb to ninth.',
     '<b>Cadillac</b> have not scored a point in their debut season. They need eight more than Aston Martin to escape last place &mdash; or, at the very least, a first point to take home.'])

B_DRV2 = battle([
    ('10', 'Pierre Gasly', 'Alpine', 52, 'P11'),
    ('11', 'Arvid Lindblad', 'Racing Bulls', 38, 'P9'),
    ('12', 'Franco Colapinto', 'Alpine', 35, 'P13'),
    ('14', 'Gabriel Bortoleto', 'Audi', 15, 'P16'),
    ('15', 'Nico H&uuml;lkenberg', 'Audi', 14, 'P12')],
    ['<b>Top ten in the drivers\' standings:</b> Gasly is tenth, 14 points ahead of rookie Lindblad, who starts two places ahead of him. Lindblad needs to outscore Gasly by 15 to break into the top ten.',
     '<b>Lindblad vs Colapinto</b> for eleventh is three points; <b>Bortoleto vs H&uuml;lkenberg</b>, Audi team-mates, is one.',
     '<b>Fernando Alonso and Esteban Ocon</b> are level on 7. Ocon is not racing, so a single point for Alonso moves him ahead.'])

WORTH_ROWS = [
    (1, 140, 70, 'Mercedes', False), (2, 131, 75, 'Ferrari', False), (3, 122, 80, 'Red Bull or McLaren', True),
    (4, 113, 85, 'Red Bull or McLaren', True), (5, 104, 90, 'Racing Bulls (Alpine, just)', True), (6, 96, 95, 'Alpine', False),
    (7, 88, 100, 'Haas, Audi or Williams', True), (8, 82, 105, 'Haas, Audi or Williams', True), (9, 76, 110, 'Williams or Aston Martin', True),
    (10, 70, 115, 'Aston Martin or Cadillac', True)]
wr = ''.join(f'<tr class="{"live" if live else ""}"><td>{p}</td><td class="money">${m}m</td>'
             f'<td><span class="atr"><i style="--p:{pct}"></i><b>{pct}%</b></span></td><td class="who">{who}</td></tr>'
             for p, m, pct, who, live in WORTH_ROWS)
WORTH = f'''<p class="chart-note">Prize money: F1Unfold projection of the position-based payment only, in US dollars; F1 does not publish official figures, and bonuses such as Ferrari's heritage payment come on top. Wind tunnel: FIA aerodynamic testing allowance, where 100% is 320 wind-tunnel runs and 2,000 CFD simulations per testing period. Shaded rows are still open on Sunday. How the scale treats an eleventh-placed team has not been published; the rules give the last-placed team 115%.</p>'''

C_REACH_D = reach([
    ('George Russell', 'Mercedes &middot; starts P3', '#27F4D2', 282, 'P3'),
    ('Lewis Hamilton', 'Ferrari &middot; starts P6', '#F91536', 275, 'P6'),
    ('Lando Norris', 'McLaren &middot; starts P7', '#FF8700', 274, 'P7'),
    ('Charles Leclerc', 'Ferrari &middot; starts P8', '#E8002D', 256, 'P8')],
    240, 310, 10, 25, mark=282, mark_label="Russell's total now")
C_REACH_C = reach([
    ('Haas', 'starts P14 &amp; P18', '#B6BABD', 31, ''),
    ('Audi', 'starts P12 &amp; P16', '#C92D4B', 29, ''),
    ('Williams', 'starts P15 &amp; P17', '#64C4FF', 16, ''),
    ('Aston Martin', 'starts P19 &amp; P20', '#229971', 7, ''),
    ('Cadillac', 'starts P21 &amp; P22', '#A7A9AC', 0, '')],
    0, 80, 10, 43)
C_DUEL, DUEL_GAP, DUEL_LOC = duel()
C_FLY = butterfly(WORTH_ROWS)

BODY = f'''        <article class="article-full">
            <div class="article-hero">
                <div class="article-hero-bg"></div>
                <div class="container">
                    <div class="article-meta-top">
                        <span class="article-category">Explainer</span>
                        <span class="article-date"><time datetime="2026-12-06">December 6, 2026</time></span>
                    </div>
                    <h1 class="article-title-full">{H1}</h1>
                    <p class="article-subtitle-full">Kimi Antonelli is the 2026 world champion and Max Verstappen is safe in second. Almost everything below them is still open going into the Abu Dhabi Grand Prix &mdash; and some of those places are worth millions of dollars and hours of wind-tunnel time.</p>
                    <div class="article-meta-footer">
                        <span class="article-author">By <a href="about.html" class="author-link">F1wow Team</a></span>
                        <span class="article-read-time">6 min read</span>
                    </div>
                </div>
            </div>

            <div class="article-content">
                <div class="article-intro">
                    <p>A Grand Prix win is worth <strong>25 points</strong>, and there is no sprint and no fastest-lap point in Abu Dhabi, so 25 is the most any driver can add today and <strong>43</strong> (first plus second) the most any team can. If two drivers or teams finish level, the tie is broken on <strong>countback</strong>: whoever has more wins finishes ahead, then more second places, and so on down the order. Those two rules decide everything below.</p>
                </div>

                <div class="article-section">
                    <h2>Every Fight Still Open</h2>
                    <ul class="glance">
                        <li><b>Drivers, 3rd place</b><span>Russell, Hamilton, Norris &mdash; 8 points</span></li>
                        <li><b>Drivers, 4th to 6th</b><span>Hamilton, Norris, Leclerc</span></li>
                        <li><b>Drivers, 10th place</b><span>Gasly vs rookie Lindblad</span></li>
                        <li><b>Constructors, 3rd place</b><span>Red Bull and McLaren, tied on 456</span></li>
                        <li><b>Constructors, 5th place</b><span>Racing Bulls vs Alpine (a long shot)</span></li>
                        <li><b>Constructors, 7th to 11th</b><span>Haas, Audi, Williams, Aston Martin, Cadillac</span></li>
                    </ul>
                    <p>Already decided: the drivers' title (Antonelli), drivers' second (Verstappen, 34 points clear of Russell with 25 available), the constructors' title (Mercedes) and constructors' second (Ferrari, 75 clear of Red Bull with 43 available).</p>
                </div>

                <div class="article-section">
                    <h2>Third in the Drivers' Championship</h2>
                    <p>Three drivers within eight points, all starting in the top seven. Third is the last place on the drivers' podium at the FIA's end-of-season prize-giving, and the one these three will be judged on in every 2026 retrospective.</p>
                    {C_REACH_D}
                    {B_DRIVERS}
                </div>

                <div class="article-section">
                    <h2>Red Bull vs McLaren: A Tie Worth Millions</h2>
                    <p>This is the biggest fight of the day in money terms. After 22 rounds, Red Bull and McLaren have exactly the same number of points.</p>
                    {C_DUEL}
                    <p class="chart-note">Constructors' points after every round of 2026. Red Bull drew level at Austin and went ahead in Mexico City; McLaren clawed it back to a tie at Lusail.</p>
                    {B_RBMCL}
                    <p>PlanetF1 estimates that third place in the constructors' championship will be worth around <strong>$8 million more in prize money next year than fourth</strong>, and that once F1's extra payments for teams with recent top-three finishes are counted, the difference could exceed <strong>$95 million</strong> over the following years. Third place also means 5% less wind-tunnel time than fourth &mdash; more on why that matters below.</p>
                </div>

                <div class="article-section">
                    <h2>What a Place in the Constructors' Championship Is Worth</h2>
                    <p>Drivers race for the title. Teams also race for three practical things, all decided by where they finish in the constructors' standings.</p>
                    <p><strong>1. Prize money.</strong> Formula 1 shares a large part of its income with the teams, and the biggest slice is paid by championship position: the higher you finish, the bigger your cheque next year. F1 does not publish the exact amounts, but estimates put the gap between neighbouring places at around <strong>$8&ndash;9 million a year</strong>. For a team in the lower half of the grid, that can be the difference between bringing an upgrade or not.</p>
                    <p><strong>2. Wind-tunnel and simulation time.</strong> This one surprises people: <strong>finishing higher gets you less</strong>. To stop the best teams running away, the FIA limits aerodynamic testing on a sliding scale. The champions get 70% of the standard allowance, and each place lower adds 5%, up to 115% for the last-placed team. Every place is worth about <strong>16 wind-tunnel runs and 100 CFD simulations</strong> per testing period, and the new allocation runs from January to June 2027, while every team is developing next year's car.</p>
                    <p><strong>3. Where you sit in the pit lane.</strong> Garages are generally allocated in order of the previous season's constructors' standings, champions first. It is a small thing, but it is visible at every race of the following year.</p>
                    {C_FLY}
                    {WORTH}
                    <p>So the money and the wind-tunnel time pull in opposite directions: a higher finish pays more but allows less testing. Every team would still take the higher place.</p>
                </div>

                <div class="article-section">
                    <h2>The Midfield and the Back</h2>
                    <p>Fifth and sixth are almost settled; seventh to eleventh are wide open, and at the bottom of the table each place is a far bigger share of a team's budget.</p>
                    {B_MID}
                    {C_REACH_C}
                    {B_BOTTOM}
                </div>

                <div class="article-section">
                    <h2>The Drivers' Midfield</h2>
                    <p>Prize money goes to teams, not drivers, but a driver's final position is how a season is remembered, and contracts are often reported to include performance bonuses.</p>
                    {B_DRV2}
                </div>

                <div class="article-section">
                    <h2>When It Gets Decided</h2>
                    <div class="lights-out" id="lightsOut" data-start="2026-12-06T13:00:00Z">
                        <span class="lo-label">Lights out at Yas Marina</span>
                        <span class="lo-clock" id="loClock">Sunday, December 6 &mdash; 17:00 local, 18:30 IST</span>
                    </div>
                    <p>Isack Hadjar starts from his first career pole, alongside the new champion. Follow the session on our <a href="race-hub.html">Race Hub</a>; the <a href="championship.html">standings page</a> updates with the final classification. For how Hadjar got there, read <a href="hadjar-maiden-pole-abu-dhabi-gp-2026.html">our qualifying analysis</a>, and for how the points system works, <a href="f1-2026-points-system-explained.html">our points explainer</a>.</p>
                </div>
'''
a = s.index('        <article class="article-full">')
b = s.index('                <!-- Share Section -->')
s = s[:a] + BODY + '\n' + s[b:]

s = re.sub(r'(api\.whatsapp\.com/send\?text=)[^"]*', r'\g<1>Abu%20Dhabi%202026%3A%20every%20championship%20fight%20still%20open%20-%20https://f1wownews.com/' + SLUG, s)
s = re.sub(r'(twitter\.com/intent/tweet\?text=)[^&]*', r'\g<1>Abu%20Dhabi%202026%3A%20every%20championship%20fight%20still%20open', s)

REL = '''                    <a href="hadjar-maiden-pole-abu-dhabi-gp-2026.html" class="related-card">
                        <span class="related-category">Qualifying</span>
                        <h3>Isack Hadjar Takes His First F1 Pole</h3>
                    </a>
                    <a href="f1-2026-points-system-explained.html" class="related-card">
                        <span class="related-category">Explainer</span>
                        <h3>F1 2026 Points System Explained</h3>
                    </a>
                    <a href="championship-calculator.html" class="related-card">
                        <span class="related-category">Tool</span>
                        <h3>Championship Calculator</h3>
                    </a>
                    <a href="championship.html" class="related-card">
                        <span class="related-category">Standings</span>
                        <h3>2026 Championship Standings</h3>
                    </a>
'''
ra = s.index('<div class="related-grid">') + len('<div class="related-grid">\n')
rb = s.index('                </div>\n            </div>\n        </section>', ra)
s = s[:ra] + REL + s[rb:]

# JS: only the countdown is needed
JS = '''<script>/* IMP:JS:START */
    (function () {
        var lo = document.getElementById('lightsOut');
        var clock = document.getElementById('loClock');
        if (!lo || !clock) return;
        var start = new Date(lo.getAttribute('data-start')).getTime();
        if (isNaN(start)) return;
        var tick = function () {
            var d = start - Date.now();
            if (d <= 0) { clock.textContent = d > -2 * 3600 * 1000 ? 'Race under way' : 'Race finished'; return; }
            var h = Math.floor(d / 3600000), m = Math.floor(d / 60000) % 60, sec = Math.floor(d / 1000) % 60;
            clock.textContent = h + 'h ' + ('0' + m).slice(-2) + 'm ' + ('0' + sec).slice(-2) + 's to lights out';
            setTimeout(tick, 1000);
        };
        tick();
    })();
/* IMP:JS:END */</script>'''
a = s.index('<script>/* IMP:JS:START */')
b = s.index('/* IMP:JS:END */</script>') + len('/* IMP:JS:END */</script>')
s = s[:a] + JS + s[b:]

for bad in ('careerStrip', 'Hadjar Takes His First F1 Pole &mdash; and France', 'pole-slate'):
    assert bad not in s.split('<!-- Related Articles -->')[0] or bad == 'Hadjar Takes His First F1 Pole &mdash; and France' and False, bad
open(ROOT + SLUG, 'w', encoding='utf-8', newline='').write(s)
print('wrote', SLUG, len(s))
