"""2027 pre-season guide: launch dates, the Bahrain test and the opener.
Facts: PlanetF1 (17 Dec 2026), GPFans (13 Dec 2026), RacingNews365 (Jun and Sep 2026), News of Bahrain (16 Sep 2026); calendar from data/calendar-2027.json.
Numbers about 2026 come from the verified season facts (scripts/scratch-audit/season-review-facts.json, written by gen-season-review-2026.py).
Every date/claim carries its status (confirmed / reported / expected) in the text. Run: python scripts/gen-pre-season-2027.py"""
import datetime
import json
import sys

sys.path.insert(0, 'E:/Insta/scripts')
import article_kit as K  # noqa: E402

SLUG = 'f1-2027-pre-season-guide-launches-testing-opener.html'
F = json.load(open('E:/Insta/scripts/scratch-audit/season-review-facts.json', encoding='utf-8'))
CAL = {r['round']: r for r in json.load(open('E:/Insta/data/calendar-2027.json', encoding='utf-8'))['races']}
assert CAL[1]['name'] == 'Bahrain' and CAL[1]['raceDate'] == '2027-03-14' and CAL[1]['sprint'] is True and CAL[2]['dates'] == 'Mar 19\u201321'

D = datetime.date
williams, ferrari, milan = D(2027, 2, 8), D(2027, 2, 17), D(2027, 2, 18)
test_start, test_end = D(2027, 2, 24), D(2027, 2, 27)
opener_start, opener_race = D(2027, 3, 12), D(2027, 3, 14)
assert [d.strftime('%a') for d in (williams, ferrari, milan, test_start, test_end, opener_start, opener_race)] == ['Mon', 'Wed', 'Thu', 'Wed', 'Sat', 'Fri', 'Sun']
assert opener_start == D.fromisoformat(CAL[1]['raceDate']) - datetime.timedelta(days=2)
gap_launch_test = (test_start - milan).days
test_len = (test_end - test_start).days + 1
gap_test_race = (opener_start - test_end).days
assert (gap_launch_test, test_len, gap_test_race) == (6, 4, 13)
launch_span = (milan - williams).days
assert launch_span == 10

# verified 2026 numbers used in the "what to watch" section
rb_late, merc_late = F['late_c']['Red Bull'], F['late_c']['Mercedes']
assert (rb_late, merc_late) == (222.0, 198.0)
ret = F['retire_team']
assert ret['Aston Martin'] == 24 and ret['Cadillac F1 Team'] == 17
assert F['team_points']['Cadillac F1 Team'] == 0 and F['team_points']['Audi'] == 29 and F['team_wins']['Mercedes'] == 13

fmt = lambda d: f'{d.strftime("%a")} {d.day} {d.strftime("%b")}'  # noqa: E731

TL_CSS = '''
.tl{list-style:none;margin:22px 0 8px;padding:0;display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:0;counter-reset:tl}
.tl li{position:relative;padding:22px 14px 4px 0}
.tl li::before{content:'';position:absolute;top:6px;left:0;right:0;height:2px;background:rgba(255,255,255,.22)}
.tl li::after{content:'';position:absolute;top:0;left:0;width:14px;height:14px;border-radius:50%;background:var(--dot,#E10600)}
.tl .d{display:block;font-family:'Barlow Condensed',sans-serif;font-weight:700;font-size:1.7rem;line-height:1.05;color:#fff;text-transform:uppercase}
.tl .t{display:block;margin-top:4px;color:#fff;font-weight:600;font-size:.95rem;line-height:1.3}
.tl .s{display:block;margin-top:4px;font-size:.84rem;line-height:1.35;color:rgba(255,255,255,.66)}
@media (max-width:760px){.tl{grid-template-columns:1fr}.tl li{padding:0 0 18px 30px}.tl li::before{top:0;bottom:0;left:6px;right:auto;width:2px;height:auto}.tl li::after{top:2px}}
.keytab{width:100%;border-collapse:collapse;font-size:.95rem;margin:14px 0 4px}
.keytab th{text-align:left;font-size:.78rem;letter-spacing:.06em;text-transform:uppercase;color:rgba(255,255,255,.6);padding:8px 10px;border-bottom:1px solid rgba(255,255,255,.18)}
.keytab td{padding:9px 10px;border-bottom:1px solid rgba(255,255,255,.08);color:rgba(255,255,255,.9);vertical-align:top}
.keytab td:first-child{white-space:nowrap;color:#fff;font-weight:600}
.keytab .st{color:rgba(255,255,255,.7)}
@media (max-width:640px){.keytab{font-size:.88rem}.keytab th,.keytab td{padding:8px 6px}}
'''

timeline = f'''                    <ol class="tl" id="keyDates" aria-label="Key dates before the 2027 season">
                        <li style="--dot:#27F4D2"><span class="d">{fmt(williams)}</span><span class="t">Williams FW50 launch</span><span class="s">Confirmed by Williams (per PlanetF1)</span></li>
                        <li style="--dot:#E8002D"><span class="d">{fmt(ferrari)}</span><span class="t">Ferrari SF-27 launch, Maranello</span><span class="s">Confirmed by Ferrari&rsquo;s CEO; their own event</span></li>
                        <li style="--dot:#FF8700"><span class="d">{fmt(milan)}</span><span class="t">F1 season launch, Milan</span><span class="s">Expected: all teams, Unipol Dome</span></li>
                        <li style="--dot:#5B8FE0"><span class="d">{test_start.day}&ndash;{test_end.day} Feb</span><span class="t">Pre-season test, Bahrain</span><span class="s">The only test: four days at Sakhir</span></li>
                        <li style="--dot:#E10600"><span class="d">{opener_start.day}&ndash;{opener_race.day} Mar</span><span class="t">Bahrain Grand Prix</span><span class="s">Round 1, with a Sprint</span></li>
                    </ol>
'''

table = '''                    <div class="table-wrap"><table class="keytab">
                        <thead><tr><th scope="col">Date</th><th scope="col">What</th><th scope="col">Status</th></tr></thead>
                        <tbody>
                            <tr><td>Mon 8 Feb</td><td>Williams FW50 launch</td><td class="st">Confirmed by Williams (PlanetF1)</td></tr>
                            <tr><td>Wed 17 Feb</td><td>Ferrari SF-27 launch at Maranello, Ferrari&rsquo;s own event</td><td class="st">Confirmed by Ferrari CEO Benedetto Vigna (RacingNews365)</td></tr>
                            <tr><td>Wed 17 Feb</td><td>Alpine A527 launch, Milan</td><td class="st">Reported (GPblog)</td></tr>
                            <tr><td>Thu 18 Feb</td><td>F1 season launch in Milan, Unipol Dome; events across the city 18&ndash;20 Feb</td><td class="st">Expected, all teams to show their 2027 liveries</td></tr>
                            <tr><td>Wed 24 &ndash; Sat 27 Feb</td><td>Pre-season test, Bahrain International Circuit</td><td class="st">Scheduled; daily session times not announced</td></tr>
                            <tr><td>Fri 12 &ndash; Sun 14 Mar</td><td>Bahrain Grand Prix, round 1</td><td class="st">On the approved 2027 calendar</td></tr>
                            <tr><td>Fri 19 &ndash; Sun 21 Mar</td><td>Saudi Arabian Grand Prix, round 2</td><td class="st">On the approved 2027 calendar</td></tr>
                        </tbody>
                    </table></div>
'''

gaps = K.bar_list([
    ('Milan launch to first test day', gap_launch_test, f'{gap_launch_test} days', f'{fmt(milan)} to {fmt(test_start)}', False),
    ('The test itself', test_len, f'{test_len} days', f'{fmt(test_start)} to {fmt(test_end)}', False),
    ('Last test day to opening race weekend', gap_test_race, f'{gap_test_race} days', f'{fmt(test_end)} to {fmt(opener_start)}', False),
], 'Days between the Milan launch, the Bahrain test and the Bahrain Grand Prix', 'gapBars',
    'Counted from the dates above. The test and the opener are at the same circuit, so teams can keep cars and equipment on site between them (GPFans).')

a = K.Article(SLUG)
a.meta(title='F1 2027 Pre-Season Guide: Launch and Testing Dates',
       h1='F1 2027 Pre-Season Guide: Launches, Testing and the Opener',
       desc='Williams on 8 Feb, Ferrari on 17 Feb, F1 in Milan on 18 Feb, one four-day Bahrain test on 24-27 Feb, then the 12 March opener. What is confirmed.',
       date='2026-12-20', crumb='2027 Pre-Season Guide', event='2027 Formula 1 pre-season')
a.accent('#E10600').css(K.CHART_CSS + TL_CSS)

body = (
    K.hero('Guide', '2026-12-20', 'December 20, 2026', 'F1 2027 Pre-Season Guide: Launches, Testing and the Opener',
           'Every date between now and the first Grand Prix: the car launches, the one Bahrain test, and the opener on March 12. What is confirmed, and what is only reported. Updated January 1.', 5)
    + K.intro('December 20',
              f'The 2027 season starts with a very short build-up. Williams show their FW50 on {fmt(williams)}, Ferrari follow with the SF-27 on {fmt(ferrari)}, and Formula 1 stages a launch event in Milan on {fmt(milan)}. '
              f'Then comes one pre-season test, four days in Bahrain from {fmt(test_start)} to {fmt(test_end)}, and the Bahrain Grand Prix opens the championship on March {opener_start.day}&ndash;{opener_race.day}. '
              'Here is each date, with its status.')
    + K.stat_slate('Pre-season testing', '4 days', 'one test, at Bahrain International Circuit, before round 1',
                   [('Launches', f'{fmt(williams)[4:]} &ndash; {fmt(milan)[4:]}'), ('Test', f'{test_start.day}&ndash;{test_end.day} Feb'), ('Opener', f'{opener_start.day}&ndash;{opener_race.day} Mar')])
    + K.section('The key dates', timeline, table,
                K.note('Updated January 1, 2027. An earlier version said only Williams had confirmed a date. Ferrari had confirmed February 17 as well, and Alpine&rsquo;s date has been reported since. The other eight teams have no confirmed car launch date yet.'))
    + K.section('Car launches and the Milan show',
                f'Williams are first: the FW50 is unveiled on {fmt(williams)}, a date the team has confirmed itself. Ferrari have said their car is the SF-27 and will be shown on {fmt(ferrari)}, '
                'at an event of their own in Maranello. PlanetF1 quotes Ferrari&rsquo;s Benedetto Vigna as saying the Milan event is organised by Formula 1 while Ferrari hold their own show a day earlier.',
                f'The next day, {fmt(milan)}, is the Formula 1 launch in Milan, a live show at the Unipol Dome with events across the city from 18 to 20 February. All teams are expected to show their 2027 liveries there. '
                'Alpine are reported to be showing the A527 in Milan on 17 February. Aston Martin, Audi, Cadillac, Haas, McLaren, Mercedes, Racing Bulls and Red Bull have no confirmed car launch date yet, and some may simply unveil at the show.')
    + K.section('The Bahrain test',
                f'Teams get one test: {test_len} days, {fmt(test_start)} to {fmt(test_end)}, at the Bahrain International Circuit in Sakhir. That is a day longer than the three-day tests of previous years, '
                'and the 2027 FIA rulebook allows no other group test before the season. It is also a much smaller programme than in 2026, when teams had a private five-day test in Barcelona in January, with each team allowed to run on three of the days, '
                'and then two three-day tests in Bahrain.',
                'The daily session times have not been announced. GPFans expects roughly 7am to 4pm, based on previous Bahrain tests, but that is not confirmed and no time zone is given. '
                'None of the sources we read mention changes to tyre allocation or running limits.',
                gaps)
    + K.section('What to look for',
                f'Testing times mean very little on their own, because teams run different fuel loads and engine modes. Four days is short, so these are the questions the data from 2026 makes worth asking.',
                f'<p><strong>Does Red Bull&rsquo;s late surge carry over?</strong> Red Bull won five of the last eight rounds of 2026 and outscored Mercedes {rb_late:g} to {merc_late:g} in that stretch, '
                f'after Mercedes had won 11 of the first 15 rounds. Mercedes still finished with {F["team_wins"]["Mercedes"]} wins in 23 races.</p>',
                f'<p><strong>Reliability.</strong> Aston Martin had {ret["Aston Martin"]} retirements across 23 races in 2026 and Cadillac {ret["Cadillac F1 Team"]}, the most on the grid. With four days to fix problems, '
                'the long-run laps matter more than the fastest single lap.</p>',
                f'<p><strong>The newer teams.</strong> Cadillac scored no points in their first season, and Audi finished eighth on {F["team_points"]["Audi"]:g}. Both will want to show progress before the first race.</p>')
    + K.section('Then the season starts',
                f'The Bahrain Grand Prix is round 1 on March {opener_start.day}&ndash;{opener_race.day}, and reports say it will be the first Sprint weekend in the history of the Bahrain race. '
                'Saudi Arabia follows on March 19&ndash;21. The Middle East rounds depend on the regional situation, so dates there can still change; our '
                '<a href="calendar.html">2027 calendar page</a> shows all 24 rounds and lets you add any weekend to your own calendar. '
                'Session times for the race weekends are not published yet, so our <a href="how-to-watch-f1.html">how to watch guide</a> and the Race Hub will be updated as they arrive. '
                'The cars change too: see our <a href="f1-2027-engine-rules-explained.html">2027 engine rules explainer</a>. For how the 2026 title was decided, read the <a href="f1-2026-season-review-antonelli-title-in-numbers.html">season review</a>.')
    + K.end_content())

a.body(body)
a.related([
    ('calendar.html', 'Calendar', 'The 2027 F1 Calendar: 24 Rounds, 10 Sprints'),
    ('f1-2026-season-review-antonelli-title-in-numbers.html', 'Season Review', 'Antonelli&rsquo;s Title Year: The 2026 F1 Season in Numbers'),
    ('how-to-watch-f1.html', 'Guide', 'How to Watch F1 in 2026'),
    ('f1-2026-regulations-explained.html', 'Explainer', 'F1 2026 Regulations Explained'),
])
a.share('F1 2027 pre-season guide: launch dates, the one Bahrain test and the March 12 opener.')
a.js(K.COUNTDOWN_JS + '\n' + K.STRIP_JS)
a.write()

K.add_to_manifest({
    'slug': SLUG,
    'title': 'F1 2027 Pre-Season Guide: Launch and Testing Dates',
    'featuredTitle': 'F1 2027 Pre-Season Guide: Launches, Testing and the Opener',
    'excerpt': 'Williams show their FW50 on February 8, Ferrari follow on the 17th and F1 stages a Milan launch on the 18th. Then one four-day Bahrain test, February 24-27, before the March 12 opener.',
    'date': '2026-12-20', 'category': 'news', 'label': 'Guide', 'event': '2027 Pre-Season',
    'visualSelector': '#keyDates',
    'visualAlt': 'Timeline of the 2027 pre-season: Williams launch 8 Feb, Ferrari 17 Feb, F1 Milan launch 18 Feb, Bahrain test 24-27 Feb, Bahrain Grand Prix 12-14 March',
})
print('ok', SLUG)
