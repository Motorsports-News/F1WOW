"""build-season-logs.py — the "2026 Season Log" table on every driver-*.html, from the official results
mirror (data/api, built by build-api-snapshot.py). Retirements follow the race status, so a classified
retirement reads "Retired (classified P16)". Points = Grand Prix + sprint. Run after `npm run compare-data`."""
import collections
import glob
import json
import re
import sys

sys.stdout.reconfigure(encoding='utf-8')
ROOT = 'E:/Insta/'
races = json.load(open(ROOT + 'data/api/2026/results.json', encoding='utf-8'))['MRData']['RaceTable']['Races']
sprints = json.load(open(ROOT + 'data/api/2026/sprint.json', encoding='utf-8'))['MRData']['RaceTable']['Races']
stand = json.load(open(ROOT + 'data/api/2026/driverstandings.json', encoding='utf-8'))['MRData']['StandingsTable']['StandingsLists'][0]['DriverStandings']
OFFICIAL = {x['Driver']['driverId']: float(x['points']) for x in stand}
FINISHED = re.compile(r'^(Finished|Lapped|\+\d+ Laps?)$')
LOC = lambda r: 'Sepang' if r['Circuit']['Location']['locality'] == 'Kuala Lumpur' else r['Circuit']['Location']['locality']
spr = collections.defaultdict(float)
for r in sprints:
    for e in r['SprintResults']:
        spr[(int(r['round']), e['Driver']['driverId'])] += float(e['points'])


def cell(e):
    if e['positionText'].isdigit() and FINISHED.match(e['status']):
        return 'P' + e['positionText']
    if e['positionText'].isdigit():
        return f"{'Disqualified' if e['status'] == 'Disqualified' else 'Retired'} (classified P{e['positionText']})"
    return {'R': 'Retired', 'W': 'Did not start', 'D': 'Disqualified', 'N': 'Not classified', 'E': 'Excluded'}.get(e['positionText'], e['status'])


n = 0
for page in sorted(glob.glob(ROOT + 'driver-*.html')):
    did = page.split('driver-', 1)[1][:-5]
    s = open(page, encoding='utf-8').read()
    m = re.search(r'(2026 season results">.*?<tbody>\n).*?(\n\s*</tbody>)', s, flags=re.S)
    if not m:
        continue
    rows, total = [], 0.0
    for r in races:
        e = next((x for x in r['Results'] if x['Driver']['driverId'] == did), None)
        if not e:
            continue
        pts = float(e['points']) + spr[(int(r['round']), did)]
        total += pts
        rows.append(f'<tr class="standings-row"><td>{r["round"]}</td><td>{LOC(r)}</td><td>{cell(e)}</td><td>{pts:g}</td></tr>')
    if abs(total - OFFICIAL.get(did, 0)) > 0.01:
        raise SystemExit(f'{did}: season log adds up to {total:g}, official standings say {OFFICIAL.get(did)} — not written')
    s = s.replace(m.group(0), m.group(1) + '\n'.join(rows) + m.group(2), 1)
    open(page, 'w', encoding='utf-8', newline='').write(s)
    n += 1
    print(f'  {did:16} {len(rows):2} races, {total:g} pts = official')
print(n, 'season logs written; every one adds up to the official points total')
