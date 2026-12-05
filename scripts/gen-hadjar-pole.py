"""Generate hadjar-maiden-pole-abu-dhabi-gp-2026.html from the Gasly maiden-pole article shell.
Data: scripts/scratch-hadjar.json (Jolpica career pull) + figures in scripts/scratch-hadjar-research.md."""
import json
import re
import sys

sys.stdout.reconfigure(encoding='utf-8')
ROOT = 'E:/Insta/'
SLUG = 'hadjar-maiden-pole-abu-dhabi-gp-2026.html'
TPL = open(ROOT + 'gasly-maiden-pole-italian-gp-2026.html', encoding='utf-8').read()

TITLE = 'Abu Dhabi GP 2026 Qualifying: Hadjar Takes First Career Pole'
H1 = 'Isack Hadjar Takes His First F1 Pole &mdash; and France Has Two in One Season'
H1_PLAIN = "Isack Hadjar Takes His First F1 Pole - and France Has Two in One Season"
DESC = ("Isack Hadjar beat champion Kimi Antonelli by 0.117s to take his first F1 pole at the Abu Dhabi finale - "
        "Red Bull's first pole without Verstappen since 2023, and France's second maiden pole of 2026.")

# ------------------------------------------------------------------ head
s = TPL
s = s.replace('Italian GP 2026 Qualifying: Gasly Takes Shock Maiden Pole - F1wow News', TITLE + ' - F1wow News')
s = re.sub(r'(<meta name="description" content=")[^"]*(">)', lambda m: m.group(1) + DESC + m.group(2), s, count=1)
s = re.sub(r'(<meta property="og:description" content=")[^"]*(">)', lambda m: m.group(1) + DESC + m.group(2), s, count=1)
s = re.sub(r'(<meta name="twitter:description" content=")[^"]*(">)', lambda m: m.group(1) + DESC + m.group(2), s, count=1)
s = s.replace('gasly-maiden-pole-italian-gp-2026', SLUG[:-5])
s = s.replace('"headline": "190 Races: Pierre Gasly Takes His First F1 Pole at Monza"', '"headline": "' + H1_PLAIN + '"')
s = s.replace('"datePublished": "2026-09-05"', '"datePublished": "2026-12-05"').replace('"dateModified": "2026-09-05"', '"dateModified": "2026-12-05"')
s = re.sub(r'("@type": "NewsArticle".*?"description": ")[^"]*(")', lambda m: m.group(1) + DESC + m.group(2), s, count=1, flags=re.S)
s = s.replace('"name": "2026 Italian Grand Prix"', '"name": "2026 Abu Dhabi Grand Prix"')
s = s.replace('"name": "Italian GP 2026 Qualifying"', '"name": "Abu Dhabi GP 2026 Qualifying"')
assert 'Gasly Takes Shock' not in s.split('</head>')[0], 'head still mentions Gasly'

# ------------------------------------------------------------------ CSS: Red Bull blue as the story accent
css_a = s.index('<style>/* IMP:CSS:START */')
css_b = s.index('/* IMP:CSS:END */</style>')
css = s[css_a:css_b]
css = css.replace('--gas: var(--team-alpine);', '--gas: #7AA7EE;')  # Red Bull blue lifted for contrast on near-black
css = css.replace('255, 135, 188', '91, 143, 224')
css = css.replace('Alpine pink is already a site token; here it is the\n           narrative accent for Gasly', 'Red Bull blue (lifted for contrast) is the\n           narrative accent for Hadjar')
css = css.replace('.is-gasly', '.is-hi')
css += '''
        .tick.is-absent {
            background: transparent; border-top: 2px dotted rgba(255, 255, 255, 0.4);
            border-radius: 0; height: 18%;
        }
        .cs-plot:hover .tick.is-absent { background: transparent; }
'''
s = s[:css_a] + css + s[css_b:]

# ------------------------------------------------------------------ career strip
H = json.load(open(ROOT + 'scripts/scratch-hadjar.json', encoding='utf-8'))
races = []
for r in H['results']:
    x = r['Results'][0]
    races.append((int(r['season']), int(r['round']), r['raceName'].replace(' Grand Prix', ' GP').replace(' in Malaysia', ''),
                  int(x['grid']), x['positionText'], x['status']))
races.sort(key=lambda t: (t[0], t[1]))


def h_for(grid):
    if grid == 0:
        return 12
    return round(100 - (grid - 1) * 84 / 21)


def fin_text(pos, status):
    if pos.isdigit():
        return 'finished P' + pos
    return 'retired' if status in ('Retired', 'Accident', 'Collision') or pos == 'R' else status.lower()


ticks, i = [], 0
podiums = 0
missed = [(2026, 12, 'Dutch GP'), (2026, 13, 'Italian GP'), (2026, 14, 'Spanish GP')]
seq = races + [(y, rd, n, None, None, 'missed') for y, rd, n in missed]
seq.sort(key=lambda t: (t[0], t[1]))
for (yr, rd, name, grid, pos, status) in seq:
    if status == 'missed':
        lab = f'{yr} {name} - missed (fractured wrist)'
        ticks.append(f'<span class="tick is-absent" style="--i:{i}" data-label="{lab}" aria-hidden="true"></span>')
    else:
        start = 'pit lane' if grid == 0 else f'P{grid}'
        lab = f'{yr} {name} - started {start}, {fin_text(pos, status)}'
        cls = 'tick'
        attrs = 'aria-hidden="true"'
        if pos in ('1', '2', '3'):
            cls += ' is-podium'
            podiums += 1
            attrs = f'tabindex="0" role="listitem" aria-label="{lab}"'
        ticks.append(f'<span class="{cls}" style="--h:{h_for(grid)}%;--i:{i}" data-label="{lab}" {attrs}></span>')
    i += 1
ticks.append(f'<span class="tick is-pole" style="--h:100%;--i:{i}" tabindex="0" role="listitem" '
             'data-label="2026 Abu Dhabi GP - POLE POSITION, 1:23.956" aria-label="2026 Abu Dhabi Grand Prix - pole position, 1 minute 23.956"></span>')
n25 = sum(1 for t in seq if t[0] == 2025)
n26 = sum(1 for t in seq if t[0] == 2026) + 1
STRIP = f'''                <figure class="career-strip" id="careerStrip">
                    <figcaption class="cs-head">
                        <span class="cs-title">Every race of Isack Hadjar's career</span>
                        <span class="cs-sub">Bar height is his starting position &mdash; taller means further up the grid. Red marks a podium; the dotted gap is the three races he missed with a broken wrist. The last bar is Abu Dhabi.</span>
                    </figcaption>
                    <p class="cs-flag"><span>Abu Dhabi &rsquo;26 &mdash; first pole <span aria-hidden="true">&darr;</span></span></p>
                    <div class="cs-plot" role="list" aria-label="Isack Hadjar's {len(races) + 1} Grand Prix starts by starting position">
                        {''.join(ticks)}
                    </div>
                    <div class="cs-axis" aria-hidden="true"><span class="yr" style="--n:{n25}">&rsquo;25 &middot; Racing Bulls</span><span class="yr" style="--n:{n26}">&rsquo;26 &middot; Red Bull</span></div>
                    <p class="cs-tip" id="csTip" role="status" aria-live="polite">Hover or focus a bar to see the race</p>
                    <div class="cs-ledger">
                        <span><b class="n" data-count="43">43</b> starts without a pole</span>
                        <span><b class="n">P3</b> best qualifying before today &mdash; three times in 2026</span>
                        <span><b class="n">{podiums}</b> podiums</span>
                    </div>
                </figure>'''
assert podiums == 4, podiums

# ------------------------------------------------------------------ Q3 (top four; times 2-3 derived from reported gaps)
q3 = [('1', 'Isack Hadjar', 'Red Bull', 'var(--team-redbull)', '1:23.956', None),
      ('2', 'Kimi Antonelli', 'Mercedes', 'var(--team-mercedes)', '1:24.073', 0.117),
      ('3', 'George Russell', 'Mercedes', 'var(--team-mercedes)', '1:24.160', 0.204),
      ('4', 'Max Verstappen', 'Red Bull', 'var(--team-redbull)', '1:24.164', 0.208)]
rows = []
for pos, drv, team, col, t, gap in q3:
    if gap is None:
        rows.append(f'''<tr class="is-pole" style="--team:{col}">
                                <td class="rank">{pos}</td>
                                <td class="driver">{drv}</td>
                                <td class="team">{team}</td>
                                <td class="time">{t}</td>
                                <td class="gapcell is-pole-gap"><span class="gapnum">&mdash;</span></td>
                            </tr>''')
    else:
        rows.append(f'''<tr style="--team:{col}">
                                <td class="rank">{pos}</td>
                                <td class="driver">{drv}</td>
                                <td class="team">{team}</td>
                                <td class="time">{t}</td>
                                <td class="gapcell"><span class="gapbar"><i style="--s:{gap / 0.208:.3f}"></i></span><span class="gapnum">+{gap:.3f}</span></td>
                            </tr>''')
Q3 = f'''                    <div class="table-wrap">
                    <table class="q3-table" id="q3Table">
                        <caption class="sr-only">Front two rows, 2026 Abu Dhabi Grand Prix qualifying</caption>
                        <thead>
                            <tr><th scope="col">Pos</th><th scope="col">Driver</th><th scope="col">Team</th><th scope="col">Q3 time</th><th scope="col">Gap to pole</th></tr>
                        </thead>
                        <tbody>
                            {''.join(rows)}
                        </tbody>
                    </table>
                    </div>'''

# ------------------------------------------------------------------ youngest first-time polesitters
young = [('Kimi Antonelli', 19, 202, '2026 Chinese GP'), ('Sebastian Vettel', 21, 73, '2008 Italian GP'),
         ('Charles Leclerc', 21, 166, '2019 Bahrain GP'), ('Fernando Alonso', 21, 237, '2003 Malaysian GP'),
         ('Max Verstappen', 21, 308, '2019 Hungarian GP'), ('Lando Norris', 21, 317, '2021 Russian GP'),
         ('Lance Stroll', 22, 17, '2020 Turkish GP'), ('Isack Hadjar', 22, 68, '2026 Abu Dhabi GP'),
         ('Rubens Barrichello', 22, 97, '1994 Belgian GP'), ('Lewis Hamilton', 22, 154, '2007 Canadian GP')]
mx = max(y * 365.25 + d for _, y, d, _ in young)
yrows = []
for k, (n, y, d, where) in enumerate(young):
    hi = ' is-hi' if n == 'Isack Hadjar' else ''
    yrows.append(f'''<li class="wait-row{hi}" style="--s:{(y * 365.25 + d) / mx:.4f};--i:{k}">
                            <span class="w-name">{k + 1}. {n}</span>
                            <span class="w-track"><i></i><b class="w-num">{y}y {d}d</b></span>
                            <span class="w-where">{where}</span>
                        </li>''')
YOUNG = f'''                    <ol class="wait-chart" id="youngChart" role="list" aria-label="Youngest drivers to take a first pole position">
                        {''.join(yrows)}
                    </ol>
                    <p class="chart-note">Age on the day of a first pole position. Bar length is proportional to age.</p>'''

# ------------------------------------------------------------------ French polesitters
fr = [('Alain Prost', 33, '1981 German GP'), ('Ren&eacute; Arnoux', 18, '1979 Austrian GP'),
      ('Jacques Laffite', 7, '1976 Italian GP'), ('Jean-Pierre Jabouille', 6, '1979 South African GP'),
      ('Patrick Tambay', 5, '1983 US GP West'), ('Didier Pironi', 4, '1980 Monaco GP'),
      ('Jean-Pierre Jarier', 3, '1975 Argentine GP'), ('Jean Alesi', 3, '1994 Italian GP'),
      ('Patrick Depailler', 1, '1974 Swedish GP'), ('Pierre Gasly', 1, '2026 Italian GP'),
      ('Isack Hadjar', 1, '2026 Abu Dhabi GP')]
frows = []
for k, (n, c, first) in enumerate(fr):
    hi = ' is-hi' if '2026' in first else ''
    frows.append(f'''<li class="wait-row{hi}" style="--s:{c / 33:.4f};--i:{k}">
                            <span class="w-name">{n}</span>
                            <span class="w-track"><i></i><b class="w-num">{c}</b></span>
                            <span class="w-where">first: {first}</span>
                        </li>''')
FRENCH = f'''                    <ol class="wait-chart" id="frenchChart" role="list" aria-label="Every French driver to take a pole position, by number of poles">
                        {''.join(frows)}
                    </ol>
                    <p class="chart-note">Pole positions by French drivers, 1950&ndash;2026. Bar length is proportional to the number of poles.</p>'''

# ------------------------------------------------------------------ article body
BODY = f'''        <article class="article-full">
            <div class="article-hero">
                <div class="article-hero-bg"></div>
                <div class="container">
                    <div class="article-meta-top">
                        <span class="article-category">Qualifying</span>
                        <span class="article-date"><time datetime="2026-12-05">December 5, 2026</time></span>
                    </div>
                    <h1 class="article-title-full">{H1}</h1>
                    <p class="article-subtitle-full">Fastest in Q1, Q2 and Q3 at the season finale, Hadjar beat the new world champion by 0.117s and his own team-mate by two tenths. Three months after Pierre Gasly ended France's 29-year wait at Monza, a second French driver has his first pole.</p>
                    <div class="article-meta-footer">
                        <span class="article-author">By <a href="about.html" class="author-link">F1wow Team</a></span>
                        <span class="article-read-time">6 min read</span>
                    </div>
                </div>
            </div>

            <div class="article-content">
                <div class="article-intro">
                    <p><strong>ABU DHABI, December 5</strong> &mdash; Isack Hadjar has taken the first pole position of his Formula 1 career, lapping Yas Marina in <strong>1:23.956</strong> to beat Kimi Antonelli by <strong>0.117s</strong> at the final round of 2026. It is his 44th Grand Prix start. It is Red Bull's first pole by a driver other than Max Verstappen since Sergio P&eacute;rez at Miami in 2023, and it makes 2026 the first season since 1984 in which two different French drivers have qualified on pole.</p>
                </div>

                <div class="pole-slate">
                    <div class="ps-main">
                        <span class="ps-label">Pole position</span>
                        <span class="ps-time">1:23.956</span>
                        <span class="ps-margin">0.117s clear of Antonelli</span>
                    </div>
                    <dl class="ps-facts">
                        <div><dt>Grand Prix start</dt><dd>44th</dd></div>
                        <div><dt>Age</dt><dd>22y 68d</dd></div>
                        <div><dt>French polesitters in 2026</dt><dd>2</dd></div>
                    </dl>
                </div>

{STRIP}

                <div class="article-section">
                    <h2>Fastest in Every Session</h2>
                    <p>There was no single lap that won this. Hadjar topped <strong>Q1</strong> with a 1:24.544, 0.091s clear of Verstappen. He topped <strong>Q2</strong> with a 1:24.110 on new softs, 0.061s clear of Verstappen again. Then he opened Q3 with the 1:23.956 that stood for the rest of the session &mdash; the only lap of the day under 1:24, and initially 0.35s faster than his team-mate.</p>
                    <p>Verstappen never found an answer. "Completely no grip," he said on the radio after his first runs. His second Q2 run was spoiled when <strong>Gabriel Bortoleto</strong> stopped with a hydraulic leak and brought out the red flag, and an unsafe release by <strong>Oliver Bearman</strong>, which forced him to brake in the pit lane, is under investigation. He ends up fourth, four thousandths behind George Russell.</p>
                    <p>The late threat came from the champion. Antonelli improved on his final effort to go second, but fell 0.117s short. Behind the front two rows, Oscar Piastri was fifth, Lewis Hamilton sixth, Lando Norris seventh and Charles Leclerc eighth, with the Racing Bulls of Arvid Lindblad and Liam Lawson completing the top ten.</p>
                </div>

                <div class="article-section">
                    <h2>Abu Dhabi GP 2026 Qualifying: The Front Two Rows</h2>
{Q3}
                    <p>Pierre Gasly, Nico H&uuml;lkenberg, Franco Colapinto, Bearman, Carlos Sainz and Bortoleto went out in Q2. Alex Albon, Rafael C&acirc;mara, Fernando Alonso, Lance Stroll and both Cadillacs of Valtteri Bottas and P&eacute;rez went out in Q1.</p>
                </div>

                <div class="article-section">
                    <h2>Two French Poles in One Season, for the First Time Since 1984</h2>
                    <p>Before this year, the last French driver to start a Grand Prix from pole was <strong>Jean Alesi</strong>, at Monza in 1997. Then on September 5, <a href="gasly-maiden-pole-italian-gp-2026.html">Pierre Gasly took a maiden pole at Monza</a> after 190 races without one. Three months later Hadjar has done the same, which means France has gone from 29 years without a pole to two first-time polesitters in a single season.</p>
                    <p>The last time two different French drivers took pole in the same year was <strong>1984</strong>, when Alain Prost and Patrick Tambay did it. That was the end of an extraordinary run: every season from 1979 to 1984 had at least two French polesitters, and 1980 had four. Hadjar is only the <strong>11th French driver</strong> ever to qualify fastest.</p>
{FRENCH}
                    <p>There is a link between the two poles beyond the flag. Hadjar was not in a car at Monza when Gasly took his: he was at home, recovering from a broken wrist.</p>
                </div>

                <div class="article-section">
                    <h2>From a Broken Wrist to the Front of the Grid</h2>
                    <p>Hadjar fractured his wrist in training during the summer break and missed three races: <strong>Zandvoort, Monza and Madrid</strong>. Liam Lawson took his Red Bull seat for all three. When he came back at Baku, he qualified fourth and finished third. He has since added a podium in Brazil, to go with the one he was promoted to at Monaco after Gasly's penalties were reinstated.</p>
                    <p>Pole was not an obvious next step. Before today his best qualifying result was <strong>third</strong>, which he managed three times this year &mdash; in Australia, Malaysia and the United States. Verstappen still leads their 2026 qualifying head-to-head <strong>13&ndash;6</strong>; today was only the sixth time Hadjar has out-qualified him.</p>
                    <p>At 22 years and 68 days, he is the <strong>eighth-youngest driver</strong> ever to take a first pole, out of 111. The youngest is the man he beat today: Antonelli took his first pole in China this year at 19.</p>
{YOUNG}
                    <p>It also came quickly. Pole on his 44th start puts Hadjar ahead of Oscar Piastri (48), Lando Norris (53), George Russell (73) and Verstappen himself (93), though behind Charles Leclerc (23) and Antonelli (26).</p>
                </div>

                <div class="article-section">
                    <h2>A Red Bull Pole Without Verstappen</h2>
                    <p>Red Bull have now taken <strong>116 pole positions</strong>. Verstappen has 53 of them and Sebastian Vettel 44; Mark Webber has 12, Daniel Ricciardo and P&eacute;rez three each. Until today, no other Red Bull driver had taken pole since P&eacute;rez at <strong>Miami in May 2023</strong>, three and a half years and several team-mates ago.</p>
                    <p>Hadjar is also the first driver to take his maiden pole at Yas Marina. Every previous Abu Dhabi polesitter, including five-time winners Lewis Hamilton and Verstappen, already had one. He is the third first-time polesitter of 2026 after Antonelli and Gasly, and the season's seventh different polesitter &mdash; two short of the record of nine, set in 2005.</p>
                </div>

                <div class="article-section">
                    <h2>What It Means for Sunday</h2>
                    <div class="lights-out" id="lightsOut" data-start="2026-12-06T13:00:00Z">
                        <span class="lo-label">Lights out at Yas Marina</span>
                        <span class="lo-clock" id="loClock">Sunday, December 6 &mdash; 17:00 local, 18:30 IST</span>
                        <span class="lo-grid"><b>P1</b> Hadjar &middot; <b>P2</b> Antonelli &middot; <b>P3</b> Russell</span>
                    </div>
                    <p>Antonelli is already champion and Verstappen is safe in second, but the finale still settles two fights. In the constructors' championship, <strong>Red Bull and McLaren are tied on 456 points</strong> for third, so a Red Bull car on pole matters a great deal. And in the drivers' standings, Russell (282), Hamilton (275) and Norris (274) are separated by eight points for third place.</p>
                    <p>The <strong>2026 Abu Dhabi Grand Prix</strong> starts on <strong>Sunday, December 6</strong>. Session times and the result are on our <a href="race-hub.html">Race Hub</a>, the final standings will update on the <a href="championship.html">championship page</a>, and Hadjar's season is on his <a href="driver-hadjar.html">driver page</a>.</p>
                </div>
'''

a = s.index('        <article class="article-full">')
b = s.index('                <!-- Share Section -->')
s = s[:a] + BODY + '\n' + s[b:]

# share links
s = re.sub(r'(api\.whatsapp\.com/send\?text=)[^"]*', r'\g<1>Isack%20Hadjar%20takes%20his%20first%20F1%20pole%20in%20Abu%20Dhabi%20-%20https://f1wownews.com/' + SLUG, s)
s = re.sub(r'(twitter\.com/intent/tweet\?text=)[^&]*', r'\g<1>Isack%20Hadjar%20takes%20his%20first%20F1%20pole%20in%20Abu%20Dhabi', s)

# related
REL = '''                    <a href="gasly-maiden-pole-italian-gp-2026.html" class="related-card">
                        <span class="related-category">Qualifying</span>
                        <h3>190 Races: Pierre Gasly Takes His First F1 Pole at Monza</h3>
                    </a>
                    <a href="driver-hadjar.html" class="related-card">
                        <span class="related-category">Driver</span>
                        <h3>Isack Hadjar: 2026 Season Log</h3>
                    </a>
                    <a href="verstappen-error-free-streak-2026.html" class="related-card">
                        <span class="related-category">Stat Attack</span>
                        <h3>219 Races Without Crashing Alone: The Full Verstappen Record</h3>
                    </a>
                    <a href="championship.html" class="related-card">
                        <span class="related-category">Standings</span>
                        <h3>2026 Championship Standings</h3>
                    </a>
'''
ra = s.index('<div class="related-grid">') + len('<div class="related-grid">\n')
rb = s.index('                </div>\n            </div>\n        </section>', ra)
s = s[:ra] + REL + s[rb:]

# JS: entrance blocks reference new chart ids
s = s.replace("document.getElementById('waitChart')]", "document.getElementById('youngChart'), document.getElementById('frenchChart')]")
s = s.replace('<span aria-current="page">Italian GP 2026 Qualifying</span>', '<span aria-current="page">Abu Dhabi GP 2026 Qualifying</span>')

leftover = [w for w in ('Alpine</td', 'Temple of Speed', 'Colapinto down', 'IMP:WAITS') if w in s]
assert not leftover, leftover
open(ROOT + SLUG, 'w', encoding='utf-8', newline='').write(s)
print('wrote', SLUG, len(s), 'bytes; ticks', len(ticks), 'podiums', podiums)
