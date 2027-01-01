"""Checks data/rules-2027-facts.json and the finished article against the FIA's own PDFs (downloaded fresh, text extracted).
In the 2027 rulebook the old 2026 value is struck through next to the new one, so "3000MJ/h 3150MJ/h" = old, new.
Usage: python scripts/verify-rules-2027.py [folder-with-pdfs]     (needs pypdf)"""
import concurrent.futures as cf
import html, json, os, re, sys, tempfile, urllib.request
import pypdf
sys.stdout.reconfigure(encoding='utf-8')
ROOT = 'E:/Insta/'
F = json.load(open(ROOT + 'data/rules-2027-facts.json', encoding='utf-8'))
DIR = sys.argv[1] if len(sys.argv) > 1 else tempfile.mkdtemp()
PAGES = {'C27': (62, 82), 'C26': (54, 72), 'B27': (18, 26), 'B26': (18, 28)}   # 0-based ranges that hold the quoted articles


def text(k):
    p = os.path.join(DIR, k + '.pdf')
    if not os.path.exists(p):
        req = urllib.request.Request(F['sources'][k]['url'].replace(' ', '%20'), headers={'User-Agent': 'Mozilla/5.0'})
        open(p, 'wb').write(urllib.request.urlopen(req, timeout=120).read())
    r = pypdf.PdfReader(p)
    idx = list(range(*PAGES[k])) + ([279] if k == 'C27' else []) + ([60, 61, 75, 76, 77, 93] if k[0] == 'B' else [])
    t = ' '.join((r.pages[i].extract_text() or '') for i in idx if i < len(r.pages))
    return re.sub(r'\s+', ' ', t.replace('ﬁ', 'fi').replace('ﬂ', 'fl'))


with cf.ThreadPoolExecutor(4) as ex:
    T = dict(zip(PAGES, ex.map(text, PAGES)))
bad = 0


def need(k, pat, what):
    global bad
    ok = re.search(pat, T[k]) is not None
    bad += not ok
    print('ok  ' if ok else 'FAIL', k, what)


f, b = F['fuel_flow_mjh'], F['battery_mj']
need('C26', rf"Fuel energy flow must not exceed {f['2026']}MJ/h", 'fuel flow 2026')
need('C27', rf"Fuel energy flow must not exceed {f['2026']}MJ/h\s+{f['2027']}MJ/h", 'fuel flow 2026 struck -> 2027')
need('C27', rf"must not exceed {f['2027']} {f['2028']} MJ/h", 'fuel flow 2028 (Appendix C7)')
need('C26', r'ERS-K may not exceed 350kW', 'ERS-K absolute limit 2026')
need('C27', rf"ERS-K may not exceed 350kW {F['harvest_kw']['2027']}kW", 'ERS-K absolute limit 2027 (harvest)')
need('C27', rf"ERS-K may not exceed {F['harvest_kw']['2027']} {F['harvest_kw']['2028']} kW", 'ERS-K absolute limit 2028')
need('C26', r'P\(kW\) = 1800 – 5 \* car speed \(kph\) when the car speed is below 340kph', '2026 normal curve')
need('C26', r'P\(kW\) = 7100 – 20 \* car speed \(kph\) when the car speed is below 355kph', '2026 Overtake curve')
need('C27', r'350kW when Overtake is active during the Race or Sprint session', '2027 Overtake 350kW')
need('C27', r'300kW during any power limited period in\s+Qualifying or Sprint Qualifying sessions, and when Overtake is not active', '2027 normal 300kW')
need('C27', r'curves dependent on car speed.*?FIA-F1-DOC-111', '2027 speed curves moved to DOC-111')
need('C27', r'MGU-K deployment remains subject to modification', 'FIA note: can still change')
need('C26', r'may not exceed 4MJ at any time', 'battery window 2026')
need('C27', r'may not exceed 4MJ\s+4\.5MJ at any time', 'battery window 2027')
need('C27', r'may not exceed 4\.5 / 5\.0 MJ at any time', 'battery window 2028')
need('C26', r'less than 4\.8 ?barA', 'boost 2026'); need('C27', r'less than 4\.8 barA 5\.0', 'boost 2027'); need('C27', r'less than 5\.0 5\.5 barA', 'boost 2028')
for k in ('C26', 'C27'):
    need(k, r'limit of 8\.5MJ in each lap', 'recharge limit 8.5MJ unchanged')
    need(k, r'Up to 0\.5MJ of additional energy may be harvested in each lap', 'Overtake extra 0.5MJ')
    need(k, r'only be used once the car has reached 50 km/h', 'standing start 50 km/h unchanged')
    need(k, r'Minimum Mass is 724kg plus the Nominal Tyre Mass', 'minimum mass unchanged')
need('B26', r'exceed a distance of 305km', 'race distance 2026'); need('B27', r'exceed a distance of 290km', 'race distance 2027')
for k in ('B26', 'B27'):
    need(k, r'Monaco shall be equal to the least number of complete laps which exceed a distance of 260km', 'Monaco unchanged')
need('C27', r'10 ?MJ', '10 MJ limit on slow laps 2027'); need('B27', r'305 ?km', 'race distance back to 305 km in 2028 (Appendix B5)')
need('B26', r'maximum total Race duration of three \(3\) hours', '3-hour cap 2026')
need('B27', r'Race Session Cut ?-Off Time is reached', 'cut-off time 2027')
bad += 'maximum total Race duration of three (3) hours' in T['B27']; print('ok  ' if 'maximum total Race duration of three (3) hours' not in T['B27'] else 'FAIL', 'B27 3-hour cap is gone')
need('B27', r'One \(1\) test.{0,140}four \(4\) consecutive days', 'one four-day test 2027')
need('B26', r'five \(5\) consecutive days.{0,120}three \(3\) days of track running', 'private test 2026'); need('B26', r'Two \(2\) tests.{0,140}three \(3\) consecutive days', 'two public tests 2026')
# calculations used in the article
calc = {'battery s 2026': (round(4 / .35, 1), 11.4), 'battery s 2027': (round(4.5 / .3, 1), 15.0), 'fuel +2027': (round(3150 / 3000 * 100 - 100), 5), 'fuel +2028': (round(3400 / 3000 * 100 - 100), 13),
        'split 2026': (f'{round(40000 / 750)}/{round(35000 / 750)}', F['split']['2026']), 'split 2027': (f'{round(42000 / 720)}/{round(30000 / 720)}', F['split']['2027']), 'split 2028': (f'{round(45000 / 750)}/{round(30000 / 750)}', F['split']['2028'])}
lap = 5.412
laps = lambda d: next(n for n in range(1, 99) if n * lap - 0.246 > d)  # noqa: E731  Sakhir: start line is 0.246 km after the finish line
calc['Bahrain laps'] = ((laps(305), laps(290)), (57, 54)); calc['Bahrain 57-lap distance'] = (round(57 * lap - .246, 3), 308.238)
for n, (x, y) in calc.items():
    print('ok  ' if x == y else 'FAIL', 'calc', n, x); bad += x != y
A = ROOT + 'f1-2027-engine-rules-explained.html'
if os.path.exists(A):   # every number with a unit in the article must be one we can account for
    t = open(A, encoding='utf-8').read(); t = t[t.index('<main'):t.index('article-share') if 'article-share' in t else None]
    t = html.unescape(re.sub(r'<[^>]+>', ' ', re.sub(r'<(script|style).*?</\1>', '', t, flags=re.S)))
    allowed = {'kW': {20, 30, 50, 250, 300, 350, 375, 400, 420, 450, 720, 750, 770}, 'MJ/h': {3000, 3150, 3400}, 'MJ': {0.5, 10, 4, 4.0, 4.5, 5.0, 8.5}, 'hp': {27, 40, 67, 402, 469, 536, 563, 603, 966, 1006, 1033}, 'km/h': {50, 290, 337.5, 320, 345, 355}, 'kg': {724, 726}, 'km': {305, 290, 260, 5.412, 15}, 'bar': {4.8, 5.0, 5.5}, 'seconds': {11, 11.4, 15, 15.0, 3.6}}
    for u, ok in allowed.items():
        seen = {float(x.replace(',', '')) for x in re.findall(r'(\d[\d,]*(?:\.\d+)?) ?' + re.escape(u) + r'(?![\w/])', t)}
        extra = seen - {float(v) for v in ok}; bad += len(extra); print('ok  ' if not extra else 'FAIL', 'article', u, sorted(seen), 'UNKNOWN ' + str(extra) if extra else '')
print('\nALL CHECKS PASSED' if not bad else f'\n{bad} FAILED'); sys.exit(bool(bad))
