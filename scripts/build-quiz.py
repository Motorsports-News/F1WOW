"""build-quiz.py - data/quiz.json: thirty days of questions for f1-quiz.html.

Answers are computed from the official results (quiz_facts.py, data/api/2026, 2025 podiums); every data clue has a check
that stops the build when it is wrong. Clues marked None (life stories) were checked by hand against Wikipedia.
Days already published keep their place: the first three days live in scripts/quiz-first-days.json. Add new days at the end."""
import collections
import json
import random
import re
import sys
import urllib.parse

from quiz_facts import BY, D, DEBUT, ID, NAME, POLEGRID, TABLE, TEAMS, TITLES, WINS, count
from season import ROOT

sys.stdout.reconfigure(encoding='utf-8')
R = random.Random(2027)
WIKI = 'https://en.wikipedia.org/wiki/'
wiki = lambda title, label=None: [f'{label or title}, Wikipedia', WIKI + urllib.parse.quote(title.replace(' ', '_'), safe="_(),'")]
ID.update({'Kimi Antonelli': ID['Andrea Kimi Antonelli'], 'Juan Manuel Fangio': ID['Juan Fangio'], 'Carlos Sainz': 'sainz'})
i_ = lambda n: ID[n]
last = lambda n: {'Elio de Angelis': 'de Angelis', 'Nico Rosberg': 'Nico Rosberg', 'Keke Rosberg': 'Keke Rosberg', 'Ralf Schumacher': 'Ralf Schumacher',
                  'Michael Schumacher': 'Michael Schumacher', 'Damon Hill': 'Damon Hill', 'Graham Hill': 'Graham Hill', 'Phil Hill': 'Phil Hill',
                  'Gilles Villeneuve': 'Gilles Villeneuve', 'Jacques Villeneuve': 'Jacques Villeneuve'}.get(n, n.split()[-1])
times = lambda n: {1: 'once', 2: 'twice'}.get(n, f'{num(n)} times')
cap = lambda t: t[0].upper() + t[1:]
nth = lambda n: f"{n}{'th' if 10 < n % 100 < 14 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')}"
num = lambda n: ['no', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten'][n] if n <= 10 else str(n)
joined = lambda a: a[0] if len(a) == 1 else ', '.join(a[:-1]) + ' and ' + a[-1]


def options(right, wrong):
    o = [right] + list(wrong)
    assert len(set(o)) == 4, o
    R.shuffle(o)
    return o, o.index(right)


# ------------------------------------------------------------------ 1 tracks
CIRC = {'Melbourne': ('albert_park', 'Albert Park in Melbourne', 'Albert Park Circuit'), 'Shanghai': ('shanghai', 'Shanghai in China', 'Shanghai International Circuit'),
        'Suzuka': ('suzuka', 'Suzuka in Japan, the only figure of eight in Formula 1', 'Suzuka Circuit'), 'Sakhir': ('bahrain', 'Sakhir in Bahrain', 'Bahrain International Circuit'),
        'Jeddah': ('jeddah', 'Jeddah in Saudi Arabia', 'Jeddah Corniche Circuit'), 'Miami': ('miami', 'Miami', 'Miami International Autodrome'),
        'Imola': ('imola', 'Imola in Italy', 'Imola Circuit'), 'Monaco': ('monaco', 'Monaco', 'Circuit de Monaco'),
        'Barcelona': ('catalunya', 'Barcelona', 'Circuit de Barcelona-Catalunya'), 'Montreal': ('villeneuve', 'Montreal', 'Circuit Gilles Villeneuve'),
        'Spielberg': ('red_bull_ring', 'Spielberg in Austria', 'Red Bull Ring'), 'Silverstone': ('silverstone', 'Silverstone', 'Silverstone Circuit'),
        'Spa': ('spa', 'Spa in Belgium', 'Circuit de Spa-Francorchamps'), 'Zandvoort': ('zandvoort', 'Zandvoort in the Netherlands', 'Circuit Zandvoort'),
        'Monza': ('monza', 'Monza in Italy', 'Monza Circuit'), 'Singapore': ('marina_bay', 'Singapore', 'Marina Bay Street Circuit'),
        'Austin': ('americas', 'Austin in Texas', 'Circuit of the Americas'), 'Mexico City': ('rodriguez', 'Mexico City', 'Autódromo Hermanos Rodríguez'),
        'Las Vegas': ('vegas', 'Las Vegas', 'Las Vegas Strip Circuit'), 'Yas Marina': ('yas_marina', 'Yas Marina in Abu Dhabi', 'Yas Marina Circuit')}
ALL = list(CIRC) + ['Budapest', 'Interlagos', 'Lusail']
at = lambda cid: [w for w in WINS if w['cid'] == cid]
full = lambda d: {'antonelli': 'Kimi Antonelli', 'fangio': 'Juan Manuel Fangio'}.get(d, NAME[d])
RES = json.load(open(ROOT + 'data/api/2026/results.json', encoding='utf-8'))['MRData']['RaceTable']['Races']
F1 = 'https://www.formula1.com/en/results/{}/races/{}/race-result'
URL26 = dict(zip([1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23],
                 '1279/australia 1280/china 1281/japan 1284/miami 1285/canada 1286/monaco 1287/barcelona-catalunya 1288/austria 1289/great-britain 1290/belgium 1291/hungary 1292/netherlands 1293/italy 1294/spain 1295/azerbaijan 1308/bahrain 1296/singapore 1297/united-states 1298/mexico 1299/brazil 1300/las-vegas 1301/qatar 1302/abu-dhabi'.split()))


def track(name):
    cid, where, page = CIRC[name]
    w = at(cid)
    top = collections.Counter(x['d'] for x in w).most_common(2)
    why = f"{where}. " + (f"{full(top[0][0])} has won here {times(top[0][1])}, more than anyone else." if top[0][1] > top[1][1] and top[0][1] > 1
                          else f"The first world championship race here was in {w[0]['y']}, won by {full(w[0]['d'])}.")
    o, a = options(name, R.sample([x for x in ALL if x != name], 3))
    return {'type': 'track', 'track': name, 'q': 'Which circuit is this?', 'options': o, 'answer': a, 'why': why, 'src': wiki(page)}


def track_winner(name):
    cid, where, _ = CIRC[name]
    r = next(r for r in RES if r['Circuit']['circuitId'] == cid)
    d = r['Results'][0]['Driver']['driverId']
    pool = [x for x in ('antonelli', 'max_verstappen', 'norris', 'russell', 'leclerc', 'hamilton') if x != d]
    o, a = options(full(d), [full(x) for x in R.sample(pool, 3)])
    return {'type': 'track', 'track': name, 'q': 'Who won on this track in 2026?', 'options': o, 'answer': a,
            'why': f"This is {where}. {full(d)} won here in 2026 after starting {nth(int(r['Results'][0]['grid'])) if r['Results'][0]['grid'] != '1' else 'on pole'}.",
            'src': ['Race result, Formula1.com', F1.format(2026, URL26[int(r['round'])])]}


TRACKS = [track(n) for n in ('Monza', 'Singapore', 'Melbourne', 'Spa', 'Jeddah', 'Silverstone', 'Austin', 'Suzuka', 'Imola', 'Miami', 'Zandvoort', 'Montreal', 'Shanghai')]
TRACKS += [track_winner('Melbourne'), track('Mexico City'), track('Monaco'), track_winner('Singapore'), track('Yas Marina'), track_winner('Silverstone'), track('Spielberg'),
           track('Las Vegas'), track_winner('Zandvoort'), track('Barcelona'), track_winner('Suzuka'), track('Sakhir'), track_winner('Montreal'), track_winner('Spa')]

# ------------------------------------------------------------------ 2 odd one out
TN = {'mclaren': 'McLaren', 'benetton': 'Benetton', 'renault': 'Renault', 'williams': 'Williams', 'red_bull': 'Red Bull', 'ferrari': 'Ferrari', 'mercedes': 'Mercedes',
      'team_lotus': 'Lotus', 'ligier': 'Ligier', 'jordan': 'Jordan', 'tyrrell': 'Tyrrell'}


def odd(kind, param, three, out):
    ids, o_ = [i_(n) for n in three], i_(out)
    src = wiki('List of Formula One Grand Prix winners', 'Grand Prix winners')
    if kind == 'team':
        n = [sum(w['t'] == param for w in BY[d]) for d in ids]
        yrs = sorted({y for y, t, _ in TEAMS[o_] if t == param})
        assert all(n) and yrs and not any(w['t'] == param for w in BY[o_]), (param, out, n, yrs)
        q = f'Three of them won a race for {TN[param]}. Who never did?'
        when = f'in {yrs[0]}' if len(yrs) == 1 else f'between {yrs[0]} and {yrs[-1]}' if len(yrs) > 2 else f'in {yrs[0]} and {yrs[1]}'
        why = f"{last(out)} drove for {TN[param]} {when}, but never won for the team. " + joined([f'{last(a)} won {num(k)}' for a, k in zip(three, n)]) + '.'
        src = wiki({'Carlos Sainz': 'Carlos Sainz Jr.'}.get(out, out))
    elif kind == 'gp':
        n = [[w['y'] for w in BY[d] if w['gp'] == param + ' Grand Prix'] for d in ids]
        assert all(n) and not any(w['gp'] == param + ' Grand Prix' for w in BY[o_]), (param, out, n)
        q = f'Three of them won the {param} Grand Prix. Who never did?'
        why = f"{out} never won it. " + joined([f'{last(a)} did in {k[0]}' if len(k) == 1 else f'{last(a)} did {times(len(k))}' for a, k in zip(three, n)]) + '.'
        src = wiki(f'{param} Grand Prix')
    elif kind == 'one':
        assert all(count(d) == 1 for d in ids) and count(o_) > 1
        q = 'Three of them won exactly one Grand Prix. Who won more?'
        why = f"{last(out)} won {num(count(o_))}. " + joined([f"{last(a)} won only in {BY[i_(a)][0]['gp'].replace(' Grand Prix', '')} {BY[i_(a)][0]['y']}" for a in three]).replace('Hungarian', 'Hungary').replace('Canadian', 'Canada').replace('Japanese', 'Japan').replace('Italian', 'Italy') + '.'
    elif kind == 'champ':
        n = [[t[0] for t in TITLES[d] if t[1] == param] for d in ids]
        yrs = sorted({y for y, t, _ in TEAMS[o_] if t == param})
        assert all(n) and yrs and not any(t[1] == param for t in TITLES.get(o_, [])), (param, out, n)
        q = f'Three of them won the title with {TN[param]}. Who did not?'
        why = f"{last(out)} raced for {TN[param]} from {yrs[0]} to {yrs[-1]} but was champion elsewhere. " + joined([f'{last(a)} won it in {k[0]}' for a, k in zip(three, n)]) + '.'
        src = wiki("List of Formula One World Drivers' Champions", 'World champions')
        assert all(len(k) == 1 or a == 'Mika Häkkinen' for a, k in zip(three, n))
        why = why.replace('Häkkinen won it in 1998', 'Häkkinen won it in 1998 and 1999')
    elif kind == 'nochamp':
        assert not any(d in TITLES for d in ids) and o_ in TITLES
        q = 'Three of them never became champion. Who did?'
        why = f"{out} was champion in {TITLES[o_][0][0]} with {param}. " + joined([f'{last(a)} won {count(i_(a))} races' for a in three]) + ', but no title.'
        src = wiki("List of Formula One World Drivers' Champions", 'World champions')
    else:
        assert all(d in TITLES for d in ids) and o_ not in TITLES
        q = 'Three of them were world champions. Who never was?'
        why = f"{out} won {num(count(o_))} races but no title. " + joined([f'{last(a)} was champion in {TITLES[i_(a)][0][0]}' for a in three]) + '.'
        src = wiki("List of Formula One World Drivers' Champions", 'World champions')
    why = '. '.join(cap(x) for x in why.split('. '))
    o, a = options(out, three)
    return {'type': 'odd', 'q': q, 'options': o, 'answer': a, 'why': why, 'src': src}


ODD = [odd(*x) for x in [
    ('team', 'mercedes', ['Valtteri Bottas', 'Nico Rosberg', 'George Russell'], 'Michael Schumacher'),
    ('gp', 'Monaco', ['Stirling Moss', 'Jackie Stewart', 'Niki Lauda'], 'Jim Clark'),
    ('team', 'red_bull', ['Mark Webber', 'Sergio Pérez', 'Daniel Ricciardo'], 'David Coulthard'),
    ('one', 0, ['Olivier Panis', 'Alessandro Nannini', 'Pierre Gasly'], 'Thierry Boutsen'),
    ('team', 'williams', ['David Coulthard', 'Heinz-Harald Frentzen', 'Thierry Boutsen'], 'Jenson Button'),
    ('champ', 'ferrari', ['Jody Scheckter', 'Kimi Räikkönen', 'John Surtees'], 'Fernando Alonso'),
    ('gp', 'Brazilian', ['Mika Häkkinen', 'Jenson Button', 'Jacques Villeneuve'], 'Rubens Barrichello'),
    ('team', 'mclaren', ['David Coulthard', 'Heikki Kovalainen', 'Daniel Ricciardo'], 'Sergio Pérez'),
    ('gp', 'Japanese', ['Alessandro Nannini', 'Riccardo Patrese', 'Rubens Barrichello'], 'Alain Prost'),
    ('team', 'benetton', ['Alessandro Nannini', 'Johnny Herbert', 'Gerhard Berger'], 'Jean Alesi'),
    ('nochamp', 'Brabham', ['Stirling Moss', 'Jacky Ickx', 'Carlos Reutemann'], 'Denny Hulme'),
    ('gp', 'Belgian', ['Felipe Massa', 'Daniel Ricciardo', 'Jenson Button'], 'Fernando Alonso'),
    ('team', 'team_lotus', ['Elio de Angelis', 'Gunnar Nilsson', 'Ayrton Senna'], 'Nigel Mansell'),
    ('gp', 'Italian', ['Pierre Gasly', 'Johnny Herbert', 'Heinz-Harald Frentzen'], 'Mika Häkkinen'),
    ('team', 'renault', ['Jarno Trulli', 'Giancarlo Fisichella', 'René Arnoux'], 'Heikki Kovalainen'),
    ('one', 0, ['Esteban Ocon', 'Robert Kubica', 'Heikki Kovalainen'], 'Heinz-Harald Frentzen'),
    ('gp', 'British', ['Jo Siffert', 'Johnny Herbert', 'Carlos Sainz'], 'Nelson Piquet'),
    ('team', 'jordan', ['Damon Hill', 'Heinz-Harald Frentzen', 'Giancarlo Fisichella'], 'Ralf Schumacher'),
    ('champ', 'mclaren', ['James Hunt', 'Mika Häkkinen', 'Lewis Hamilton'], 'Kimi Räikkönen'),
    ('gp', 'Canadian', ['Jean Alesi', 'Thierry Boutsen', 'Robert Kubica'], 'David Coulthard'),
    ('team', 'ferrari', ['Patrick Tambay', 'René Arnoux', 'Michele Alboreto'], 'Stefan Johansson'),
    ('waschamp', 0, ['Alan Jones', 'Jody Scheckter', 'Phil Hill'], 'Gilles Villeneuve'),
    ('team', 'ligier', ['Olivier Panis', 'Patrick Depailler', 'Didier Pironi'], 'René Arnoux'),
    ('gp', 'Hungarian', ['Thierry Boutsen', 'Heikki Kovalainen', 'Esteban Ocon'], 'Alain Prost'),
    ('team', 'tyrrell', ['François Cevert', 'Patrick Depailler', 'Michele Alboreto'], 'Jean Alesi'),
    ('gp', 'Monaco', ['Riccardo Patrese', 'Patrick Depailler', 'David Coulthard'], 'Nigel Mansell'),
    ('team', 'mclaren', ['John Watson', 'Juan Pablo Montoya', 'Gerhard Berger'], 'Nigel Mansell')]]

# ------------------------------------------------------------------ 3 podiums
PLACE = {'Australian': 'Australia', 'Chinese': 'China', 'Japanese': 'Japan', 'Miami': 'Miami', 'Canadian': 'Canada', 'Monaco': 'Monaco', 'Barcelona': 'Barcelona', 'Austrian': 'Austria',
         'British': 'Britain', 'Belgian': 'Belgium', 'Hungarian': 'Hungary', 'Dutch': 'Netherlands', 'Italian': 'Italy', 'Spanish': 'Spain', 'Azerbaijan': 'Azerbaijan', 'Singapore': 'Singapore',
         'United States': 'United States', 'Mexico City': 'Mexico', 'Brazilian': 'Brazil', 'São Paulo': 'Brazil', 'Las Vegas': 'Las Vegas', 'Qatar': 'Qatar', 'Abu Dhabi': 'Abu Dhabi',
         'Bahrain': 'Bahrain', 'Bahrain Grand Prix in Malaysia': 'Malaysia', 'Saudi Arabian': 'Saudi Arabia', 'Emilia Romagna': 'Imola', 'German': 'Germany', 'Russian': 'Russia', 'Turkish': 'Turkey', 'European': 'Europe', 'Portuguese': 'Portugal',
         'French': 'France', 'Sakhir': 'Sakhir', 'United States Grand Prix West': 'Long Beach'}
place = lambda gp: PLACE[gp.removesuffix(' Grand Prix')]
P25 = [json.load(open(f'{D}db/2025p{k}.json', encoding='utf-8'))['RaceTable']['Races'] for k in (1, 2, 3)]
trio = lambda rows: [[x['Driver']['familyName'], int(x['grid']), x['Constructor']['constructorId']] for x in rows]
POD = {2026: {int(r['round']): (r['raceName'], trio(r['Results'][:3])) for r in RES}, 2025: {int(a['round']): (a['raceName'], trio([x['Results'][0] for x in (a, b, c)])) for a, b, c in zip(*P25)}}
URL25 = {1: '1254/australia', 5: '1258/saudi-arabia', 10: '1263/canada', 12: '1277/great-britain', 15: '1267/netherlands', 17: '1269/azerbaijan', 21: '1273/brazil', 22: '1274/las-vegas', 23: '1275/qatar'}


PIT = {(2025, 21): 'Verstappen'}


def podium(y, rd):
    gp, rows = POD[y][rd]
    assert all(g > 0 for _, g, _ in rows) and [v for v in POD[y].values()].count((gp, rows)) == 1
    assert sum([n for n, _, _ in v[1]] == [n for n, _, _ in rows] and [g for _, g, _ in v[1]] == [g for _, g, _ in rows] for v in POD[y].values()) == 1
    o, a = options(place(gp), R.sample(sorted({place(v[0]) for k, v in POD[y].items() if k != rd} - {place(gp)}), 3))
    word = lambda g: 'from pole' if g == 1 else f'from {nth(g)} on the grid'
    gain = max(rows[1:], key=lambda x: x[1])
    why = f'{rows[0][0]} won {word(rows[0][1])}.' + (f' {gain[0]} came from {nth(gain[1])} to reach the podium.' if gain[1] >= 7 else f' {rows[1][0]} was second and {rows[2][0]} third.')
    if (y, rd) in PIT:      # the results list a grid number, but the car started from the pit lane
        rows = [[n, 'pit', t] if n == PIT[y, rd] else [n, g, t] for n, g, t in rows]
        why = f'{rows[0][0]} won {word(rows[0][1])}. {PIT[y, rd]} started from the pit lane and still reached the podium.'
    if 'Malaysia' in gp:
        why += ' It was run at Sepang and called the Bahrain Grand Prix in Malaysia.'
    return {'type': 'podium', 'q': f'Which {y} race ended like this?', 'podium': rows, 'options': o, 'answer': a, 'why': why,
            'src': ['Race result, Formula1.com', F1.format(y, (URL26 if y == 2026 else URL25)[rd])]}


PODIUMS = [podium(*x) for x in [(2026, 9), (2026, 20), (2026, 7), (2025, 12), (2026, 2), (2026, 19), (2026, 5), (2026, 23), (2025, 17), (2026, 16), (2026, 1), (2026, 11), (2026, 17),
                                (2025, 15), (2026, 4), (2026, 14), (2026, 8), (2025, 22), (2026, 3), (2025, 5), (2026, 6), (2025, 10), (2026, 12), (2026, 22), (2025, 23), (2025, 1), (2025, 21)]]

# ------------------------------------------------------------------ 4 put in order
TEXT = {'first': ('Who won a Grand Prix first?', 'Tap them in order, earliest first win to latest.', 'List of Formula One Grand Prix winners', 'Grand Prix winners'),
        'wins': ('Who has the most race wins?', 'Tap them in order, most wins to fewest, up to the end of 2026.', 'List of Formula One Grand Prix winners', 'Grand Prix winners'),
        'debut': ('Who started in Formula 1 first?', 'Tap them in order, earliest debut season to latest.', 'List of Formula One drivers', 'Formula One drivers'),
        'title': ('Who became champion first?', 'Tap them in order, earliest first title to latest.', "List of Formula One World Drivers' Champions", 'World champions'),
        'track': ('Which track held a championship race first?', 'Tap them in order, oldest first championship race to newest.', 'List of Formula One circuits', 'Formula One circuits'),
        'races': ('Which track has held the most championship races?', 'Tap them in order, most races to fewest, up to the end of 2026.', 'List of Formula One circuits', 'Formula One circuits')}
CID = {**{k: v[0] for k, v in CIRC.items()}, 'Budapest': 'hungaroring', 'Interlagos': 'interlagos', 'Sepang': 'sepang', 'Istanbul': 'istanbul', 'Sochi': 'sochi'}


def order(kind, names, why):
    rows = []
    for n in names:
        if kind == 'first':
            w = BY[i_(n)][0]
            rows.append(((w['y'], w['rd']), f"{place(w['gp'])} {w['y']}"))
        elif kind == 'wins':
            rows.append((-count(i_(n)), f'{count(i_(n))} wins'))
        elif kind == 'debut':
            rows.append((DEBUT[i_(n)], str(DEBUT[i_(n)])))
        elif kind == 'title':
            rows.append((TITLES[i_(n)][0][0], str(TITLES[i_(n)][0][0])))
        elif kind == 'track':
            rows.append(((at(CID[n])[0]['y'], at(CID[n])[0]['rd']), str(at(CID[n])[0]['y'])))
        else:
            k = len({(w['y'], w['rd']) for w in at(CID[n])})
            rows.append((-k, f'{k} races'))
    assert len({k for k, _ in rows}) == 4, (names, rows)
    q, hint, page, label = TEXT[kind]
    return {'type': 'order', 'q': q, 'hint': hint, 'items': [[n, t] for n, (_, t) in zip(names, rows)],
            'order': sorted(range(4), key=lambda k: rows[k][0]), 'why': why, 'src': wiki(page, label)}


YB = lambda n: BY[i_(n)][0]
ORDERS = [order(*x) for x in [
    ('wins', ['Kimi Räikkönen', 'Nelson Piquet', 'Mika Häkkinen', 'Damon Hill'], 'Only three wins separate these four champions.'),
    ('first', ['Mark Webber', 'Felipe Massa', 'Robert Kubica', 'Jenson Button'], 'Button and Massa both won for the first time in August 2006, three weeks apart.'),
    ('title', ['Jenson Button', 'Fernando Alonso', 'Lewis Hamilton', 'Kimi Räikkönen'], 'Hamilton, Button and Räikkönen won their first titles in three seasons in a row.'),
    ('track', ['Shanghai', 'Melbourne', 'Istanbul', 'Sepang'], 'Three of these four opened between 1999 and 2005, when Formula 1 moved further into Asia.'),
    ('debut', ['Charles Leclerc', 'Daniel Ricciardo', 'Max Verstappen', 'Valtteri Bottas'], 'Verstappen was 17 at his first race in 2015, and is still the youngest driver to start a Grand Prix.'),
    ('wins', ['Jackie Stewart', 'Fernando Alonso', 'Niki Lauda', 'Nigel Mansell'], 'Alonso passed Mansell by a single win.'),
    ('first', ['Oscar Piastri', 'George Russell', 'Lando Norris', 'Carlos Sainz'], 'All four waited until after the 2022 rule change for their first win.'),
    ('title', ['Nelson Piquet', 'Nigel Mansell', 'Alain Prost', 'Ayrton Senna'], 'Mansell was the last of the four to win a title, at the age of 39.'),
    ('races', ['Spa', 'Monaco', 'Monza', 'Silverstone'], 'All four were on the first championship calendar in 1950. Monza has missed only one season, 1980.'),
    ('debut', ['Felipe Massa', 'Lewis Hamilton', 'Jenson Button', 'Nico Rosberg'], 'Button was 20 when he started with Williams in 2000.'),
    ('first', ['Damon Hill', 'Mika Häkkinen', 'Michael Schumacher', 'David Coulthard'], 'Häkkinen needed almost seven seasons to win his first race.'),
    ('wins', ['Lando Norris', 'Charles Leclerc', 'George Russell', 'Kimi Antonelli'], 'All of Antonelli\'s wins came in one season, 2026.'),
    ('track', ['Las Vegas', 'Sakhir', 'Sochi', 'Yas Marina'], 'Bahrain was the first Formula 1 race in the Middle East. Abu Dhabi followed five years later.'),
    ('title', ['Denny Hulme', 'Jochen Rindt', 'John Surtees', 'Jackie Stewart'], 'Surtees won the first of these titles for Ferrari, in 1964.'),
    ('first', ['Nigel Mansell', 'Alain Prost', 'Nelson Piquet', 'Ayrton Senna'], 'Senna and Mansell both won for the first time in 1985, in April and in October.'),
    ('wins', ['Jim Clark', 'Alberto Ascari', 'Juan Manuel Fangio', 'Stirling Moss'], 'Clark passed Fangio by one win at the start of 1968, in his last Grand Prix.'),
    ('debut', ['Jacques Villeneuve', 'Michael Schumacher', 'David Coulthard', 'Rubens Barrichello'], 'Villeneuve was the last to arrive, but became champion in his second season.'),
    ('track', ['Barcelona', 'Budapest', 'Imola', 'Suzuka'], 'The first championship race at Imola, in 1980, was the Italian Grand Prix.'),
    ('first', ['Sergio Pérez', 'Esteban Ocon', 'Valtteri Bottas', 'Pierre Gasly'], 'Gasly and Pérez won for the first time in the same season, 2020.'),
    ('wins', ['Sebastian Vettel', 'Ayrton Senna', 'Max Verstappen', 'Alain Prost'], 'Prost held the record with 51 until Michael Schumacher passed it in 2001.'),
    ('title', ['Mika Häkkinen', 'Damon Hill', 'Jacques Villeneuve', 'Michael Schumacher'], 'Hill, Villeneuve and Häkkinen won in three seasons in a row after Schumacher\'s first two titles.'),
    ('debut', ['Lance Stroll', 'Yuki Tsunoda', 'Esteban Ocon', 'Lando Norris'], 'Ocon started in the middle of 2016, with the small Manor team.'),
    ('first', ['Lewis Hamilton', 'Nico Rosberg', 'Heikki Kovalainen', 'Sebastian Vettel'], 'Kovalainen and Vettel won for the first time six weeks apart in 2008.'),
    ('track', ['Spielberg', 'Silverstone', 'Interlagos', 'Zandvoort'], 'Silverstone held the very first world championship race, in May 1950.'),
    ('wins', ['Juan Pablo Montoya', 'Valtteri Bottas', 'Sergio Pérez', 'Daniel Ricciardo'], 'Montoya needed only 94 starts for his seven wins.'),
    ('title', ['Alan Jones', 'Mario Andretti', 'James Hunt', 'Jody Scheckter'], 'These are the only titles any of the four won.'),
    ('wins', ['Jenson Button', 'Ralf Schumacher', 'Nico Rosberg', 'Felipe Massa'], 'Nine of Nico Rosberg\'s 23 wins came in one season, 2016.')]]

# ------------------------------------------------------------------ 5 who am I (clue, check); None = life story, checked by hand on Wikipedia
def pts(y, k):
    return float(TABLE[y][k - 1]['points'])


def gap(y):
    return pts(y, 1) - pts(y, 2)


f = lambda d: BY[d][0]
won = lambda d, y=None, gp=None, t=None: [w for w in BY[d] if (y is None or w['y'] == y) and (gp is None or w['gp'] == gp + ' Grand Prix') and (t is None or w['t'] == t)]
champ = lambda d: [t[0] for t in TITLES.get(d, [])]
teams = lambda d, y: {t for a, t, _ in TEAMS[d] if a == y}
lastwin = lambda t, before=9999: max((w['y'], w['rd'], w['d']) for w in WINS if w['t'] == t and w['y'] < before)
W, G = 'Which world champion am I?', 'Which Grand Prix winner am I?'
WHO = [
 (G, 'Felipe Massa', ['Rubens Barrichello', 'David Coulthard', 'Eddie Irvine'], [('I won my home race, and lost the title seconds later.', bool(won('massa', 2008, 'Brazilian'))), ('I missed the title by one point.', gap(2008) == 1 and TABLE[2008][1]['Driver']['driverId'] == 'massa'), ('A spring from another car hit my helmet in Hungary in 2009.', None), ('I am from Brazil, and all my wins came with Ferrari.', len(won('massa', t='ferrari')) == count('massa'))], 'Felipe Massa won the 2008 Brazilian Grand Prix, but Lewis Hamilton took the title at the last corner.'),
 (W, 'Nico Rosberg', ['Damon Hill', 'Mika Häkkinen', 'Alain Prost'], [('I retired five days after winning the title.', None), ('I beat my team-mate by five points.', gap(2016) == 5), ('My father was champion too.', champ('keke_rosberg') == [1982]), ('I won the title with Mercedes in 2016.', champ('rosberg') == [2016])], 'Nico Rosberg beat Lewis Hamilton in 2016 and stopped racing straight away.'),
 (G, 'Olivier Panis', ['Jean Alesi', 'Jarno Trulli', 'Thierry Boutsen'], [('I won once, from 14th on the grid.', count('panis') == 1 and f('panis')['grid'] == 14), ('Only three cars were still running at the end.', None), ('It was the last win for the Ligier team.', lastwin('ligier')[2] == 'panis'), ('I won in Monaco in 1996.', f('panis')['gp'] == 'Monaco Grand Prix' and f('panis')['y'] == 1996)], 'Olivier Panis won a wet Monaco Grand Prix in 1996.'),
 (W, 'John Surtees', ['Phil Hill', 'Mike Hawthorn', 'Jim Clark'], [('I was a world champion before I ever raced a Formula 1 car.', None), ('I won my Formula 1 title with Ferrari.', TITLES['surtees'][0][1] == 'ferrari'), ('I was champion in 1964.', champ('surtees') == [1964]), ('I am the only man with world titles on two wheels and on four.', None)], 'John Surtees won seven motorcycle world titles before his Formula 1 title in 1964.'),
 (W, 'Jenson Button', ['Kimi Räikkönen', 'Nico Rosberg', 'Lewis Hamilton'], [('I had started more than 100 races before I won one.', None), ('That first win came from 14th on the grid, in Hungary.', f('button')['grid'] == 14 and f('button')['gp'].startswith('Hungarian')), ('I won the title with a team that existed for one season.', {w['y'] for w in WINS if w['t'] == 'brawn'} == {2009}), ('I won the longest Grand Prix, in Canada in 2011.', bool(won('button', 2011, 'Canadian')))], 'Jenson Button was champion with Brawn in 2009.'),
 (G, 'Pierre Gasly', ['Esteban Ocon', 'Daniel Ricciardo', 'Sergio Pérez'], [('I lost my seat in a top team, then won a race a year later.', teams('gasly', 2019) == {'red_bull', 'toro_rosso'}), ('My only win came at Monza.', count('gasly') == 1 and f('gasly')['gp'].startswith('Italian')), ('I drove an AlphaTauri that day.', f('gasly')['t'] == 'alphatauri'), ('I am from France, and I won in 2020.', f('gasly')['y'] == 2020)], 'Pierre Gasly won the 2020 Italian Grand Prix, a year after Red Bull sent him back to its second team.'),
 (W, 'Niki Lauda', ['Alain Prost', 'James Hunt', 'Jody Scheckter'], [('I won one of my titles by half a point.', gap(1984) == 0.5), ('I retired, came back, and became champion again.', champ('lauda') == [1975, 1977, 1984] and not any(y in (1980, 1981) for y, _, _ in TEAMS['lauda'])), ('In 1976 I raced again six weeks after a terrible fire.', None), ('I am from Austria.', None)], 'Niki Lauda beat Alain Prost by half a point in 1984.'),
 (G, 'Juan Pablo Montoya', ['Ralf Schumacher', 'David Coulthard', 'Giancarlo Fisichella'], [('I won the Indianapolis 500 before I came to Formula 1.', None), ('I won seven Grands Prix.', count('montoya') == 7), ('I drove for Williams and McLaren.', {t for _, t, _ in TEAMS['montoya']} == {'williams', 'mclaren'}), ('I am from Colombia.', None)], 'Juan Pablo Montoya raced in Formula 1 from 2001 to 2006, then moved to NASCAR.'),
 (W, 'Damon Hill', ['Jacques Villeneuve', 'Nigel Mansell', 'Alain Prost'], [('I lost my first title fight by a single point.', gap(1994) == 1 and TABLE[1994][1]['Driver']['driverId'] == 'damon_hill'), ('I was champion with Williams, but lost my seat there.', TITLES['damon_hill'][0][1] == 'williams' and 'williams' not in teams('damon_hill', 1997)), ('I gave the Jordan team its first win.', min((w['y'], w['rd'], w['d']) for w in WINS if w['t'] == 'jordan')[2] == 'damon_hill'), ('My father won the title twice.', len(champ('hill')) == 2)], 'Damon Hill was champion in 1996. His father Graham won in 1962 and 1968.'),
 (G, 'Sergio Pérez', ['Valtteri Bottas', 'Carlos Sainz', 'Esteban Ocon'], [('I was last on the first lap of the race I won first.', None), ('It was the only win for the Racing Point name.', [w['d'] for w in WINS if w['t'] == 'racing_point'] == ['perez']), ('I later won five races for Red Bull.', len(won('perez', t='red_bull')) == 5), ('I am from Mexico.', None)], 'Sergio Pérez won the 2020 Sakhir Grand Prix for Racing Point.'),
 (W, 'Jack Brabham', ['John Surtees', 'Jackie Stewart', 'Denny Hulme'], [('I pushed my car over the line on the day I won my first title.', None), ('I won three titles.', len(champ('jack_brabham')) == 3), ('I won the last one in a car with my own name on it.', TITLES['jack_brabham'][-1][1].startswith('brabham')), ('I am from Australia.', None)], 'Jack Brabham was champion in 1959, 1960 and 1966.'),
 (G, 'Gilles Villeneuve', ['Didier Pironi', 'René Arnoux', 'Jacques Laffite'], [('My first win came at home.', f('gilles_villeneuve')['gp'].startswith('Canadian')), ('I won six races, all for Ferrari.', len(won('gilles_villeneuve', t='ferrari')) == count('gilles_villeneuve') == 6), ('A Grand Prix track is named after me.', None), ('My son became world champion in 1997.', champ('villeneuve') == [1997])], 'Gilles Villeneuve won in Montreal in 1978. The track has carried his name since 1982.'),
 (W, 'Kimi Räikkönen', ['Mika Häkkinen', 'Jenson Button', 'Jacques Villeneuve'], [('I was third in the table before the last race, and still won the title.', None), ('I won it by a single point.', gap(2007) == 1), ('I later waited more than five years between two wins.', max(b['y'] - a['y'] for a, b in zip(BY['raikkonen'], BY['raikkonen'][1:])) == 5), ('People call me the Iceman.', None)], 'Kimi Räikkönen won the 2007 title for Ferrari. His last two wins came in 2013 and 2018.'),
 (G, 'Pastor Maldonado', ['Sergio Pérez', 'Juan Pablo Montoya', 'Felipe Massa'], [('I won once, from pole position.', count('maldonado') == 1 and f('maldonado')['grid'] == 1), ('No driver has won for Williams since.', lastwin('williams')[2] == 'maldonado'), ('I won in Spain in 2012.', f('maldonado')['gp'].startswith('Spanish') and f('maldonado')['y'] == 2012), ('I am from Venezuela.', None)], 'Pastor Maldonado won the 2012 Spanish Grand Prix.'),
 (W, 'Nigel Mansell', ['Damon Hill', 'Nelson Piquet', 'Alan Jones'], [('I won the first five races of my title season.', [w['d'] for w in WINS if w['y'] == 1992][:5] == ['mansell'] * 5), ('A burst tyre cost me the title in 1986.', TABLE[1986][1]['Driver']['driverId'] == 'mansell'), ('I won 31 races.', count('mansell') == 31), ('I left as champion and won the IndyCar title the next year.', champ('mansell') == [1992])], 'Nigel Mansell was champion with Williams in 1992.'),
 (G, 'Daniel Ricciardo', ['Mark Webber', 'Valtteri Bottas', 'Sergio Pérez'], [('I ended a wait of almost nine years for a famous team.', lastwin('mclaren', 2021)[0] == 2012 and bool(won('ricciardo', 2021, t='mclaren'))), ('My first win came in Canada in 2014.', f('ricciardo')['y'] == 2014), ('I drink from my shoe on the podium.', None), ('I am from Australia.', None)], "Daniel Ricciardo won at Monza in 2021, McLaren's first win since 2012."),
 (W, 'Jochen Rindt', ['Jim Clark', 'Alberto Ascari', 'Graham Hill'], [('I never knew that I was world champion.', None), ('I won five races in my title season.', TITLES['rindt'][0][3] == 5), ('I died in practice at Monza.', None), ('I was champion in 1970.', champ('rindt') == [1970])], 'Jochen Rindt is the only driver to win the title after his death.'),
 (W, 'Mario Andretti', ['Phil Hill', 'Emerson Fittipaldi', 'Alan Jones'], [('I won in my first race for Ferrari.', f('mario_andretti')['t'] == 'ferrari' and f('mario_andretti')['y'] == 1971 and f('mario_andretti')['rd'] == 1), ('I was champion with Lotus.', TITLES['mario_andretti'][0][1] == 'team_lotus'), ('I also won the Daytona 500 and the Indianapolis 500.', None), ('No American has won a Grand Prix since my last win, in 1978.', max(w['y'] for w in WINS if w['nat'] == 'American') == 1978 and BY['mario_andretti'][-1]['y'] == 1978)], 'Mario Andretti was champion in 1978.'),
 (G, 'Rubens Barrichello', ['Felipe Massa', 'Giancarlo Fisichella', 'Jarno Trulli'], [('My first win came from 18th on the grid.', f('barrichello')['grid'] == 18), ('My team told me to let my team-mate win in Austria in 2002.', None), ('I raced in 19 seasons.', len({y for y, _, _ in TEAMS['barrichello']}) == 19), ('I am from Brazil, and I won nine races for Ferrari.', len(won('barrichello', t='ferrari')) == 9)], 'Rubens Barrichello won the 2000 German Grand Prix after seven full seasons of trying.'),
 (W, 'Jacques Villeneuve', ['Damon Hill', 'Mika Häkkinen', 'Nigel Mansell'], [('I started my very first race from pole.', any(w['y'] == 1996 and w['rd'] == 1 and w['d'] == 'villeneuve' for w in POLEGRID)), ('I won the Indianapolis 500 before I came to Formula 1.', None), ('I was champion in my second season.', DEBUT['villeneuve'] == 1996 and champ('villeneuve') == [1997]), ('My father raced for Ferrari.', any(t == 'ferrari' for _, t, _ in TEAMS['gilles_villeneuve']))], 'Jacques Villeneuve was champion with Williams in 1997.'),
 (G, 'Esteban Ocon', ['Pierre Gasly', 'Carlos Sainz', 'Valtteri Bottas'], [('I won after a first corner crash took out several leading cars.', None), ('My team-mate held up Lewis Hamilton to help me.', None), ('It was the first win for the Alpine name.', min((w['y'], w['rd'], w['d']) for w in WINS if w['t'] == 'alpine')[2] == 'ocon'), ('I won in Hungary in 2021.', f('ocon')['y'] == 2021 and f('ocon')['gp'].startswith('Hungarian'))], 'Esteban Ocon won the 2021 Hungarian Grand Prix, helped by Fernando Alonso.'),
 (W, 'Jim Clark', ['Jackie Stewart', 'Graham Hill', 'Jack Brabham'], [('I won the title and the Indianapolis 500 in the same year.', 1965 in champ('clark')), ('I won 25 races, all in a Lotus.', count('clark') == 25 and all('lotus' in w['t'] for w in BY['clark'])), ('I won the Belgian Grand Prix four times.', len(won('clark', gp='Belgian')) == 4), ('I grew up on a farm in Scotland.', None)], 'Jim Clark was champion in 1963 and 1965.'),
 (W, 'James Hunt', ['Jody Scheckter', 'Alan Jones', 'Keke Rosberg'], [('My first win came with a small team owned by a lord.', f('hunt')['t'] == 'hesketh'), ('I won the title by one point.', gap(1976) == 1), ('I took the title in the rain in Japan, by finishing third in a McLaren.', TITLES['hunt'][0][1] == 'mclaren'), ('The film Rush tells the story of my title season.', None)], 'James Hunt beat Niki Lauda to the 1976 title.'),
 (W, 'Juan Manuel Fangio', ['Alberto Ascari', 'Nino Farina', 'Jack Brabham'], [('I won titles with four different teams.', len({t[1] for t in TITLES['fangio']}) == 4), ('I was 46 when I won the last one.', champ('fangio')[-1] == 1957), ('I won five titles, a record for more than 40 years.', len(champ('fangio')) == 5 and champ('michael_schumacher')[5] == 2003), ('I am from Argentina.', None)], 'Juan Manuel Fangio was champion with Alfa Romeo, Mercedes, Ferrari and Maserati.'),
 (W, 'Emerson Fittipaldi', ['Nelson Piquet', 'Ayrton Senna', 'Niki Lauda'], [('I was 25 when I became champion, the youngest at that time.', champ('emerson_fittipaldi')[0] == 1972), ('I won titles with Lotus and McLaren.', [t[1] for t in TITLES['emerson_fittipaldi']] == ['team_lotus', 'mclaren']), ("I then left to drive for my brother's team.", None), ("I was Brazil's first world champion.", min(min(v) for k, v in {k: champ(k) for k in ('piquet', 'senna', 'emerson_fittipaldi')}.items()) == 1972)], 'Emerson Fittipaldi was champion in 1972 and 1974.'),
 (W, 'Mika Häkkinen', ['Kimi Räikkönen', 'Damon Hill', 'Jacques Villeneuve'], [('A crash in Adelaide almost killed me, three years before my first title.', champ('hakkinen')[0] == 1998), ('My first win came in the last race of 1997.', f('hakkinen')['y'] == 1997 and f('hakkinen')['rd'] == max(w['rd'] for w in WINS if w['y'] == 1997)), ('I won two titles in a row with McLaren.', champ('hakkinen') == [1998, 1999]), ('I am from Finland.', None)], 'Mika Häkkinen was champion in 1998 and 1999.'),
 (W, 'Kimi Antonelli', ['Lando Norris', 'Max Verstappen', 'Lewis Hamilton'], [('I was champion in my second season.', DEBUT['antonelli'] == 2025 and champ('antonelli') == [2026]), ('I won my home race from 19th on the grid.', won('antonelli', 2026, 'Italian')[0]['grid'] == 19), ('I took the seat of a seven-time champion.', teams('hamilton', 2024) == {'mercedes'} and teams('antonelli', 2025) == {'mercedes'}), ('I am the first Italian champion since 1953.', max(y for k, v in TITLES.items() for y, *_ in v if k in ('farina', 'ascari')) == 1953)], 'Kimi Antonelli won ten races and the title for Mercedes in 2026.')]


def who(q, name, wrong, clues, why):
    bad = [c for c, ok in clues if ok is not None and not ok]
    assert not bad and len(clues) == 4, (name, bad)
    for n in [name] + wrong:
        assert (i_(n) in TITLES) if q == W else count(i_(n)), n
    o, a = options(name, wrong)
    return {'type': 'who', 'q': q, 'clues': [c for c, _ in clues], 'options': o, 'answer': a, 'why': why, 'src': wiki(name)}


WHOS = [who(*x) for x in WHO]
assert [len(x) for x in (TRACKS, ODD, PODIUMS, ORDERS, WHOS)] == [27] * 5, [len(x) for x in (TRACKS, ODD, PODIUMS, ORDERS, WHOS)]
FIRST = json.load(open(ROOT + 'scripts/quiz-first-days.json', encoding='utf-8'))


def spread(pool, mine, others):
    """one question per day from pool, never with a driver of that day's other questions"""
    left, out = list(pool), []
    for k in range(len(pool)):
        pick = next((q for q in left if not mine(q) & others(k)), None)
        if pick is None:      # swap with an earlier day that accepts it
            for n, q in enumerate(out):
                x = next((v for v in left if not mine(v) & others(n)), None)
                if x is not None and not mine(q) & others(k):
                    out[n], pick = x, q
                    left.remove(x)
                    left.append(q)
                    break
        assert pick is not None, k
        left.remove(pick)
        out.append(pick)
    return out


sur = lambda names: {re.sub(r'.* ', '', n) for n in names}
named = lambda q: sur(q['options']) if 'options' in q else sur(x[0] for x in q['items'])
right = lambda k: sur([WHOS[k]['options'][WHOS[k]['answer']]])
ODD = spread(ODD, named, right)
ORDERS = spread(ORDERS, named, lambda k: right(k) | sur([ODD[k]['options'][ODD[k]['answer']]]))
days = FIRST['days'] + [list(x) for x in zip(TRACKS, ODD, PODIUMS, ORDERS, WHOS)]
with open(ROOT + 'data/quiz.json', 'w', encoding='utf-8', newline='\n') as out:
    out.write('{"start": "%s", "days": [\n' % FIRST['start'] + ',\n'.join('[\n ' + ',\n '.join(json.dumps(q, ensure_ascii=False) for q in d) + '\n]' for d in days) + '\n]}\n')
print(len(days), 'days,', sum(len(d) for d in days), 'questions;', sum(ok is not None for x in WHO for _, ok in x[3]), 'clues checked by data,', sum(ok is None for x in WHO for _, ok in x[3]), 'by hand')
