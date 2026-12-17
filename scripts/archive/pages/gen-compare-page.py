"""One-off: create compare.html from the stories.html shell (header, footer, consent, analytics).
After creation the page is maintained in place; build-compare-data.py refreshes the teammate table."""
import re
import sys

sys.stdout.reconfigure(encoding='utf-8')
ROOT = 'E:/Insta/'
s = open(ROOT + 'stories.html', encoding='utf-8').read()

TITLE = 'F1 Driver Head-to-Head: Compare 2026 Drivers'
DESC = ('Compare any two drivers on the 2026 Formula 1 grid: qualifying and race head-to-head, points, '
        'podiums, season progression and career records.')
s = s.replace('<title>All Stories - F1wow News</title>', f'<title>{TITLE} - F1wow News</title>')
s = s.replace('https://f1wownews.com/stories.html', 'https://f1wownews.com/compare.html')
s = re.sub(r'(<meta name="description" content=")[^"]*', lambda m: m.group(1) + DESC, s, count=1)
s = re.sub(r'(<meta property="og:description" content=")[^"]*', lambda m: m.group(1) + DESC, s, count=1)
s = s.replace('content="All Stories - F1wow News"', f'content="{TITLE} - F1wow News"')
# nav: no section is "current" here except the new Compare link
s = s.replace('<a href="stories.html" class="nav-link" aria-current="page">Stories</a>', '<a href="stories.html" class="nav-link">Stories</a>')

CSS = '''
    <style>
        .cmp { max-width: 1040px; margin: 0 auto; padding: 36px 20px 64px; }
        .cmp .page-intro { max-width: 68ch; }
        .cmp-pick { display: grid; grid-template-columns: minmax(0, 1fr) auto minmax(0, 1fr); gap: 16px; align-items: end; margin: 26px 0 14px; }
        .cmp-pick label { display: block; font-size: 0.85rem; color: rgba(255,255,255,0.7); margin-bottom: 6px; }
        .cmp-pick select {
            width: 100%; padding: 12px 14px; font: inherit; font-size: 1.05rem; color: #fff;
            background: #1b1b25; border: 1px solid rgba(255,255,255,0.22); border-left: 4px solid var(--c, #888); border-radius: 6px;
        }
        .cmp-vs { font-family: 'Barlow Condensed', sans-serif; font-weight: 800; font-size: 1.6rem; color: rgba(255,255,255,0.5); padding-bottom: 8px; }
        .cmp-quick { display: flex; flex-wrap: wrap; gap: 8px 10px; align-items: center; margin: 4px 0 30px; font-size: 0.9rem; color: rgba(255,255,255,0.7); }
        .cmp-quick button {
            font: inherit; font-size: 0.88rem; color: #fff; background: transparent; cursor: pointer;
            border: 1px solid rgba(255,255,255,0.22); border-radius: 6px; padding: 6px 10px;
        }
        .cmp-quick button:hover, .cmp-quick button[aria-pressed="true"] { border-color: #fff; }

        .cmp-heads { display: grid; grid-template-columns: 1fr 1fr; gap: 0; border-top: 1px solid rgba(255,255,255,0.12); border-bottom: 1px solid rgba(255,255,255,0.12); }
        .cmp-head { padding: 22px 0; display: grid; grid-template-columns: auto 1fr; gap: 4px 16px; align-items: center; }
        .cmp-head.b { padding-left: 24px; border-left: 1px solid rgba(255,255,255,0.12); }
        .cmp-num { grid-row: 1 / span 3; font-family: 'Barlow Condensed', sans-serif; font-weight: 800; font-size: 3.6rem; line-height: 0.9; color: var(--c); }
        .cmp-name { font-family: 'Barlow Condensed', sans-serif; font-weight: 800; text-transform: uppercase; font-size: clamp(1.5rem, 3.2vw, 2.3rem); line-height: 1; color: #fff; }
        .cmp-name a { color: inherit; text-decoration: none; }
        .cmp-name a:hover { color: var(--c); }
        .cmp-sub { color: rgba(255,255,255,0.72); font-size: 0.92rem; }
        .cmp-sub b { color: #fff; font-weight: 600; }

        .cmp h2 { font-family: 'Barlow Condensed', sans-serif; font-weight: 800; text-transform: uppercase; font-size: 1.6rem; margin: 40px 0 6px; color: #fff; }
        .cmp-lede { color: rgba(255,255,255,0.72); margin: 0 0 16px; max-width: 70ch; }

        /* tally: value + bar on each side of a centred label */
        .tally { border-top: 1px solid rgba(255,255,255,0.1); }
        .t-row { display: grid; grid-template-columns: minmax(0, 1fr) 150px minmax(0, 1fr); align-items: center; gap: 12px; padding: 10px 0; border-bottom: 1px solid rgba(255,255,255,0.07); }
        .t-label { text-align: center; color: rgba(255,255,255,0.75); font-size: 0.9rem; line-height: 1.25; }
        .t-side { display: flex; align-items: center; gap: 10px; }
        .t-side.a { flex-direction: row-reverse; }
        .t-bar { flex: 1; height: 10px; background: rgba(255,255,255,0.06); border-radius: 5px; overflow: hidden; display: flex; }
        .t-side.a .t-bar { justify-content: flex-end; }
        .t-bar i { display: block; height: 100%; width: var(--w); background: var(--c); border-radius: 5px; opacity: 0.45; }
        .t-val { min-width: 3.4ch; font-family: 'Barlow Condensed', sans-serif; font-weight: 700; font-size: 1.35rem; color: rgba(255,255,255,0.78); text-align: center; font-variant-numeric: tabular-nums; }
        .t-side.win .t-val { color: #fff; }
        .t-side.win .t-bar i { opacity: 1; }

        /* progression chart */
        .cmp-chart svg { width: 100%; height: auto; display: block; }
        .cmp-chart .grid line { stroke: rgba(255,255,255,0.08); }
        .cmp-chart text { fill: rgba(255,255,255,0.6); font-size: 11px; font-family: 'Chakra Petch', sans-serif; }
        .cmp-chart .end { font-family: 'Barlow Condensed', sans-serif; font-weight: 700; font-size: 15px; }
        .cmp-legend { display: flex; gap: 20px; flex-wrap: wrap; font-size: 0.88rem; color: rgba(255,255,255,0.8); margin-top: 8px; }
        .cmp-legend i { display: inline-block; width: 22px; height: 3px; vertical-align: middle; margin-right: 6px; background: var(--c); }
        .cmp-legend i.dash { background: repeating-linear-gradient(90deg, var(--c) 0 6px, transparent 6px 10px); }

        /* race by race */
        .rbr { width: 100%; border-collapse: collapse; font-variant-numeric: tabular-nums; }
        .rbr th, .rbr td { padding: 8px 10px; border-bottom: 1px solid rgba(255,255,255,0.07); text-align: center; }
        .rbr thead th { color: rgba(255,255,255,0.7); font-weight: 600; font-size: 0.82rem; border-bottom: 1px solid rgba(255,255,255,0.25); }
        .rbr td.r { text-align: left; color: rgba(255,255,255,0.8); white-space: nowrap; }
        .rbr td.r small { color: rgba(255,255,255,0.5); margin-right: 6px; }
        .rbr td.ahead { background: color-mix(in srgb, var(--c) 22%, transparent); color: #fff; font-weight: 600; }
        .rbr td.na { color: rgba(255,255,255,0.35); }
        .rbr th.ca { border-bottom: 2px solid var(--ca); } .rbr th.cb { border-bottom: 2px solid var(--cb); }

        .career { display: grid; grid-template-columns: repeat(6, minmax(0, 1fr)); border-top: 1px solid rgba(255,255,255,0.12); }
        .career div { padding: 14px 10px; border-bottom: 1px solid rgba(255,255,255,0.07); text-align: center; }
        .career dt { color: rgba(255,255,255,0.7); font-size: 0.82rem; margin-bottom: 6px; }
        .career dd { margin: 0; font-family: 'Barlow Condensed', sans-serif; font-weight: 700; font-size: 1.15rem; color: rgba(255,255,255,0.8); }
        .career dd b { color: #fff; }
        .career dd span { color: rgba(255,255,255,0.45); margin: 0 6px; }

        .cmp-share { display: flex; gap: 12px; align-items: center; margin: 34px 0 0; flex-wrap: wrap; }
        .cmp-share button { font: inherit; color: #fff; background: var(--f1-red, #E10600); border: 0; border-radius: 6px; padding: 10px 18px; cursor: pointer;
            font-family: 'Barlow Condensed', sans-serif; font-weight: 700; text-transform: uppercase; letter-spacing: 0.04em; font-size: 1.05rem; }
        .cmp-share span { color: rgba(255,255,255,0.7); font-size: 0.9rem; }

        .tm-table { width: 100%; border-collapse: collapse; font-variant-numeric: tabular-nums; }
        .tm-table th, .tm-table td { padding: 10px 12px; border-bottom: 1px solid rgba(255,255,255,0.07); text-align: left; }
        .tm-table thead th { color: rgba(255,255,255,0.7); font-weight: 600; font-size: 0.85rem; border-bottom: 1px solid rgba(255,255,255,0.25); }
        .tm-table .tm-team { white-space: nowrap; color: #fff; }
        .tm-table .tm-team::before { content: ''; display: inline-block; width: 4px; height: 16px; border-radius: 2px; background: var(--team); margin-right: 10px; vertical-align: -3px; }
        .tm-table .tm-num { font-family: 'Barlow Condensed', sans-serif; font-weight: 700; font-size: 1.1rem; white-space: nowrap; }
        .tm-table a { color: #fff; }
        .cmp-note { color: rgba(255,255,255,0.6); font-size: 0.85rem; margin: 8px 0 0; }
        .table-wrap { overflow-x: auto; -webkit-overflow-scrolling: touch; }

        @media (max-width: 700px) {
            .cmp-pick { grid-template-columns: 1fr; gap: 10px; }
            .cmp-vs { display: none; }
            .cmp-head { grid-template-columns: 1fr; padding: 16px 0; }
            .cmp-head.b { padding-left: 14px; }
            .cmp-num { grid-row: auto; font-size: 2.4rem; }
            .t-row { grid-template-columns: minmax(0, 1fr) 96px minmax(0, 1fr); gap: 8px; }
            .t-label { font-size: 0.8rem; }
            .career { grid-template-columns: repeat(3, minmax(0, 1fr)); }
            .rbr th, .rbr td { padding: 7px 5px; font-size: 0.85rem; }
        }
    </style>'''
s = s.replace('</head>', CSS + '\n</head>', 1)

MAIN = '''    <main class="main" id="main">
        <div class="cmp">
            <h1 class="page-title">Driver head-to-head</h1>
            <p class="page-intro">Pick any two drivers on the 2026 grid and see who comes out on top: qualifying and race battles, points, podiums, how their seasons unfolded round by round, and their career records.</p>

            <div class="cmp-pick">
                <div><label for="pickA">Driver one</label><select id="pickA"></select></div>
                <div class="cmp-vs" aria-hidden="true">VS</div>
                <div><label for="pickB">Driver two</label><select id="pickB"></select></div>
            </div>
            <div class="cmp-quick" id="quickPicks"><span>Teammates:</span></div>

            <div id="cmpApp" aria-live="polite">
                <p class="cmp-lede">Loading the 2026 season&hellip;</p>
            </div>
            <noscript><p class="cmp-lede">The interactive comparison needs JavaScript. The teammate summary below works without it.</p></noscript>

            <h2>Every teammate battle of 2026</h2>
            <p class="cmp-lede">The fairest comparison in Formula 1 is your own team-mate: same car, same team. Here is how every pairing on the current grid stands. Tap a pairing to open it in the tool above.</p>
                <!-- BUILD:TEAMMATES:START -->
                <!-- BUILD:TEAMMATES:END -->
        </div>
    </main>'''
a = s.index('    <main class="main" id="main">')
b = s.index('    </main>') + len('    </main>')
s = s[:a] + MAIN + s[b:]
s = s.replace('<script src="script.js?', '<script src="js/compare.js?v=20261206a" defer></script>\n    <script src="script.js?', 1)
open(ROOT + 'compare.html', 'w', encoding='utf-8', newline='').write(s)
print('wrote compare.html')
