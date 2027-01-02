"""Builds the interactive calendar block of calendar.html: tabs (2027 schedule | 2026 results), sprint filter, expandable rows,
next-race banner and .ics downloads (behaviour in js/calendar.js).
 - 2027: data/calendar-2027.json (FIA WMSC, 16 Sep 2026; written by gen-calendar-2027.py)
 - 2026: data/api/2026 (official results): winner, podium, pole (P1 starter), fastest lap, sprint winner, race-report link.
Owns <!-- BUILD:CALENDAR:START/END --> and the calendar css block. Run: python scripts/gen-calendar-page.py"""
import collections
import datetime
import html
import json
import os
import re
import sys

sys.stdout.reconfigure(encoding='utf-8')
from season import ROOT, mrdata  # noqa: E402
MON = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
TEAM_COL = {'mercedes': '#27F4D2', 'red_bull': '#5B8FE0', 'mclaren': '#FF8700', 'ferrari': '#E8002D'}
esc = html.escape
fmt = lambda iso: f'{MON[int(iso[5:7]) - 1]} {int(iso[8:10])}'  # noqa: E731

# ---------------------------------------------------------------- 2027
DONE = {int(x['round']): x for x in (mrdata(2027, 'results') or {'RaceTable': {'Races': []}})['RaceTable']['Races']}
cal = json.load(open(ROOT + 'data/calendar-2027.json', encoding='utf-8'))
R27 = cal['races']
assert len(R27) == 24 and sum(r['sprint'] for r in R27) == 10
for r in R27:  # a weekend lasts three days and the race is the last one
    race = datetime.date.fromisoformat(r['raceDate'])
    assert race.weekday() in (5, 6), r['name']   # Sunday, except the Las Vegas night race on Saturday
    r['start'] = (race - datetime.timedelta(days=2)).isoformat()


MONTHS_FULL = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']


def tile(start_iso, race_iso):
    """Date tile: small month label + big day range (race weekend) or single day (a past race)."""
    a, b = datetime.date.fromisoformat(start_iso), datetime.date.fromisoformat(race_iso)
    if a == b:
        return f'<span class="cal-date"><small>{MON[b.month - 1]}</small><b>{b.day}</b></span>'
    if a.month == b.month:
        return f'<span class="cal-date"><small>{MON[b.month - 1]}</small><b>{a.day}&ndash;{b.day}</b></span>'
    return f'<span class="cal-date"><small>{MON[a.month - 1]}&ndash;{MON[b.month - 1]}</small><b>{a.day}&ndash;{b.day}</b></span>'


def group_by_month(items, year):
    """items: [(race_iso, html)] in order -> one <div class="cal-month"> per race month, each with a grid of cards."""
    out, cur, bucket = [], None, []
    for iso, h in items + [(None, None)]:
        m = iso[:7] if iso else None
        if cur is not None and m != cur:
            out.append(f'                    <div class="cal-month"><h3 class="cal-month-h">{MONTHS_FULL[int(cur[5:]) - 1]} {year}</h3><ol class="cal-grid">\n' + '\n'.join(bucket) + '\n                    </ol></div>')
            bucket = []
        cur = m
        if h:
            bucket.append(h)
    return '\n'.join(out)


def done27(r):
    """(winner line, podium + facts) once the round has an official result, else ('', '')."""
    race = DONE.get(r['round'])
    if not race:
        return '', ''
    full = lambda e: esc(e['Driver']['givenName'] + ' ' + e['Driver']['familyName'])  # noqa: E731
    top = race['Results'][:3]
    podium = ''.join(f'<li><span class="p">P{e["position"]}</span> {full(e)}</li>' for e in top)
    return f'<span class="cal-winner">Winner: {full(top[0])}</span>', f'<ol class="cal-podium" aria-label="Podium">{podium}</ol>'


# circuits that have a guide page (scripts/gen-circuit.py)
GUIDE = {n: f'<a class="cal-link" href="circuit-{f}.html">Circuit guide</a>' for n, f in (('Bahrain', 'bahrain'), ('Saudi Arabia', 'saudi-arabia'), ('Australia', 'australia'))}


def row27(r):
    won, podium = done27(r)
    place = r['circuit'] + (', ' + r['city'] if r['city'] not in r['circuit'] and r['city'] != r['name'] else '')
    fmt_txt = 'Sprint weekend: Sprint plus Grand Prix' if r['sprint'] else 'Standard weekend: one Grand Prix'
    return f"""                        <li><details class="cal-item" data-race="{r['raceDate']}" data-start="{r['start']}" data-sprint="{int(r['sprint'])}" data-name="{esc(r['name'])} Grand Prix" data-place="{esc(place)}" data-dates="{esc(r['dates'])}">
                            <summary class="cal-card">{tile(r['start'], r['raceDate'])}<span class="cal-main"><span class="cal-rd">Round {r['round']}</span><b class="cal-name">{esc(r['name'])}</b><small>{esc(place)}</small>{won}</span><span class="cal-tag">{'Sprint' if r['sprint'] else ''}</span></summary>
                            <div class="cal-more">{podium}
                                <dl><div><dt>Circuit</dt><dd>{esc(r['circuit'])}</dd></div><div><dt>Location</dt><dd>{esc(r['city'])}</dd></div><div><dt>Weekend</dt><dd>{esc(r['dates'])}, 2027</dd></div><div><dt>Format</dt><dd>{fmt_txt}</dd></div></dl>
                                <p class="cal-actions"><button type="button" class="cal-link" data-ics="one">Add to calendar</button>{GUIDE.get(r['name'], '')}<a class="cal-link" href="how-to-watch-f1.html">How to watch</a></p>
                            </div>
                        </details></li>"""


panel27 = f'''                <div class="cal-panel" id="panel27" role="tabpanel" aria-labelledby="tab27">
                    <h2 class="cal-h2">2027 Race Calendar</h2>
                    <p class="cal-intro">Twenty-four rounds from Bahrain in March to Abu Dhabi in December. Portugal and Turkey return, and there are ten Sprint weekends, up from six. Pre-season testing is in Bahrain, {esc(cal['testing']['dates'])}.</p>
                    <div class="cal-next" id="calNext" hidden><div><span class="cal-next-label">Next race</span><b id="calNextName"></b><span id="calNextDates"></span></div><div class="cal-next-count"><b id="calNextDays"></b><span>days to go</span></div></div>
                    <div class="cal-tools"><div class="cal-filter" role="group" aria-label="Filter races"><button type="button" class="cal-fbtn" data-filter="all" aria-pressed="true">All 24 rounds</button><button type="button" class="cal-fbtn" data-filter="sprint" aria-pressed="false">Sprint weekends (10)</button></div><button type="button" class="cal-link" data-ics="all">Add all races to calendar</button></div>
                    <p class="cal-count" id="calCount" aria-live="polite"></p>
                    <div class="cal-months" aria-label="2027 Formula 1 calendar">
{group_by_month([(r['raceDate'], row27(r)) for r in R27], 2027)}
                    </div>
                    <p class="cal-note">Approved by the FIA World Motor Sport Council on September 16, 2026. Session times are published closer to each race, so calendar files hold the whole weekend as an all-day event. The Middle East rounds (Bahrain, Saudi Arabia, Qatar, Abu Dhabi) depend on the regional situation, so dates can still change.</p>
                </div>'''

# ---------------------------------------------------------------- 2026
L = lambda n: json.load(open(f'{ROOT}data/api/2026/{n}.json', encoding='utf-8'))['MRData']  # noqa: E731
races = L('results')['RaceTable']['Races']
sprints = {int(s['round']): s for s in L('sprint')['RaceTable']['Races']}
assert len(races) == 23
REPORT = {1: 'australia-gp.html', 2: 'china-gp.html', 3: 'japan-gp-2026.html', 5: 'canada-gp-2026.html', 7: 'hamilton-ferrari-barcelona-win.html',
          10: 'belgian-gp-2026.html', 11: 'hungarian-gp-2026-race.html', 12: 'dutch-gp-2026-race.html',
          23: 'abu-dhabi-gp-2026-race-report-verstappen-red-bull-third.html'}
for rd, f in REPORT.items():
    assert os.path.exists(ROOT + f), f
win_count = collections.Counter(r['Results'][0]['Driver']['code'] for r in races)
champ = L('driverstandings')['StandingsTable']['StandingsLists'][0]['DriverStandings'][0]['Driver']['familyName']
TEAM = {'RB F1 Team': 'Racing Bulls', 'Alpine F1 Team': 'Alpine', 'Haas F1 Team': 'Haas', 'Cadillac F1 Team': 'Cadillac'}
tn = lambda t: TEAM.get(t, t)  # noqa: E731
dot = lambda cid: f'<i class="tdot" style="background:{TEAM_COL.get(cid, "#8a8a95")}"></i>'  # noqa: E731


def row26(r):
    rd = int(r['round'])
    res = r['Results']
    w = res[0]
    name = r['raceName'].split(' in ')[0]
    circ = r['Circuit']['circuitName']
    loc = r['Circuit']['Location']
    place = f"{circ}, {loc['locality'] if loc['locality'] not in circ else loc['country']}"
    if rd == 16:
        place = 'Sepang International Circuit, Malaysia (the relocated Bahrain Grand Prix)'
    pole = next(e for e in res if e['grid'] == '1')
    fl = next(e for e in res if e.get('FastestLap', {}).get('rank') == '1')
    podium = ''.join(f'<li>{dot(e["Constructor"]["constructorId"])}<span class="p">P{e["position"]}</span> {esc(e["Driver"]["givenName"] + " " + e["Driver"]["familyName"])}<small>{esc(tn(e["Constructor"]["name"]))}</small></li>' for e in res[:3])
    extra = f'<div><dt>Sprint winner</dt><dd>{esc(sprints[rd]["SprintResults"][0]["Driver"]["familyName"])}</dd></div>' if rd in sprints else ''
    report = f'<a class="cal-link" href="{REPORT[rd]}">Read the race report</a>' if rd in REPORT else ''
    return f"""                        <li><details class="cal-item">
                            <summary class="cal-card">{tile(r['date'], r['date'])}<span class="cal-main"><span class="cal-rd">Round {rd}</span><b class="cal-name">{esc(name.replace(' Grand Prix', ' GP'))}</b><small>{esc(place)}</small><span class="cal-winner">Winner {dot(w['Constructor']['constructorId'])}{esc(w['Driver']['familyName'])}</span></span><span class="cal-tag">{'Sprint' if rd in sprints else ''}</span></summary>
                            <div class="cal-more">
                                <ol class="cal-podium" aria-label="Podium">{podium}</ol>
                                <dl><div><dt>Pole position</dt><dd>{esc(pole['Driver']['familyName'])}</dd></div><div><dt>Fastest lap</dt><dd>{esc(fl['Driver']['familyName'])}, {esc(fl['FastestLap']['Time']['time'])}</dd></div><div><dt>Laps</dt><dd>{esc(w['laps'])}</dd></div>{extra}</dl>
                                {f'<p class="cal-actions">{report}</p>' if report else ''}
                            </div>
                        </details></li>"""


panel26 = f'''                <div class="cal-panel" id="panel26" role="tabpanel" aria-labelledby="tab26" hidden>
                    <h2 class="cal-h2">2026 Season: Races and Winners</h2>
                    <p class="cal-intro">Twenty-three rounds, from Melbourne in March to Abu Dhabi in December, including Madrid&rsquo;s new street circuit and Formula 1&rsquo;s return to Sepang. {len(win_count)} different drivers won, and {len(sprints)} weekends included a Sprint. Open a race for the podium, pole and fastest lap.</p>
                    <div class="cal-months" aria-label="2026 Formula 1 results">
{group_by_month([(r['date'], row26(r)) for r in races], 2026)}
                    </div>
                    <p class="cal-note">Dates are race days in local time. Poles follow the official rule: the driver who started from the front of the grid. Source: official results.</p>
                </div>'''

BLOCK = f'''<!-- BUILD:CALENDAR:START -->
            <section class="schedule-section cal2" id="calendar" aria-label="Race calendar">
                <div class="cal-tabs" role="tablist" aria-label="Season"><button type="button" role="tab" id="tab27" class="cal-tab" aria-selected="true" aria-controls="panel27" data-tab="2027">2027 schedule</button><button type="button" role="tab" id="tab26" class="cal-tab" aria-selected="false" aria-controls="panel26" data-tab="2026">2026 results</button></div>
{panel27}
{panel26}
            </section>
            <!-- BUILD:CALENDAR:END -->'''

CSS = '''    <style>/* interactive calendar (gen-calendar-page.py) */
        .cal-tabs { display: flex; gap: 28px; border-bottom: 1px solid rgba(255, 255, 255, 0.14); margin: 0 0 26px; }
        .cal-tab { background: none; border: 0; border-bottom: 3px solid transparent; margin-bottom: -1px; padding: 8px 2px 10px; cursor: pointer; color: rgba(255, 255, 255, 0.62);
            font-family: 'Barlow Condensed', sans-serif; font-weight: 700; font-size: 1.35rem; letter-spacing: 0.03em; text-transform: uppercase; }
        .cal-tab:hover { color: #fff; }
        .cal-tab[aria-selected="true"] { color: #fff; border-bottom-color: var(--f1-red, #E10600); }
        .cal-tab:focus-visible, .cal-fbtn:focus-visible, .cal-link:focus-visible, .cal-row:focus-visible { outline: 2px solid #fff; outline-offset: 3px; }
        .cal-h2 { font-family: 'Barlow Condensed', sans-serif; font-size: 2rem; text-transform: uppercase; margin: 0 0 8px; }
        .cal-intro { color: var(--text-muted); line-height: 1.7; max-width: 820px; margin: 0 0 20px; font-size: 1rem; }
        .cal-next { display: flex; justify-content: space-between; align-items: center; gap: 20px; padding: 16px 20px; margin: 0 0 18px; background: rgba(255, 255, 255, 0.05); border: 1px solid rgba(255, 255, 255, 0.12); border-radius: 10px; }
        .cal-next[hidden] { display: none; }
        .cal-next-label { display: block; font-size: 0.78rem; letter-spacing: 0.08em; text-transform: uppercase; color: rgba(255, 255, 255, 0.6); }
        .cal-next b { font-family: 'Barlow Condensed', sans-serif; font-size: 1.7rem; text-transform: uppercase; color: #fff; margin-right: 12px; }
        .cal-next-count { text-align: right; }
        .cal-next-count b { display: block; font-size: 2.6rem; line-height: 1; color: var(--f1-red, #E10600); margin: 0; }
        .cal-next-count span { font-size: 0.8rem; text-transform: uppercase; letter-spacing: 0.06em; color: rgba(255, 255, 255, 0.6); }
        .cal-tools { display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 10px 24px; margin: 0 0 6px; }
        .cal-filter { display: flex; gap: 22px; }
        .cal-fbtn { background: none; border: 0; border-bottom: 2px solid transparent; padding: 6px 0; cursor: pointer; color: rgba(255, 255, 255, 0.65); font: inherit; font-weight: 600; font-size: 0.95rem; }
        .cal-fbtn:hover { color: #fff; }
        .cal-fbtn[aria-pressed="true"] { color: #fff; border-bottom-color: var(--f1-red, #E10600); }
        .cal-link { background: none; border: 0; padding: 6px 0; cursor: pointer; font: inherit; font-size: 0.92rem; color: #fff; text-decoration: underline; text-decoration-color: var(--f1-red, #E10600); text-underline-offset: 4px; }
        .cal-link:hover { color: var(--red-text, #ff5a4d); }
        .cal-count { color: rgba(255, 255, 255, 0.6); font-size: 0.88rem; margin: 6px 0 10px; }
        .cal-month { margin: 0 0 30px; }
        .cal-month[hidden] { display: none; }
        .cal-month-h { font-family: 'Barlow Condensed', sans-serif; font-size: 1.15rem; letter-spacing: 0.09em; text-transform: uppercase; color: rgba(255, 255, 255, 0.6); margin: 0 0 12px; padding-bottom: 8px; border-bottom: 1px solid rgba(255, 255, 255, 0.12); }
        .cal-grid { list-style: none; margin: 0; padding: 0; display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 12px; align-items: start; }
        .cal-grid > li[hidden] { display: none; }
        .cal-item { background: rgba(255, 255, 255, 0.035); border: 1px solid rgba(255, 255, 255, 0.12); border-radius: 12px; overflow: hidden; transition: border-color 0.15s ease, background-color 0.15s ease; }
        .cal-item:hover { border-color: rgba(255, 255, 255, 0.32); }
        .cal-item[open] { background: rgba(255, 255, 255, 0.055); border-color: rgba(255, 255, 255, 0.3); }
        .cal-item > summary { list-style: none; cursor: pointer; }
        .cal-item > summary::-webkit-details-marker { display: none; }
        .cal-card { display: grid; grid-template-columns: 4.6rem minmax(0, 1fr) auto; align-items: center; gap: 16px; padding: 14px 16px; }
        .cal-date { display: flex; flex-direction: column; align-items: center; justify-content: center; text-align: center; padding: 8px 4px; background: rgba(255, 255, 255, 0.06); border-radius: 8px; line-height: 1; }
        .cal-date small { font-size: 0.78rem; letter-spacing: 0.1em; text-transform: uppercase; color: rgba(255, 255, 255, 0.65); margin-bottom: 5px; }
        .cal-date b { font-family: 'Barlow Condensed', sans-serif; font-weight: 700; font-size: 1.55rem; color: #fff; white-space: nowrap; }
        .cal-main { display: flex; flex-direction: column; gap: 2px; min-width: 0; }
        .cal-rd { font-size: 0.78rem; letter-spacing: 0.08em; text-transform: uppercase; color: rgba(255, 255, 255, 0.55); }
        .cal-name { font-family: 'Barlow Condensed', sans-serif; font-weight: 700; font-size: 1.5rem; line-height: 1.05; text-transform: uppercase; color: #fff; }
        .cal-main small { color: rgba(255, 255, 255, 0.65); font-size: 0.86rem; line-height: 1.35; }
        .cal-winner { margin-top: 4px; font-size: 0.9rem; color: #fff; font-weight: 600; }
        .cal-tag { font-family: 'Barlow Condensed', sans-serif; font-weight: 700; font-size: 0.95rem; letter-spacing: 0.06em; text-transform: uppercase; color: #ff5a4d; align-self: start; }
        .cal-item.is-next { border-color: rgba(255, 255, 255, 0.55); }
        .cal-item.is-next .cal-rd::after { content: ' \\00b7 next race'; color: #fff; }
        .cal-card:focus-visible { outline: 2px solid #fff; outline-offset: -2px; border-radius: 12px; }
        .tdot { display: inline-block; width: 10px; height: 10px; border-radius: 50%; margin-right: 8px; }
        .cal-more { padding: 4px 18px 18px; border-top: 1px solid rgba(255, 255, 255, 0.1); }
        .cal-more dl { display: grid; grid-template-columns: repeat(auto-fit, minmax(140px, 1fr)); gap: 12px 24px; margin: 14px 0 6px; }
        .cal-more dt { font-size: 0.78rem; letter-spacing: 0.07em; text-transform: uppercase; color: rgba(255, 255, 255, 0.55); }
        .cal-more dd { margin: 2px 0 0; color: #fff; }
        .cal-podium { list-style: none; display: flex; flex-wrap: wrap; gap: 8px 30px; margin: 14px 0 4px; padding: 0; }
        .cal-podium li { color: #fff; }
        .cal-podium .p { font-family: 'Barlow Condensed', sans-serif; font-weight: 700; color: rgba(255, 255, 255, 0.6); margin-right: 6px; }
        .cal-podium small { margin-left: 8px; color: rgba(255, 255, 255, 0.6); }
        .cal-actions { display: flex; gap: 26px; margin: 14px 0 0; }
        .cal-note { color: rgba(255, 255, 255, 0.6); font-size: 0.9rem; line-height: 1.6; margin: 14px 0 56px; max-width: 820px; }
        @media (max-width: 760px) {
            .cal-tabs { gap: 20px; }
            .cal-grid { grid-template-columns: 1fr; }
            .cal-card { grid-template-columns: 4.2rem minmax(0, 1fr) auto; gap: 12px; padding: 12px; }
            .cal-name { font-size: 1.35rem; }
            .cal-next { flex-direction: column; align-items: flex-start; }
            .cal-next-count { text-align: left; }
        }
    </style>
    <!-- /calendar css -->'''

p = ROOT + 'calendar.html'
s = open(p, encoding='utf-8', newline='').read()
nl = '\r\n' if '\r\n' in s else '\n'
s = s.replace('\r\n', '\n')
if '<!-- BUILD:CALENDAR:START -->' in s:
    s = re.sub(r'<!-- BUILD:CALENDAR:START -->.*?<!-- BUILD:CALENDAR:END -->', lambda m: BLOCK, s, flags=re.S)
else:
    s, n = re.subn(r'<!-- BUILD:CAL2027:START -->.*?<!-- BUILD:CAL2027:END -->\s*<!-- Race Schedule Section -->\s*<section class="schedule-section">.*?</section>', lambda m: BLOCK, s, flags=re.S)
    assert n == 1, 'old calendar blocks not found'
if '<!-- /calendar css -->' in s:
    s = re.sub(r'    <style>/\* interactive calendar.*?<!-- /calendar css -->', lambda m: CSS, s, flags=re.S)
else:
    s, n = re.subn(r'    <style>/\* calendar 2027 list.*?<!-- /calendar 2027 css -->', lambda m: CSS, s, flags=re.S)
    assert n == 1, 'old css not found'
if 'js/calendar.js' not in s:
    s = s.replace('</body>', '    <script src="js/calendar.js?v=20261218a"></script>\n</body>', 1)
open(p, 'w', encoding='utf-8', newline='').write(s.replace('\n', nl))
print('calendar.html written:', len(R27), 'rounds 2027,', len(races), 'results 2026,', len(win_count), 'winners')
