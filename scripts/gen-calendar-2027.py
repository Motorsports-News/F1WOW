"""Put the 2027 calendar on calendar.html (static, crawlable) above the 2026 results grid.
Source: F1/FIA calendar approved by the World Motor Sport Council, 16 Sep 2026 (via PlanetF1, McLaren, RaceFans).
Re-run after any calendar change; it owns <!-- BUILD:CAL2027:START/END --> and data/calendar-2027.json."""
import json
import re
import sys

sys.stdout.reconfigure(encoding='utf-8')
from season import ROOT  # noqa: E402
# (round, grand prix, circuit, city, weekend label, race date ISO, sprint)
RACES = [
    (1, 'Bahrain', 'Bahrain International Circuit', 'Sakhir', 'Mar 12–14', '2027-03-14', True),
    (2, 'Saudi Arabia', 'Jeddah Corniche Circuit', 'Jeddah', 'Mar 19–21', '2027-03-21', False),
    (3, 'Australia', 'Albert Park', 'Melbourne', 'Apr 2–4', '2027-04-04', True),
    (4, 'Japan', 'Suzuka', 'Suzuka', 'Apr 9–11', '2027-04-11', True),
    (5, 'China', 'Shanghai International Circuit', 'Shanghai', 'Apr 16–18', '2027-04-18', False),
    (6, 'Miami', 'Miami International Autodrome', 'Miami', 'Apr 30 – May 2', '2027-05-02', False),
    (7, 'Canada', 'Circuit Gilles Villeneuve', 'Montreal', 'May 21–23', '2027-05-23', True),
    (8, 'Monaco', 'Circuit de Monaco', 'Monte Carlo', 'Jun 4–6', '2027-06-06', True),
    (9, 'Portugal', 'Algarve International Circuit', 'Portimão', 'Jun 18–20', '2027-06-20', False),
    (10, 'Great Britain', 'Silverstone', 'Silverstone', 'Jul 2–4', '2027-07-04', True),
    (11, 'Austria', 'Red Bull Ring', 'Spielberg', 'Jul 9–11', '2027-07-11', False),
    (12, 'Belgium', 'Spa-Francorchamps', 'Spa', 'Jul 23–25', '2027-07-25', False),
    (13, 'Hungary', 'Hungaroring', 'Budapest', 'Jul 30 – Aug 1', '2027-08-01', False),
    (14, 'Italy', 'Monza', 'Monza', 'Sep 3–5', '2027-09-05', True),
    (15, 'Spain', 'Madring', 'Madrid', 'Sep 10–12', '2027-09-12', False),
    (16, 'Azerbaijan', 'Baku City Circuit', 'Baku', 'Sep 24–26', '2027-09-26', False),
    (17, 'Turkey', 'Istanbul Park', 'Istanbul', 'Oct 1–3', '2027-10-03', False),
    (18, 'Singapore', 'Marina Bay', 'Singapore', 'Oct 8–10', '2027-10-10', False),
    (19, 'United States', 'Circuit of the Americas', 'Austin', 'Oct 22–24', '2027-10-24', False),
    (20, 'Mexico City', 'Autódromo Hermanos Rodríguez', 'Mexico City', 'Oct 29–31', '2027-10-31', False),
    (21, 'São Paulo', 'Interlagos', 'São Paulo', 'Nov 5–7', '2027-11-07', True),
    (22, 'Las Vegas', 'Las Vegas Strip Circuit', 'Las Vegas', 'Nov 18–20', '2027-11-20', False),
    (23, 'Qatar', 'Lusail International Circuit', 'Lusail', 'Dec 3–5', '2027-12-05', True),
    (24, 'Abu Dhabi', 'Yas Marina', 'Abu Dhabi', 'Dec 10–12', '2027-12-12', True),
]
assert len(RACES) == 24 and sum(r[6] for r in RACES) == 10

json.dump({'season': 2027, 'source': 'FIA WMSC, 16 Sep 2026', 'testing': {'venue': 'Bahrain', 'dates': 'Feb 24–27'},
           'races': [dict(zip(('round', 'name', 'circuit', 'city', 'dates', 'raceDate', 'sprint'), r)) for r in RACES]},
          open(ROOT + 'data/calendar-2027.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

rows = '\n'.join(f'''                        <li class="cal-row" data-race="{iso}">
                            <span class="cal-rd">{rd}</span>
                            <span class="cal-dates">{dates}</span>
                            <span class="cal-gp"><b>{name}</b><small>{circuit}{', ' + city if city not in circuit and city != name else ''}</small></span>
                            <span class="cal-fmt">{'Sprint' if sprint else ''}</span>
                        </li>''' for rd, name, circuit, city, dates, iso, sprint in RACES)

BLOCK = f'''<!-- BUILD:CAL2027:START -->
            <section class="schedule-section cal27" aria-labelledby="cal27h">
                <div class="section-header">
                    <h2 id="cal27h">2027 Race Calendar</h2>
                    <span class="race-count">24 Rounds &middot; 10 Sprints</span>
                </div>
                <p class="hub-intro cal-intro">Twenty-four rounds from Bahrain in March to Abu Dhabi in December. Portugal and Turkey return,
                    and there are ten Sprint weekends, up from six. Pre-season testing is in Bahrain, February 24&ndash;27.</p>
                <ol class="cal-list" aria-label="2027 Formula 1 calendar">
{rows}
                </ol>
                <script>(function () {{ var t = Date.now(), r = [].find.call(document.querySelectorAll('.cal-row'), function (x) {{ return new Date(x.dataset.race + 'T23:59:00Z').getTime() > t; }}); if (r) r.classList.add('is-next'); }})();</script>
                <p class="cal-note">Approved by the FIA World Motor Sport Council on September 16, 2026. Session times are published closer to each race. The Middle East rounds (Bahrain, Saudi Arabia, Qatar, Abu Dhabi) depend on the situation in the region.</p>
            </section>
            <!-- BUILD:CAL2027:END -->'''

CSS = '''
    <style>/* calendar 2027 list (gen-calendar-2027.py) */
        .cal-intro { color: var(--text-muted); line-height: 1.75; max-width: 820px; margin: 0 0 24px; font-size: 1.02rem; }
        .cal-list { list-style: none; margin: 0; padding: 0; border-top: 1px solid rgba(255, 255, 255, 0.12); }
        .cal-row { display: grid; grid-template-columns: 2.5rem 9.5rem minmax(0, 1fr) 4.5rem; align-items: baseline; gap: 16px;
            padding: 14px 4px; border-bottom: 1px solid rgba(255, 255, 255, 0.12); }
        .cal-rd { font-family: 'Barlow Condensed', sans-serif; font-weight: 700; font-size: 1.15rem; color: rgba(255, 255, 255, 0.55); font-variant-numeric: tabular-nums; }
        .cal-dates { color: rgba(255, 255, 255, 0.85); font-variant-numeric: tabular-nums; white-space: nowrap; }
        .cal-gp b { font-family: 'Barlow Condensed', sans-serif; font-weight: 700; font-size: 1.3rem; text-transform: uppercase; letter-spacing: 0.01em; color: #fff; margin-right: 10px; }
        .cal-gp small { color: rgba(255, 255, 255, 0.65); font-size: 0.9rem; }
        .cal-fmt { color: var(--f1-red, #E10600); font-family: 'Barlow Condensed', sans-serif; font-weight: 700; text-transform: uppercase; font-size: 1rem; text-align: right; }
        .cal-row.is-next { background: rgba(255, 255, 255, 0.05); }
        .cal-row.is-next .cal-rd { color: #fff; }
        .cal-note { color: rgba(255, 255, 255, 0.6); font-size: 0.9rem; line-height: 1.6; margin: 14px 0 56px; max-width: 820px; }
        @media (max-width: 640px) {
            .cal-row { grid-template-columns: 2rem minmax(0, 1fr) auto; grid-template-areas: "rd gp fmt" "rd dates fmt"; gap: 2px 12px; }
            .cal-rd { grid-area: rd; }
            .cal-gp { grid-area: gp; }
            .cal-dates { grid-area: dates; font-size: 0.9rem; }
            .cal-fmt { grid-area: fmt; align-self: center; }
            .cal-gp b { display: block; font-size: 1.2rem; }
            .cal-gp small { display: block; }
        }
    </style>
    <!-- /calendar 2027 css -->'''

p = ROOT + 'calendar.html'
s = open(p, encoding='utf-8').read()
if '<!-- BUILD:CALENDAR:START -->' in s:   # the page is now owned by gen-calendar-page.py (tabs, filters, 2026 results)
    print('calendar.html is built by gen-calendar-page.py: only data/calendar-2027.json written')
    sys.exit(0)
if '<!-- BUILD:CAL2027:START -->' in s:
    s = re.sub(r'<!-- BUILD:CAL2027:START -->.*?<!-- BUILD:CAL2027:END -->', lambda m: BLOCK, s, flags=re.S)
else:
    anchor = '            <!-- Race Schedule Section -->'
    assert s.count(anchor) == 1
    s = s.replace(anchor, '            ' + BLOCK + '\n\n' + anchor)
if '<!-- /calendar 2027 css -->' in s:
    s = re.sub(r'\n    <style>/\* calendar 2027 list.*?<!-- /calendar 2027 css -->', lambda m: CSS, s, flags=re.S)
else:
    assert s.count('</head>') == 1
    s = s.replace('</head>', CSS.lstrip('\n') + '\n</head>')

# page copy: 2027 first, 2026 below as results
rep = [
    ('<title>2026 F1 Race Calendar - F1wow News</title>', '<title>F1 2027 Calendar: All 24 Races and Sprints - F1wow News</title>'),
    ('<meta property="og:title" content="2026 F1 Race Calendar - F1wow News">', '<meta property="og:title" content="F1 2027 Calendar: All 24 Races and Sprints - F1wow News">'),
    ('<meta name="twitter:title" content="2026 F1 Race Calendar - F1wow News">', '<meta name="twitter:title" content="F1 2027 Calendar: All 24 Races and Sprints - F1wow News">'),
    ('<meta name="description" content="F1 2026 Race Calendar - Complete schedule of Formula 1 Grand Prix races with dates, venues, and countdown to upcoming events.">',
     '<meta name="description" content="The 2027 Formula 1 calendar: all 24 races with dates, circuits and the 10 Sprint weekends, plus every 2026 race and winner.">'),
    ('<p class="hero-subtitle">Complete 2026 Formula 1 Race Schedule</p>', '<p class="hero-subtitle">The 2027 Formula 1 schedule, and every 2026 race</p>'),
    ('<h2>2026 Race Calendar</h2>', '<h2>2026 Season: Races and Winners</h2>'),
]
for a, b in rep:
    if a in s:
        s = s.replace(a, b)
    else:
        assert b in s, 'missing: ' + a[:60]
open(p, 'w', encoding='utf-8', newline='').write(s)
print('calendar.html: 2027 calendar written,', len(RACES), 'rounds')
