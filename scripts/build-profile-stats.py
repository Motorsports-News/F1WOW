"""build-profile-stats.py — career tiles + season table on every driver-*.html, from verified data.

Career totals = data/compare-<season>.json (verified reference + races since, see build-compare-data.py).
Season rows  = Jolpica results per driver, starts exclude DNS/withdrawn. Each table must add up to the
verified career totals (wins, podiums; starts within the known Jolpica DNS errors, listed below) or the
script stops without writing. Run after `npm run compare-data`.
"""
import collections
import datetime
import hashlib
import json
import os
import re
import sys
import time
import urllib.request

sys.stdout.reconfigure(encoding='utf-8')
from season import COMPARE, OFFLINE, RESULTS_YEAR, ROOT, mrdata, season_complete  # noqa: E402
B = 'https://api.jolpi.ca/ergast/f1'
CACHE = ROOT + 'scripts/scratch-compare-cache/'
D = json.load(open(COMPARE, encoding='utf-8'))
NOT_STARTED = ('Did not start', 'Withdrew', 'Did not qualify', 'Did not prequalify', 'Injury')
# Races Jolpica marks as a start that official records count as a non-start (verified one by one).
# Each confirmed against the driver's Wikipedia results table / race report (2026-12-12): entries - starts adds up.
KNOWN_NON_STARTS = {('sainz', 2015, 'Brazilian Grand Prix'), ('leclerc', 2021, 'Monaco Grand Prix'),
                    ('hadjar', 2025, 'Australian Grand Prix'), ('hulkenberg', 2013, 'Australian Grand Prix'),
                    ('hulkenberg', 2015, 'Belgian Grand Prix'), ('hulkenberg', 2020, 'British Grand Prix'),
                    ('alonso', 2001, 'Belgian Grand Prix'), ('alonso', 2017, 'Russian Grand Prix')}
# Jolpica marks these as non-starts but the driver did start (Norris retired in Mexico 2019).
KNOWN_STARTS = {('norris', 2019, 'Mexican Grand Prix')}
TEAM = {'RB F1 Team': 'Racing Bulls', 'Alpine F1 Team': 'Alpine', 'Haas F1 Team': 'Haas', 'Cadillac F1 Team': 'Cadillac',
        'Sauber': 'Sauber', 'AlphaTauri': 'AlphaTauri', 'Alfa Romeo': 'Alfa Romeo', 'Toro Rosso': 'Toro Rosso'}


def get(path):
    url = f'{B}/{path}'
    key = CACHE + hashlib.md5(url.encode()).hexdigest() + '.json'
    if os.path.exists(key) and (OFFLINE or time.time() - os.path.getmtime(key) < 6 * 3600):
        return json.load(open(key, encoding='utf-8'))
    for i in range(5):
        try:
            time.sleep(0.9)
            data = json.load(urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'f1wow-profiles'}), timeout=40))
            json.dump(data, open(key, 'w', encoding='utf-8'))
            return data
        except Exception as e:
            print('  retry', path, e)
            time.sleep(5 * (i + 1))
    raise SystemExit('API failed: ' + path)


def all_results(did):
    out, off = [], 0
    while True:
        m = get(f'drivers/{did}/results.json?limit=100&offset={off}')['MRData']
        out += m['RaceTable']['Races']
        off += 100
        if off >= int(m['total']):
            break
    # the season in progress comes from our own snapshot, so the table and the page's season log can never disagree
    out = [r for r in out if int(r['season']) != RESULTS_YEAR]
    for r in mrdata(RESULTS_YEAR, 'results')['RaceTable']['Races']:
        mine = [e for e in r['Results'] if e['Driver']['driverId'] == did]
        if mine:
            out.append({**r, 'season': str(RESULTS_YEAR), 'Results': mine})
    return out


def seasons(did):
    by = collections.OrderedDict()
    for r in all_results(did):
        e = r['Results'][0]
        yr = int(r['season'])
        s = by.setdefault(yr, {'teams': [], 'starts': 0, 'wins': 0, 'podiums': 0, 'best': None})
        t = TEAM.get(e['Constructor']['name'], e['Constructor']['name'])
        if t not in s['teams']:
            s['teams'].append(t)
        key = (did, yr, r['raceName'])
        started = key in KNOWN_STARTS or (e['status'] not in NOT_STARTED and key not in KNOWN_NON_STARTS)
        s['starts'] += started
        if e['positionText'].isdigit():
            p = int(e['positionText'])
            s['wins'] += p == 1
            s['podiums'] += p <= 3
            s['best'] = p if s['best'] is None else min(s['best'], p)
    return by


def age(dob):
    b = datetime.date.fromisoformat(dob)
    t = datetime.date.today()
    return t.year - b.year - ((t.month, t.day) < (b.month, b.day))


problems = []
written = 0
last = D['lastRound']
when = f'the {RESULTS_YEAR} season finale (round {last})' if season_complete(RESULTS_YEAR) else f'round {last} of the {RESULTS_YEAR} season'
for did, d in D['drivers'].items():
    page = f'{ROOT}driver-{did}.html'
    if not os.path.exists(page):
        continue
    if 'class="cst-tiles"' not in open(page, encoding='utf-8').read():
        continue                      # this profile has no stats block
    c = d['career']
    ss = seasons(did)
    tot = {k: sum(s[k] for s in ss.values()) for k in ('starts', 'wins', 'podiums')}
    for k in ('starts', 'wins', 'podiums'):
        if tot[k] != c[k]:
            problems.append(f'{did}: season {k} add up to {tot[k]}, verified career {k} = {c[k]}')
    name = f"{d['given']} {d['family']}"
    tiles = f'''            <div class="cst-tiles" aria-label="{name} career totals">
                <div class="cst-tile"><b>{c['wins']}</b><span>Wins</span></div>
                <div class="cst-tile"><b>{c['podiums']}</b><span>Podiums</span></div>
                <div class="cst-tile"><b>{c['poles']}</b><span>Poles</span></div>
                <div class="cst-tile"><b>{c['starts']}</b><span>Starts</span></div>
                <div class="cst-tile"><b>{age(d['dob'])}</b><span>Age</span></div>
            </div>'''
    rows = '\n'.join(f'''                <tr{' class="hl"' if yr == D['season'] else ''}><td class="g">{yr}</td><td>{' / '.join(s['teams'])}</td><td>{s['starts']}</td><td class="hs">{s['wins']}</td><td>{s['podiums']}</td><td>{'P' + str(s['best']) if s['best'] else '&ndash;'}</td></tr>'''
                     for yr, s in sorted(ss.items(), reverse=True))
    note = (f'<p class="cst-note">Career totals after {when}, checked against the official '
            f'Formula 1 statistics. Poles are Grand Prix poles only (no sprint poles); a pole lost to a grid penalty goes to '
            f'the driver who started first. Starts exclude races a driver entered but did not start.</p>')
    s = open(page, encoding='utf-8').read()
    n1 = len(re.findall(r'            <div class="cst-tiles".*?\n            </div>', s, flags=re.S))
    n2 = len(re.findall(r'(<table class="cst-seasons".*?<tbody>\n).*?(\n\s*</tbody>)', s, flags=re.S))
    n3 = len(re.findall(r'<p class="cst-note">.*?</p>', s, flags=re.S))
    if (n1, n2, n3) != (1, 1, 1):
        problems.append(f'{did}: page structure not as expected {n1, n2, n3}')
        continue
    s = re.sub(r'            <div class="cst-tiles".*?\n            </div>', lambda m: tiles, s, count=1, flags=re.S)
    s = re.sub(r'(<table class="cst-seasons".*?<tbody>\n).*?(\n\s*</tbody>)', lambda m: m.group(1) + rows + m.group(2), s, count=1, flags=re.S)
    s = re.sub(r'<p class="cst-note">.*?</p>', lambda m: note, s, count=1, flags=re.S)
    d['_page'] = s
    print(f"  {d['family']:12} wins {c['wins']:3} podiums {c['podiums']:3} poles {c['poles']:3} starts {c['starts']:3}  seasons {len(ss)}")

if problems:
    print('\nNOT WRITTEN, fix these first:')
    for p in problems:
        print('  ' + p)
    sys.exit(1)
for did, d in D['drivers'].items():
    if '_page' in d:
        open(f'{ROOT}driver-{did}.html', 'w', encoding='utf-8', newline='').write(d['_page'])
        written += 1
print(f'\nall season tables add up to the verified totals; {written} driver pages updated')
