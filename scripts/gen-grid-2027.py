"""F1 2027 grid guide: 22 drivers, 11 teams, contract lengths.
Line-ups and contracts: Formula1.com (links in C below) and team announcements; engines and race numbers: Wikipedia entry list, numbers cross-checked
with the 2026 results. Ages, starts, titles, wins and points are computed from data/career-reference.json and data/api/2026. Run: python scripts/gen-grid-2027.py"""
import datetime
import json
import sys

sys.path.insert(0, 'E:/Insta/scripts')
import article_kit as K  # noqa: E402

SLUG = 'f1-2027-grid-drivers-teams-contracts.html'
A = 'E:/Insta/data/api/2026/'
CAR = json.load(open('E:/Insta/data/career-reference.json', encoding='utf-8'))
assert CAR['asOf'] == {'season': 2026, 'round': 23}
CAR = CAR['drivers']
DS = {s['Driver']['driverId']: s for s in json.load(open(A + 'driverstandings.json', encoding='utf-8'))['MRData']['StandingsTable']['StandingsLists'][0]['DriverStandings']}
CS = {s['Constructor']['constructorId']: s for s in json.load(open(A + 'constructorstandings.json', encoding='utf-8'))['MRData']['StandingsTable']['StandingsLists'][0]['ConstructorStandings']}
NUM26 = {}
for r in json.load(open(A + 'results.json', encoding='utf-8'))['MRData']['RaceTable']['Races']:
    for x in r['Results']:
        NUM26.setdefault(x['Driver']['driverId'], int(x['number']))
OPENER = datetime.date(2027, 3, 14)
F1 = 'https://www.formula1.com/en/latest/article/'
C = {'grid': F1 + '2027-f1-line-ups-confirmed-in-full-who-is-on-the-grid-for-next-season.4CSw0BzYUotJ459iJ8jEGX',
     'deals': F1 + 'f1-driver-contracts-from-max-verstappen-to-lewis-hamilton-how-long-do-the-drivers-current-deals-last.4ub4xFggoaKgzMCTZhdSXw',
     'bearman': F1 + 'analysis-why-bearmans-new-haas-deal-took-so-long-to-get-over-the-line.M0No4qdgSUFPFMgGKkNKv',
     'camara': F1 + 'exclusive-we-see-huge-potential-komatsu-explains-haas-camara-signing-and-whos-likely-to-partner-him.1UnMir55PpgFWVwqGsny4k',
     'bottas': F1 + 'cadillac-confirm-bottas-will-remain-with-the-team-in-2027.2FzTQfliXlMixOPFUMpPB4',
     'aston': F1 + 'alonso-and-stroll-to-stay-at-aston-martin-in-2027-as-team-confirm-unchanged-line-up.7xg2Sct45vzW92UaiE8YXR',
     'ferrari': F1 + 'ferrari-name-key-qualities-required-for-new-team-principal.3em0QYxwGAoJ9fRkTkANBe'}
link = lambda k, t: f'<a href="{C[k]}" target="_blank" rel="noopener">{t}</a>'  # noqa: E731

# team id, name, engine, colour (lifted for dark background), [(driver id, name, number)]
TEAMS = [('mercedes', 'Mercedes', 'Mercedes', '#27F4D2', [('antonelli', 'Kimi Antonelli', 12), ('russell', 'George Russell', 63)]),
         ('ferrari', 'Ferrari', 'Ferrari', '#FF5A6E', [('hamilton', 'Lewis Hamilton', 44), ('leclerc', 'Charles Leclerc', 16)]),
         ('red_bull', 'Red Bull', 'Red Bull Ford', '#6FA0F0', [('max_verstappen', 'Max Verstappen', 3), ('hadjar', 'Isack Hadjar', 6)]),
         ('mclaren', 'McLaren', 'Mercedes', '#FF9A2E', [('norris', 'Lando Norris', 4), ('piastri', 'Oscar Piastri', 81)]),
         ('rb', 'Racing Bulls', 'Red Bull Ford', '#9DB4FF', [('lawson', 'Liam Lawson', 30), ('arvid_lindblad', 'Arvid Lindblad', 41)]),
         ('alpine', 'Alpine', 'Mercedes', '#FF87BC', [('gasly', 'Pierre Gasly', 10), ('colapinto', 'Franco Colapinto', 43)]),
         ('haas', 'Haas', 'Ferrari', '#D5D9DC', [('bearman', 'Oliver Bearman', 87), ('rafael_camara', 'Rafael C&acirc;mara', 50)]),
         ('audi', 'Audi', 'Audi', '#FF7A66', [('hulkenberg', 'Nico H&uuml;lkenberg', 27), ('bortoleto', 'Gabriel Bortoleto', 5)]),
         ('williams', 'Williams', 'Mercedes', '#64C4FF', [('sainz', 'Carlos Sainz', 55), ('albon', 'Alexander Albon', 23)]),
         ('aston_martin', 'Aston Martin', 'Honda', '#3CC79A', [('alonso', 'Fernando Alonso', 14), ('stroll', 'Lance Stroll', 18)]),
         ('cadillac', 'Cadillac', 'Ferrari', '#E3C77A', [('perez', 'Sergio P&eacute;rez', 11), ('bottas', 'Valtteri Bottas', 77)])]
assert [int(CS[t[0]]['position']) for t in TEAMS] == list(range(1, 12))
DR = {d: dict(name=n, num=k, team=t[1], col=t[3]) for t in TEAMS for d, n, k in t[4]}
assert len(DR) == 22
changed = {d: (NUM26[d], v['num']) for d, v in DR.items() if NUM26[d] != v['num']}
assert changed == {'norris': (1, 4), 'rafael_camara': (51, 50)}, changed
for d, v in DR.items():
    b = datetime.date.fromisoformat(DS[d]['Driver']['dateOfBirth'])
    v.update(born=b, age=OPENER.year - b.year - ((OPENER.month, OPENER.day) < (b.month, b.day)), starts=CAR[d][1], wins=CAR[d][2], titles=CAR[d][5], pts=float(DS[d]['points']))

# contracts: last season known, kind: 'sure' = team or Formula1.com states it, 'rep' = reported, 'open' = confirmed for 2027, length not published
DEAL = [('max_verstappen', 2030, 'sure', 'to the end of 2030'), ('norris', 2030, 'sure', 'at least 2030'), ('perez', 2029, 'sure', 'at least 2029'), ('gasly', 2028, 'sure', 'at least 2028'),
        ('leclerc', 2028, 'rep', 'beyond 2028, reported'), ('piastri', 2028, 'rep', 'to 2028, reported'), ('sainz', 2028, 'rep', 'to 2028, reported'), ('rafael_camara', 2028, 'rep', 'to 2028, reported'), ('bearman', 2028, 'rep', '2028 with conditions'),
        ('albon', 2027, 'sure', 'ends after 2027'), ('hamilton', 2027, 'sure', 'ends after 2027')] + \
       [(d, 2027, 'open', 'length not published') for d in ('antonelli', 'russell', 'hadjar', 'lawson', 'arvid_lindblad', 'colapinto', 'hulkenberg', 'bortoleto', 'alonso', 'stroll', 'bottas')]
assert sorted(x[0] for x in DEAL) == sorted(DR)
LONG = [d for d, y, *_ in DEAL if y > 2027]
assert len(LONG) == 9 and 'antonelli' not in LONG

champs = [d for d in DR if DR[d]['titles']]
winners = [d for d in DR if DR[d]['wins']]
titles = sum(DR[d]['titles'] for d in DR)
assert (len(champs), titles, len(winners)) == (5, 15, 12)
pair = {t[1]: sum(DR[d]['starts'] for d, *_ in t[4]) for t in TEAMS}
most, least = max(pair, key=pair.get), min(pair, key=pair.get)
assert most == 'Aston Martin' and least == 'Haas' and sorted(pair.values())[1] > pair['Haas']
old, young = max(DR, key=lambda d: DR[d]['age']), max(DR, key=lambda d: DR[d]['born'])
assert old == 'alonso' and young == 'arvid_lindblad' and (DR['bearman']['born'] - DR['rafael_camara']['born']).days == 3
assert DR['bearman']['age'] + DR['rafael_camara']['age'] < DR['alonso']['age']

CSS = '''
.g27-f{display:flex;flex-wrap:wrap;gap:8px;margin:18px 0 14px}
.g27-f button{font:600 1rem/1 'Barlow Condensed',sans-serif;padding:12px 14px;min-height:44px;color:#fff;background:transparent;border:1px solid rgba(255,255,255,.32);border-radius:6px;cursor:pointer}
.g27-f button[aria-pressed="true"]{background:#fff;color:#15151e;border-color:#fff}
.g27-f button:focus-visible{outline:2px solid #fff;outline-offset:3px}
.g27{list-style:none;margin:0;padding:0}
.g27>li{display:grid;grid-template-columns:132px minmax(0,1fr) minmax(0,1fr);gap:10px;align-items:stretch;padding:8px 0;border-top:1px solid rgba(255,255,255,.1)}
.g27-t{align-self:center;font:700 1.25rem/1.1 'Barlow Condensed',sans-serif;color:#fff}
.g27-t small{display:block;margin-top:4px;font:500 .82rem/1.3 'Chakra Petch',sans-serif;color:rgba(255,255,255,.66)}
.g27-d{display:grid;grid-template-columns:58px minmax(0,1fr);align-items:center;gap:8px;padding:10px 12px;background:rgba(255,255,255,.05);border-radius:6px;transition:opacity .2s}
.g27-d b{font:800 2.1rem/1 'Barlow Condensed',sans-serif;color:var(--c);font-variant-numeric:tabular-nums}
.g27-n{font:700 1.15rem/1.15 'Barlow Condensed',sans-serif;color:#fff}
.g27-n small{display:block;margin-top:3px;font:500 .82rem/1.35 'Chakra Petch',sans-serif;color:rgba(255,255,255,.72)}
.g27-n small span{white-space:nowrap}.g27-n small span+span{margin-left:10px}
.g27-d.off{opacity:.22}
.g27-m{min-height:3.2em;margin:0 0 6px;color:rgba(255,255,255,.86)}
@media (max-width:640px){.g27>li{grid-template-columns:1fr 1fr}.g27-t{grid-column:1/-1}.g27-t small{display:inline;margin-left:8px}.g27-d{grid-template-columns:44px minmax(0,1fr);padding:10px 8px;gap:6px}.g27-d b{font-size:1.7rem}.g27-n{font-size:1.05rem}.g27-n small span{display:block}.g27-n small span+span{margin-left:0}}
.deal{margin:18px 0 6px}
.deal-h,.deal-r{display:grid;grid-template-columns:150px minmax(0,1fr);gap:12px;align-items:center}
.deal-h ol{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(4,1fr);font:600 .95rem/1 'Barlow Condensed',sans-serif;color:rgba(255,255,255,.72)}
.deal-h li{padding:0 0 8px 6px}
.deal-r{padding:5px 0;border-top:1px solid rgba(255,255,255,.08)}
.deal-n{font:700 1.08rem/1.15 'Barlow Condensed',sans-serif;color:#fff}
.deal-b{display:flex;align-items:center;gap:10px;min-height:26px}
.deal-b i{display:block;flex:0 0 calc(var(--y)*25%);height:22px;border-radius:3px;background:var(--c);box-sizing:border-box}
.deal-b i.rep{background:transparent;border:2px solid var(--c)}
.deal-b i.open{background:rgba(255,255,255,.2)}
.deal-b i.in{display:flex;align-items:center;padding:0 9px;font:600 .88rem/1 'Chakra Petch',sans-serif;font-style:normal;color:#101018;white-space:nowrap}
.deal-b i.in.rep{color:#fff}
.deal-b span{font-size:.88rem;line-height:1.2;color:rgba(255,255,255,.78)}
.deal-k{display:flex;flex-wrap:wrap;gap:6px 20px;margin:0 0 14px;font-size:.9rem;color:rgba(255,255,255,.82)}
.deal-k span::before{content:'';display:inline-block;width:22px;height:12px;margin-right:8px;border-radius:2px;vertical-align:-1px;background:#fff}
.deal-k .rep::before{background:transparent;border:2px solid #fff;box-sizing:border-box}.deal-k .open::before{background:rgba(255,255,255,.28)}
@media (max-width:640px){.deal-h,.deal-r{grid-template-columns:98px minmax(0,1fr);gap:8px}.deal-n{font-size:1rem}.deal-b i.in{font-size:.8rem;padding:0 6px}.deal-b span{font-size:.8rem}}
.mates{margin:18px 0 6px}
.mates div{padding:9px 0;border-top:1px solid rgba(255,255,255,.08)}
.article-section .mates p{max-width:none!important;display:flex;justify-content:space-between;gap:10px;margin:0 0 6px;font:700 1.08rem/1.15 'Barlow Condensed',sans-serif;color:#fff}
.mates p span:last-child{text-align:right}
.mates em{display:flex;gap:3px;height:14px}
.mates i{display:block;background:var(--c);border-radius:2px;min-width:0}.mates i+i{opacity:.45}
'''

plain = lambda d: DR[d]['name'].split(' ', 1)[1]  # noqa: E731
page = lambda d: None if d == 'rafael_camara' else f'driver-{d}.html'  # noqa: E731


def card(d):
    v = DR[d]
    tags = [k for k, on in (('new', d == 'rafael_camara'), ('champ', v['titles']), ('win', v['wins']), ('long', d in LONG)) if on]
    nm = f'<a href="{page(d)}">{v["name"]}</a>' if page(d) else v['name']
    return f'<div class="g27-d" style="--c:{v["col"]}" data-k="{" ".join(tags)}"><b>{v["num"]}</b><span class="g27-n">{nm}<small><span>Age {v["age"]}</span> <span>{v["starts"]} starts</span></small></span></div>'


BTN = [('all', 'All 22', 'All 22 drivers, in the order the teams finished the 2026 championship.'), ('new', 'New line-up', 'One driver: Rafael C&acirc;mara, who replaces Esteban Ocon at Haas.'),
       ('champ', 'World champions', f'{len(champs)} champions with {titles} titles between them: Hamilton 7, Verstappen 4, Alonso 2, Norris 1 and Antonelli 1.'),
       ('win', 'Race winners', f'{len(winners)} of the 22 have won a Grand Prix.'), ('long', 'Deal past 2027', f'{len(LONG)} drivers have a deal known or reported to run past the end of 2027.')]
assert {d: DR[d]['titles'] for d in champs} == {'hamilton': 7, 'max_verstappen': 4, 'alonso': 2, 'norris': 1, 'antonelli': 1}
GRID = ('<div id="grid27"><div class="g27-f" role="group" aria-label="Highlight drivers">' + ''.join(f'<button type="button" data-f="{k}" aria-pressed="{"true" if k == "all" else "false"}" data-m="{m}">{t}</button>' for k, t, m in BTN)
        + f'</div><p class="g27-m" id="g27m" aria-live="polite">{BTN[0][2]}</p><ul class="g27">' + ''.join(f'<li><span class="g27-t">{t[1]}<small>{t[2]} engine</small></span>{"".join(card(d) for d, *_ in t[4])}</li>' for t in TEAMS)
        + '</ul></div>')


def row(d, y, kind, text):
    k = y - 2026
    bar = f'<i class="in {kind}" style="--y:{k}">{text}</i>' if k > 1 else f'<i class="{kind}" style="--y:{k}"></i><span>{text}</span>'
    return f'<div class="deal-r" style="--c:{DR[d]["col"]}"><span class="deal-n">{plain(d)}</span><div class="deal-b">{bar}</div></div>'


DEALS = ('<div class="deal" id="deals"><p class="deal-k"><span>Stated by the team or Formula1.com</span><span class="rep">Reported</span><span class="open">Confirmed for 2027, length not published</span></p>'
         '<div id="dealsTop"><div class="deal-h"><span></span><ol><li>2027</li><li>2028</li><li>2029</li><li>2030</li></ol></div>' + ''.join(row(*x) for x in DEAL[:9]) + '</div>' + ''.join(row(*x) for x in DEAL[9:]) + '</div>')
assert {x[0] for x in DEAL[:9]} == set(LONG)   # homepage picture = the nine with a deal past 2027

g = lambda x: f'{x:g}'  # noqa: E731
mates = [(t, sorted((d for d, *_ in t[4]), key=lambda d: -DR[d]['pts'])) for t in TEAMS if t[0] not in ('haas', 'cadillac')]
MATES = '<div class="mates" id="mates">' + ''.join(
    f'<div style="--c:{t[3]}"><p><span>{plain(a)} {g(DR[a]["pts"])}</span><span>{g(DR[b]["pts"])} {plain(b)}</span></p><em><i style="flex:{g(DR[a]["pts"])}"></i><i style="flex:{g(DR[b]["pts"])}"></i></em></div>' for t, (a, b) in mates) + '</div>'
P = {d: DR[d]['pts'] for d in DR}
assert (P['hamilton'] - P['leclerc'], P['antonelli'] - P['russell'], P['max_verstappen'], P['hadjar'], P['stroll'], P['perez'], P['bottas'], P['rafael_camara']) == (21, 148, 341, 130, 0, 0, 0, 0)
assert min((P[a] - P[b], t[1]) for t, (a, b) in mates)[1] == 'Audi' and P['hulkenberg'] == 14 and P['bortoleto'] == 15

JS = '''(function(){var r=document.getElementById('grid27');if(!r)return;var b=r.querySelectorAll('button'),d=r.querySelectorAll('.g27-d'),m=document.getElementById('g27m');
b.forEach(function(x){x.addEventListener('click',function(){var f=x.dataset.f;b.forEach(function(y){y.setAttribute('aria-pressed',y===x)});d.forEach(function(c){c.classList.toggle('off',f!=='all'&&c.dataset.k.split(' ').indexOf(f)<0)});m.textContent=x.dataset.m})})})();'''

H1 = 'F1 2027 Grid: All 22 Drivers, and the 13 Who May Need a New Deal'
a = K.Article(SLUG)
a.meta(title='F1 2027 Grid: All 22 Drivers, Teams and Contracts', h1=H1,
       desc='The full F1 2027 grid: every team, driver, race number and engine, how long each contract runs, and the one new line-up, at Haas.',
       date='2027-01-02', crumb='2027 Grid and Contracts', event='2027 Formula 1 season')
a.accent('#FF9A2E').css(CSS)
a.body(
    K.hero('Guide', '2027-01-02', 'January 2, 2027', H1, 'Ten of the eleven teams kept both drivers. The quiet winter may not last: only nine drivers are known or reported to have a contract beyond this season.', 5)
    + K.intro('January 2', f'The 2027 Formula 1 grid is {link("grid", "complete")}, and it looks very familiar. Ten of the eleven teams start the season with the same two drivers as last year. The exception is Haas, where Brazil&rsquo;s '
              '<strong>Rafael C&acirc;mara</strong> takes the seat Esteban Ocon held. Here is everyone who will race, and how long each deal is known to last.')
    + K.section('The full 2027 grid', 'Teams are in the order they finished the 2026 championship. Pick a button to highlight a group.', GRID,
                K.note('Ages on March 14, the day of the first race. Starts are career Grand Prix starts to the end of 2026. Engines and race numbers follow the published entry list.'),
                'Two numbers change. Lando Norris ran number 1 last year as the reigning champion and goes back to 4. Kimi Antonelli, the new champion, is listed with his usual 12, so no car carries the number 1. '
                'C&acirc;mara moves to 50, after using 51 as a stand-in.')
    + K.section('The one new line-up: Haas', f'Haas {link("camara", "signed C&acirc;mara in October")} for 2027 and ended up needing him early. The team replaced Ocon during the Mexico City Grand Prix weekend and released him after it. Reserve driver Ryo Hirakawa raced there, and C&acirc;mara took over for the last four races. C&acirc;mara did not score in them.',
                'His junior record explains the move. He won the Formula Regional European title in 2024 and the Formula 3 title in 2025, and he was leading Formula 2 when Haas called him up.',
                f'He and Oliver Bearman were born three days apart in May 2005. They bring {pair["Haas"]} Grand Prix starts between them, the fewest of any team. Aston Martin has the most: Fernando Alonso and Lance Stroll have {pair["Aston Martin"]}. '
                f'Alonso will be {DR["alonso"]["age"]} at the first race, older than both Haas drivers added together.')
    + K.section('Whose contract runs out?', f'This is where 2027 gets interesting. Max Verstappen and Norris are {link("deals", "tied to their teams until 2030")}, and Sergio P&eacute;rez to Cadillac until at least 2029. For most of the others, this season is as far as we can see.', DEALS,
                K.note('&ldquo;Reported&rdquo; means the end date comes from media reports, not from the team. Leclerc&rsquo;s deal runs beyond 2028 according to Formula1.com, and The Race lists it as running past 2030. Formula1.com believes Bearman&rsquo;s covers 2028 only under certain conditions; other outlets list 2027. Contracts can also include options and exit clauses that are not public.'),
                f'Two names stand out. Lewis Hamilton is {link("bearman", "signed to the end of 2027")}, according to Formula1.com, which also says he has hinted he wants to stay. Several reports say he has an option for 2028. Bearman is part of Ferrari&rsquo;s junior programme and hopes to race there one day.',
                f'The other is Antonelli. Formula1.com lists him for a third season at Mercedes, but the length of the champion&rsquo;s deal has not been published. The same goes for George Russell, who said last season that his contract is &ldquo;a multi-year deal&rdquo; without giving an end date. At Cadillac, Valtteri Bottas {link("bottas", "needed an option to be activated")} to get a second year.')
    + K.section('The team-mate battles that carry on', 'Nine of the pairs that stay together scored points in 2026. The bars show how they split them.', MATES,
                K.note('Championship points in 2026, sprints included. Lawson drove three races for Red Bull while Hadjar was injured, and those points count here. Cadillac is left out because neither driver scored.'),
                f'At Ferrari, Hamilton finished only {g(P["hamilton"] - P["leclerc"])} points ahead of Leclerc after 23 races. At Mercedes, Antonelli beat Russell by {g(P["antonelli"] - P["russell"])}. You can compare any two drivers race by race in our <a href="compare.html">head-to-head tool</a>.')
    + K.section('One seat is still empty', f'It is not in a car. Fred Vasseur {link("ferrari", "resigned as Ferrari team principal")} in December, and chief executive Benedetto Vigna is filling in. Ferrari had not named a successor as of January 2.',
                '<p>The drivers get their first proper run at the <a href="f1-2027-pre-season-guide-launches-testing-opener.html">Bahrain test on February 24&ndash;27</a>, in cars built to the <a href="f1-2027-engine-rules-explained.html">adjusted 2027 engine rules</a>. The first race is on <a href="calendar.html">March 14</a>.</p>')
    + K.end_content())
a.related([('f1-2027-pre-season-guide-launches-testing-opener.html', 'Guide', 'F1 2027 Pre-Season Guide: Launches, Testing and the Opener'),
           ('f1-2027-engine-rules-explained.html', 'Explainer', 'F1 2027 Engine Rules Explained: More Engine, Less Electric'),
           ('f1-2026-season-review-antonelli-title-in-numbers.html', 'Season Review', 'Antonelli&rsquo;s Title Year: The 2026 F1 Season in Numbers'),
           ('f1-quiz.html', 'Quiz', 'Today&rsquo;s F1 Quiz: Five Tricky Questions')])
a.share('The full F1 2027 grid: 22 drivers, one new line-up, and who is out of contract next.')
a.js(JS)
a.write()
K.add_to_manifest({'slug': SLUG, 'title': 'F1 2027 Grid: All 22 Drivers, Teams and Contracts', 'featuredTitle': H1,
                   'excerpt': 'Ten of the eleven teams kept both drivers for 2027. But only nine of the 22 are known or reported to have a contract beyond this season, and the world champion is not one of them.',
                   'date': '2027-01-02', 'category': 'news', 'label': 'Guide', 'event': '2027 Grid', 'visualSelector': '#dealsTop',
                   'visualAlt': 'Chart of the nine Formula 1 drivers with a deal known or reported to run past 2027: Verstappen and Norris to 2030, Perez to 2029, and Gasly, Leclerc, Piastri, Sainz, Camara and Bearman to 2028'})
