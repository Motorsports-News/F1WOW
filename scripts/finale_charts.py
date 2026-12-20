"""Chart builders for the Abu Dhabi 2026 'what is at stake' explainer (imported by gen-finale-stakes.py).
All charts are static HTML/SVG with real text, so they read without JS and in screenshots."""
import json

CHART_CSS = '''
        /* ---------- reach chart: points now (solid) + the most they can add today (faded) */
        .reach { margin: 22px 0 8px; --gut: 104px; }
        .reach-axis { position: relative; height: 18px; margin: 0 var(--gut) 6px 150px; font-size: 0.72rem; color: rgba(255, 255, 255, 0.55); font-variant-numeric: tabular-nums; }
        .reach-axis span { position: absolute; transform: translateX(-50%); }
        .reach-row { display: grid; grid-template-columns: 150px minmax(0, 1fr); align-items: center; gap: 0; padding: 7px 0; }
        .reach-who { color: var(--f1-white); font-weight: 500; font-size: 0.95rem; line-height: 1.2; }
        .reach-who small { display: block; color: rgba(255, 255, 255, 0.6); font-weight: 400; font-size: 0.78rem; }
        .reach-track { position: relative; height: 26px; margin-right: var(--gut); background-image: linear-gradient(90deg, rgba(255,255,255,0.07) 1px, transparent 1px); background-size: calc(100% / var(--ticks)) 100%; }
        .reach-now, .reach-max { position: absolute; top: 4px; bottom: 4px; border-radius: 3px; }
        .reach-now { left: 0; width: var(--now); background: var(--team); }
        .reach-max { left: var(--now); width: var(--add); background: var(--team); opacity: 0.22; border: 1px dashed var(--team); }
        .reach-num { position: absolute; left: calc(var(--now) + var(--add)); top: 50%; transform: translate(8px, -50%); white-space: nowrap; font-size: 0.82rem; color: rgba(255, 255, 255, 0.75); font-variant-numeric: tabular-nums; }
        .reach-num b { font-family: 'Barlow Condensed', sans-serif; font-size: 1.15rem; color: var(--f1-white); margin-right: 4px; }
        .reach-line { position: absolute; top: -4px; bottom: -4px; left: var(--at); width: 2px; background: var(--f1-white); opacity: 0.8; }
        .reach-legend { display: flex; flex-wrap: wrap; gap: 6px 20px; margin: 10px 0 0 150px; font-size: 0.8rem; color: rgba(255, 255, 255, 0.65); }
        .reach-legend i { display: inline-block; width: 18px; height: 10px; border-radius: 2px; margin-right: 6px; vertical-align: -1px; background: rgba(255, 255, 255, 0.85); }
        .reach-legend i.ghost { background: rgba(255, 255, 255, 0.2); border: 1px dashed rgba(255, 255, 255, 0.7); }
        .reach-legend i.line { width: 2px; height: 14px; vertical-align: -3px; }

        /* ---------- Red Bull vs McLaren season line chart */
        .duel { margin: 22px 0 6px; }
        .duel svg { width: 100%; height: auto; display: block; overflow: visible; }
        .duel .grid line { stroke: rgba(255, 255, 255, 0.08); }
        .duel .ylab, .duel .xlab { fill: rgba(255, 255, 255, 0.8); font-size: 12px; font-family: 'Chakra Petch', sans-serif; }
        .duel .axt { fill: rgba(255, 255, 255, 0.72); font-size: 12px; letter-spacing: 0.05em; text-transform: uppercase; font-family: 'Chakra Petch', sans-serif; }
        .duel .end { font-family: 'Barlow Condensed', sans-serif; font-weight: 700; font-size: 15px; }
        .duel .note { fill: rgba(255, 255, 255, 0.85); font-size: 12px; font-family: 'Chakra Petch', sans-serif; }
        .duel .gapline { stroke: rgba(255, 255, 255, 0.5); stroke-dasharray: 3 3; }

        /* ---------- butterfly: prize money one way, wind tunnel the other */
        .fly { margin: 22px 0 6px; }
        .fly-head, .fly-row { display: grid; grid-template-columns: minmax(0, 1fr) 132px minmax(0, 1fr); align-items: center; gap: 12px; }
        .fly-head { font-size: 0.78rem; color: rgba(255, 255, 255, 0.65); padding-bottom: 8px; border-bottom: 1px solid rgba(255, 255, 255, 0.18); }
        .fly-head span:first-child { text-align: right; }
        .fly-head span:nth-child(2) { text-align: center; }
        .fly-row { padding: 6px 0; }
        .fly-row.live { background: rgba(255, 255, 255, 0.035); }
        .fly-l, .fly-r { position: relative; height: 18px; }
        .fly-l i, .fly-r i { position: absolute; top: 2px; bottom: 2px; border-radius: 2px; }
        .fly-l i { right: 0; width: calc(var(--w) * var(--k, 1)); background: #3BD66A; opacity: 0.75; }
        .fly-r i { left: 0; width: calc(var(--w) * var(--k, 1)); background: #5B8FE0; opacity: 0.85; }
        .fly-l b, .fly-r b { position: absolute; top: 50%; transform: translateY(-50%); font-family: 'Barlow Condensed', sans-serif; font-size: 0.98rem; color: var(--f1-white); white-space: nowrap; }
        .fly-l b { right: calc(var(--w) * var(--k, 1) + 6px); }
        .fly-r b { left: calc(var(--w) * var(--k, 1) + 6px); }
        .fly-mid { text-align: center; line-height: 1.15; }
        .fly-mid b { display: block; font-family: 'Barlow Condensed', sans-serif; font-size: 1.05rem; color: var(--f1-white); }
        .fly-mid small { display: block; color: rgba(255, 255, 255, 0.6); font-size: 0.72rem; }
        @media (max-width: 600px) {
            .reach { --gut: 92px; }
            .reach-axis { margin-left: 96px; }
            .reach-legend { margin-left: 0; }
            .reach-num { font-size: 0.72rem; }
            .reach-row { grid-template-columns: 96px minmax(0, 1fr); }
            .reach-who { font-size: 0.85rem; }
            .fly-head, .fly-row { grid-template-columns: minmax(0, 1fr) 92px minmax(0, 1fr); gap: 6px; }
            .fly-mid small { font-size: 0.66rem; }
            .fly { --k: 0.62; }
            .fly-l b, .fly-r b { font-size: 0.85rem; }
        }
'''


def reach(rows, lo, hi, step, add, mark=None, mark_label=None, label='points'):
    """rows: (name, sub, team_colour, points, start). Bars span lo..hi."""
    span = hi - lo
    pct = lambda v: f'{(v - lo) / span * 100:.2f}%'
    ticks = list(range(lo, hi + 1, step))
    axis = ''.join(f'<span style="left:{pct(t)}">{t}</span>' for t in ticks)
    out = []
    for name, sub, col, pts, start in rows:
        line = f'<span class="reach-line" style="--at:{pct(mark)}"></span>' if mark is not None else ''
        out.append(
            f'<div class="reach-row" style="--team:{col}"><span class="reach-who">{name}<small>{sub}</small></span>'
            f'<span class="reach-track" style="--ticks:{len(ticks) - 1};--now:{pct(pts)};--add:{add / span * 100:.2f}%">'
            f'<span class="reach-now"></span><span class="reach-max"></span>{line}'
            f'<span class="reach-num"><b>{pts:g}</b>up to {pts + add:g}</span></span></div>')
    legend = (f'<span><i></i>{label} now</span><span><i class="ghost"></i>the most they can add today (+{add})</span>'
              + (f'<span><i class="line"></i>{mark_label}</span>' if mark_label else ''))
    aria = '; '.join(f'{r[0]} {r[3]:g}, can reach {r[3] + add:g}' for r in rows)
    return (f'<figure class="reach" role="img" aria-label="{aria}"><div class="reach-axis" aria-hidden="true">{axis}</div>'
            + ''.join(out) + f'<div class="reach-legend" aria-hidden="true">{legend}</div></figure>')


def duel(path='E:/Insta/scripts/scratch-rb-mcl.json'):
    d = json.load(open(path, encoding='utf-8'))
    W, H, L, R, T, B = 720, 300, 44, 96, 16, 34
    ymax = 480
    x = lambda i: L + (W - L - R) * (i / (len(d) - 1))
    y = lambda v: T + (H - T - B) * (1 - v / ymax)
    grid = ''.join(f'<line x1="{L}" x2="{W - R}" y1="{y(v):.1f}" y2="{y(v):.1f}"/><text class="ylab" x="{L - 8}" y="{y(v) + 4:.1f}" text-anchor="end">{v}</text>'
                   for v in range(0, ymax + 1, 120))
    xl = ''.join(f'<text class="xlab" x="{x(i):.1f}" y="{H - 12}" text-anchor="middle">R{p["round"]}</text>'
                 for i, p in enumerate(d) if p['round'] in (1, 6, 11, 16, 22))
    rb = ' '.join(f'{x(i):.1f},{y(p["rb"]):.1f}' for i, p in enumerate(d))
    mc = ' '.join(f'{x(i):.1f},{y(p["mcl"]):.1f}' for i, p in enumerate(d))
    gi = max(range(len(d)), key=lambda i: d[i]['mcl'] - d[i]['rb'])
    g = d[gi]
    gap = int(g['mcl'] - g['rb'])
    last = d[-1]
    svg = f'''<svg viewBox="0 0 {W} {H}" role="img" aria-label="Red Bull and McLaren constructors' points after every round of 2026. McLaren led by up to {gap} points after {g['loc']}; Red Bull drew level at Austin, went ahead in Mexico City, and the two are tied on {last['rb']:g} after Lusail.">
                            <g class="grid">{grid}</g>{xl}
                            <line class="gapline" x1="{x(gi):.1f}" x2="{x(gi):.1f}" y1="{y(g['mcl']):.1f}" y2="{y(g['rb']):.1f}"/>
                            <text class="note" x="{x(gi) - 8:.1f}" y="{(y(g['mcl']) + y(g['rb'])) / 2 + 4:.1f}" text-anchor="end">McLaren +{gap} after {g['loc']}</text>
                            <polyline points="{mc}" fill="none" stroke="#FF8700" stroke-width="3" stroke-linejoin="round"/>
                            <polyline points="{rb}" fill="none" stroke="#5B8FE0" stroke-width="3" stroke-linejoin="round"/>
                            <circle cx="{x(len(d) - 1):.1f}" cy="{y(last['rb']):.1f}" r="5" fill="#fff"/>
                            <text class="end" x="{x(len(d) - 1) + 10:.1f}" y="{y(last['rb']) - 8:.1f}" fill="#5B8FE0">Red Bull {last['rb']:g}</text>
                            <text class="end" x="{x(len(d) - 1) + 10:.1f}" y="{y(last['rb']) + 12:.1f}" fill="#FF8700">McLaren {last['mcl']:g}</text>
                        </svg>'''
    return f'<figure class="duel">{svg}</figure>', gap, g['loc']


def butterfly(rows):
    """rows: (place, money_m, atr_pct, who, live)."""
    mmax, amax = 140, 115
    out = ['<div class="fly-head" aria-hidden="true"><span>Prize money next year (est.)</span><span>Place</span><span>Wind tunnel &amp; CFD allowance</span></div>']
    for p, m, a, who, live in rows:
        out.append(f'<div class="fly-row{" live" if live else ""}">'
                   f'<span class="fly-l" style="--w:{m / mmax * 78:.1f}%"><i></i><b>${m}m</b></span>'
                   f'<span class="fly-mid"><b>{p}</b><small>{who}</small></span>'
                   f'<span class="fly-r" style="--w:{a / amax * 78:.1f}%"><i></i><b>{a}%</b></span></div>')
    aria = '; '.join(f'place {p}: about ${m} million, {a}% wind tunnel' for p, m, a, _, _ in rows)
    return f'<figure class="fly" role="img" aria-label="{aria}">' + ''.join(out) + '</figure>'
