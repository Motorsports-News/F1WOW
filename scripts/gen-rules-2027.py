"""F1 2027 engine rules explained. Every figure comes from data/rules-2027-facts.json (FIA rulebooks + FIA/Formula1.com statement) and is
checked against the FIA PDFs by scripts/verify-rules-2027.py. Calculations (battery seconds, laps, totals) are labelled as ours in the text.
Run: python scripts/gen-rules-2027.py && python scripts/verify-rules-2027.py"""
import json
import sys

sys.path.insert(0, 'E:/Insta/scripts')
import article_kit as K  # noqa: E402

SLUG = 'f1-2027-engine-rules-explained.html'
F = json.load(open('E:/Insta/data/rules-2027-facts.json', encoding='utf-8'))
S = {k: v['url'] for k, v in F['sources'].items()}
Y = ('2026', '2027', '2028')
ff, ice, mg, ot, hv, bat = (F[k] for k in ('fuel_flow_mjh', 'ice_kw', 'mguk_kw', 'mguk_overtake_kw', 'harvest_kw', 'battery_mj'))
total = {y: ice[y] + mg[y] for y in Y}
assert total == {'2026': 750, '2027': 720, '2028': 750}
sec = {y: round(bat[y] * 1000 / mg[y], 1) for y in Y}
assert sec['2026'] == 11.4 and sec['2027'] == 15.0
hp = lambda kw: round(kw / 0.7457)  # noqa: E731
ENG, ELE = '#E10600', '#27F4D2'
link = lambda k, t: f'<a href="{S[k]}" target="_blank" rel="noopener">{t}</a>'  # noqa: E731

CSS = '''
.rx{margin:22px 0 10px;border:1px solid rgba(255,255,255,.14);border-radius:12px;background:#101015;padding:18px}
.rx-top{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:10px 20px;margin-bottom:6px}
.rx-top b{font-family:'Barlow Condensed',sans-serif;font-size:1.35rem;text-transform:uppercase;color:#fff}
.rx-years{display:flex;gap:6px}
.rx-years button{min-height:40px;padding:6px 16px;background:none;border:1px solid rgba(255,255,255,.25);border-radius:6px;color:rgba(255,255,255,.8);font:700 1.1rem 'Barlow Condensed',sans-serif;cursor:pointer}
.rx-years button[aria-pressed=true]{background:#fff;border-color:#fff;color:#101015}
.rx-years button:focus-visible,.bt-go:focus-visible{outline:2px solid #27F4D2;outline-offset:3px}
.rx svg{display:block;width:100%;height:auto}
.rx-cards{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:18px;margin:10px 0 0;padding:0;list-style:none}
.rx-cards li{min-width:0}
.rx-cards .n{display:block;font-size:.86rem;color:rgba(255,255,255,.78)}
.rx-cards .v{display:block;font:700 2rem/1.1 'Barlow Condensed',sans-serif;color:#fff;font-variant-numeric:tabular-nums}
.rx-cards .v small{font-size:1rem;color:rgba(255,255,255,.7)}
.rx-cards .bar{display:block;height:6px;margin:6px 0;background:rgba(255,255,255,.12)}
.rx-cards .bar i{display:block;height:100%;background:var(--c);transition:width .35s ease}
.rx-cards .d{display:block;font-size:.82rem;line-height:1.4;color:rgba(255,255,255,.72)}
.sp{margin:20px 0 8px}
.sp-row{display:grid;grid-template-columns:52px 1fr;gap:12px;align-items:center;margin-bottom:12px}
.sp-row>b{font:700 1.5rem 'Barlow Condensed',sans-serif;color:#fff}
.sp-bar{display:flex;height:52px}
.sp-bar span{display:flex;flex-direction:column;justify-content:center;padding:0 12px;font-size:.82rem;line-height:1.25;white-space:nowrap;overflow:hidden}
.sp-bar strong{font:700 1.25rem/1 'Barlow Condensed',sans-serif}
.sp-e{background:#C80500;color:#fff}.sp-k,.article-section .sp-k strong{color:#06231f}.sp-k{background:#27F4D2}
.bt{margin:20px 0 8px}
.bt-row{display:grid;grid-template-columns:52px 1fr 78px;gap:12px;align-items:center;margin-bottom:12px}
.bt-row>b{font:700 1.5rem 'Barlow Condensed',sans-serif;color:#fff}
.bt-cell{height:46px;border:2px solid rgba(255,255,255,.55);border-radius:6px;padding:3px;position:relative}
.bt-cell i{display:block;height:100%;width:100%;background:#27F4D2;border-radius:2px;transform-origin:left}
.bt-row.old .bt-cell i{background:#9aa0ab}
.bt-s{font:700 1.5rem 'Barlow Condensed',sans-serif;color:#fff;text-align:right;font-variant-numeric:tabular-nums}
.bt-go{min-height:44px;padding:8px 22px;background:#E10600;border:0;border-radius:6px;color:#fff;font:700 1.1rem 'Barlow Condensed',sans-serif;text-transform:uppercase;cursor:pointer}
.bt-go:disabled{background:#4a4a52;cursor:default}
.lp{display:flex;flex-wrap:wrap;gap:4px;list-style:none;margin:20px 0 8px;padding:0}
.lp li{width:34px;height:34px;display:grid;place-items:center;background:rgba(255,255,255,.1);color:#fff;font-size:.8rem;font-variant-numeric:tabular-nums}
.lp li.cut{background:none;border:1px dashed #ff5a4d;color:#ff8a80;text-decoration:line-through}
.rt{width:100%;border-collapse:collapse;font-size:.95rem;margin:14px 0 4px}
.rt th{text-align:left;font-size:.8rem;color:rgba(255,255,255,.7);padding:8px 10px;border-bottom:1px solid rgba(255,255,255,.25)}
.rt td{padding:9px 10px;border-bottom:1px solid rgba(255,255,255,.1);color:rgba(255,255,255,.92);vertical-align:top}
.rt td:nth-child(2){color:rgba(255,255,255,.65)}.rt td:nth-child(3){color:#fff;font-weight:600}
.cv text{font-family:'Chakra Petch',sans-serif;font-size:13px;fill:rgba(255,255,255,.82)}
.cv .k{font-weight:600}
.rx-sw{display:none}
@media (max-width:700px){.rx{padding:14px}.rx-cards{grid-template-columns:1fr 1fr}.sp-bar span{padding:0 8px;font-size:.78rem}.rt{font-size:.86rem}.rt th,.rt td{padding:8px 5px}.lp li{width:29px;height:29px}.cv{overflow-x:auto}.cv svg{min-width:640px}.rx-sw{display:inline}}
'''

# ---- x-ray car: our own drawing, parts placed in the order they sit in the car, not to scale
mark = lambda n, x, y, c: f'<circle cx="{x}" cy="{y}" r="7.5" fill="{c}"/><text x="{x}" y="{y + 3.6}" text-anchor="middle" font-family="Barlow Condensed, sans-serif" font-weight="700" font-size="11" fill="#0b0b0e">{n}</text>'  # noqa: E731
wheel = lambda x: f'<circle cx="{x}" cy="71" r="32" fill="#0c0c10" stroke="rgba(255,255,255,.55)" stroke-width="1.4"/><circle cx="{x}" cy="71" r="20" fill="none" stroke="rgba(255,255,255,.3)"/>'  # noqa: E731
CAR = f'''<svg viewBox="0 -26 520 136" role="img" aria-label="Side view of a Formula 1 car with four parts marked behind the driver: fuel tank, combustion engine, electric motor and battery">
  <path d="M14 19 L52 17 L55 66 L41 73 L17 64 Z" fill="rgba(255,255,255,.06)" stroke="rgba(255,255,255,.5)"/>
  <path d="M58 60 C110 53 152 41 192 31 L204 22 C209 17 222 16 229 20 L237 32 L246 46 L302 48 C342 52 402 60 470 70 C477 71 480 73 479 76 C478 78 474 79 470 79 C432 78 404 78 374 80 L360 86 L334 96 L142 98 L112 96 C92 92 72 86 58 80 Z" fill="rgba(255,255,255,.06)" stroke="rgba(255,255,255,.6)" stroke-width="1.3"/>
  <path d="M246 46 C254 30 290 27 305 44" stroke="rgba(255,255,255,.6)" stroke-width="3" fill="none"/><circle cx="270" cy="42" r="8" fill="rgba(255,255,255,.75)"/>
  <path d="M446 82 H506 L510 92 H440 Z" fill="rgba(255,255,255,.06)" stroke="rgba(255,255,255,.5)"/>
  {wheel(96)}{wheel(404)}
  <path id="rxFuelPipe" d="M206 60 H188" stroke="#FFB800" stroke-width="5" fill="none"/>
  <rect x="206" y="44" width="36" height="33" rx="3" fill="#FFB800" fill-opacity=".85"/>
  <rect id="rxIce" x="138" y="52" width="50" height="38" rx="3" fill="{ENG}"/>
  <rect id="rxMguk" x="191" y="79" width="13" height="14" rx="3" fill="{ELE}"/>
  <rect id="rxBat" x="208" y="80" width="40" height="13" rx="2" fill="#8FB7FF"/>
  <g stroke="rgba(255,255,255,.55)" stroke-width="1"><path d="M224 44 V-8"/><path d="M160 52 V-8"/><path d="M197 93 V102"/><path d="M236 93 V102"/></g>
  {mark(1, 224, -14, '#FFB800')}{mark(2, 160, -14, '#ff6a5e')}{mark(3, 197, 102, ELE)}{mark(4, 236, 102, '#8FB7FF')}
</svg>'''


def card(i, name, key, unit, color, top, text):
    v = F[key]['2027']
    return (f'<li style="--c:{color}"><span class="n">{i}. {name}</span><span class="v"><span data-k="{key}">{v:,}</span> <small>{unit}</small></span>'
            f'<span class="bar"><i data-b="{key}" data-max="{top}" style="width:{v / top * 100:.1f}%"></i></span><span class="d">{text}</span></li>')


XRAY = f'''                    <div class="rx" id="xray">
                        <div class="rx-top"><b>Inside the car</b><div class="rx-years" role="group" aria-label="Choose a season">{''.join(f'<button type="button" data-y="{y}" aria-pressed="{str(y == "2027").lower()}">{y}</button>' for y in Y)}</div></div>
                        {CAR}
                        <ul class="rx-cards" aria-live="polite">{card(1, 'Fuel energy flow', 'fuel_flow_mjh', 'MJ/h', '#FFB800', 3400, 'How fast fuel energy may be fed to the engine')}{card(2, 'Combustion engine', 'ice_kw', 'kW', '#ff6a5e', 450, 'Maximum power of the V6')}{card(3, 'Electric motor', 'mguk_kw', 'kW', ELE, 450, 'Normal limit; Overtake in a race allows 350 kW')}{card(4, 'Usable battery', 'battery_mj', 'MJ', '#8FB7FF', 5, 'Energy the battery may swing between full and empty')}</ul>
                    </div>
'''

SPLIT = '                    <div class="sp" id="split" role="img" aria-label="' + '; '.join(f'{y}: engine {ice[y]} kW, electric {mg[y]} kW, split {F["split"][y]}' for y in Y) + '">' + ''.join(
    f'<div class="sp-row"><b>{y}</b><div class="sp-bar"><span class="sp-e" style="width:{ice[y] / 750 * 100:.2f}%"><strong>{F["split"][y].split("/")[0]}%</strong>{ice[y]} kW engine</span>'
    f'<span class="sp-k" style="width:{mg[y] / 750 * 100:.2f}%"><strong>{F["split"][y].split("/")[1]}%</strong>{mg[y]} kW electric</span></div></div>' for y in Y) + '</div>\n'

BATT = f'''                    <div class="bt" id="battery">
                        <div class="bt-row old"><b>2026</b><div class="bt-cell" style="width:{bat['2026'] / bat['2027'] * 100:.1f}%"><i data-s="{bat['2026'] * 1000 / mg['2026']:.3f}"></i></div><span class="bt-s">{sec['2026']} s</span></div>
                        <div class="bt-row"><b>2027</b><div class="bt-cell"><i data-s="{bat['2027'] * 1000 / mg['2027']:.3f}"></i></div><span class="bt-s">{sec['2027']:.1f} s</span></div>
                        <button type="button" class="bt-go" id="btGo">Empty both batteries</button>
                    </div>
'''

# ---- deployment curve: 2026 from C5.2.8 exactly; 2027 caps drawn only where the public rule defines them
W, H, Lx, Rx, Ty, By = 720, 350, 56, 20, 20, 52
V0, V1 = 200, 360
X = lambda v: Lx + (W - Lx - Rx) * (v - V0) / (V1 - V0)  # noqa: E731
P = lambda kw: Ty + (H - Ty - By) * (1 - kw / 400)  # noqa: E731
norm = lambda v: max(0, min(350, 1800 - 5 * v if v < 340 else 6900 - 20 * v)) if v < 345 else 0  # noqa: E731
over = lambda v: max(0, min(350, 7100 - 20 * v)) if v < 355 else 0  # noqa: E731
assert (norm(290), norm(320), norm(340), norm(345), over(320), over(337.5), over(355)) == (350, 200, 100, 0, 350, 350, 0)
poly = lambda fn: ' '.join(f'{X(v / 2):.1f},{P(fn(v / 2)):.1f}' for v in range(V0 * 2, V1 * 2 + 1))  # noqa: E731
CURVE = f'''                    <figure class="cv" id="curve"><svg viewBox="0 0 {W} {H}" role="img" aria-label="Electric power allowed against car speed. In 2026 both modes allow 350 kW up to 290 km/h; normal mode then falls to zero at 345 km/h and Overtake at 355 km/h. In 2027 the normal limit is 300 kW and Overtake 350 kW.">
                        {''.join(f'<line x1="{Lx}" x2="{W - Rx}" y1="{P(k):.1f}" y2="{P(k):.1f}" stroke="rgba(255,255,255,.1)"/><text x="{Lx - 8}" y="{P(k) + 4:.1f}" text-anchor="end">{k}</text>' for k in range(0, 401, 100))}
                        {''.join(f'<text x="{X(v):.1f}" y="{H - By + 20}" text-anchor="middle">{v}</text>' for v in range(200, 361, 20))}
                        <text x="{(Lx + W - Rx) / 2}" y="{H - 8}" text-anchor="middle">Car speed (km/h)</text><text x="14" y="{(Ty + H - By) / 2}" text-anchor="middle" transform="rotate(-90 14 {(Ty + H - By) / 2})">Electric power (kW)</text>
                        <polyline points="{poly(over)}" fill="none" stroke="#FFB800" stroke-width="3"/><polyline points="{poly(norm)}" fill="none" stroke="#9aa0ab" stroke-width="3"/>
                        <line x1="{X(200):.1f}" x2="{X(290):.1f}" y1="{P(300):.1f}" y2="{P(300):.1f}" stroke="{ELE}" stroke-width="4" stroke-dasharray="9 6"/>
                        <text class="k" x="{X(204):.1f}" y="{P(300) + 20:.1f}" style="fill:{ELE}">2027 normal limit: 300 kW</text>
                        <text class="k" x="{X(204):.1f}" y="{P(350) - 9:.1f}" style="fill:#FFB800">350 kW: both modes in 2026, Overtake only in 2027</text>
                        <text class="k" x="{X(318):.1f}" y="{P(185):.1f}" text-anchor="end" style="fill:#c9ccd2">2026 normal</text><text class="k" x="{X(347):.1f}" y="{P(300):.1f}" style="fill:#FFB800">2026</text><text class="k" x="{X(347):.1f}" y="{P(300) + 16:.1f}" style="fill:#FFB800">Overtake</text>
                    </svg></figure>
'''

LAPS = '                    <ol class="lp" id="laps" aria-label="Bahrain Grand Prix laps: 57 under the 2026 rule, 54 under the 2027 rule">' + ''.join(f'<li{" class=cut" if n > 54 else ""}>{n}</li>' for n in range(1, 58)) + '</ol>\n'

row = lambda *c: '<tr>' + ''.join(f'<td>{x}</td>' for x in c) + '</tr>'  # noqa: E731
TABLE = '''                    <div class="table-wrap"><table class="rt"><thead><tr><th scope="col">Rule</th><th scope="col">2026</th><th scope="col">2027</th><th scope="col">Article</th></tr></thead><tbody>''' + ''.join([
    row('Fuel energy flow', '3,000 MJ/h', '3,150 MJ/h', link('C27', 'C5.2.3')),
    row('Combustion engine power', '400 kW', '420 kW', link('F1', 'F1 table')),
    row('Electric power, normal', '350 kW', '300 kW', link('C27', 'C5.2.8')),
    row('Electric power, Overtake (race and Sprint)', '350 kW', '350 kW', link('C27', 'C5.2.8')),
    row('Recharging power', '350 kW', '375 kW', link('C27', 'C5.2.7')),
    row('Usable battery energy', '4 MJ', '4.5 MJ', link('C27', 'C5.2.9')),
    row('Turbo air pressure', '4.8 bar', '5.0 bar', link('C27', 'C5.3.2')),
    row('Race distance', '305 km', '290 km', link('B27', 'B2.5.2')),
    row('Longest a race can run', 'Three hours, stoppages included', 'A set cut-off time for each event', link('B27', 'B2.5.3')),
    row('Pre-season testing', 'Up to nine days per team', 'Four days', link('B27', 'B11.2.7')),
]) + '</tbody></table></div>\n'

JS = '''(function () {
    var D = __D__, root = document.getElementById('xray'); if (!root) return;
    var pipe = document.getElementById('rxFuelPipe');
    root.querySelectorAll('.rx-years button').forEach(function (b) {
        b.addEventListener('click', function () {
            var y = b.dataset.y;
            root.querySelectorAll('.rx-years button').forEach(function (o) { o.setAttribute('aria-pressed', o === b ? 'true' : 'false'); });
            root.querySelectorAll('[data-k]').forEach(function (e) { var v = D[e.dataset.k][y]; e.textContent = e.dataset.k === 'battery_mj' ? v.toFixed(1) : v.toLocaleString('en-US'); });
            root.querySelectorAll('[data-b]').forEach(function (e) { e.style.width = (D[e.dataset.b][y] / +e.dataset.max * 100) + '%'; });
            pipe.setAttribute('stroke-width', { 2026: 3.5, 2027: 5, 2028: 7.5 }[y]);
        });
    });
    var go = document.getElementById('btGo'), bars = [].slice.call(document.querySelectorAll('#battery i')), out = [].slice.call(document.querySelectorAll('#battery .bt-s')), run = 0;
    go.addEventListener('click', function () {
        if (run) return;
        run = 1; go.disabled = true; go.textContent = 'Full electric power';
        var t0 = performance.now(), last = Math.max.apply(null, bars.map(function (b) { return +b.dataset.s; }));
        (function f(now) {
            var t = Math.max(0, (now - t0) / 1000);
            bars.forEach(function (b, i) { var s = +b.dataset.s, e = Math.min(t, s); b.style.transform = 'scaleX(' + (1 - e / s) + ')'; out[i].textContent = e.toFixed(1) + ' s'; });
            if (t < last) requestAnimationFrame(f);
            else setTimeout(function () { bars.forEach(function (b) { b.style.transform = ''; }); run = 0; go.disabled = false; go.textContent = 'Run it again'; }, 1800);
        })(t0);
    });
})();'''.replace('__D__', json.dumps({k: {y: F[k][y] for y in Y} for k in ('fuel_flow_mjh', 'ice_kw', 'mguk_kw', 'battery_mj')}))

a = K.Article(SLUG)
a.meta(title='F1 2027 Engine Rules Explained: What Changes and Why', h1='F1 2027 Engine Rules Explained: More Engine, Less Electric',
       desc='F1 cars get more engine and less electric power in 2027, and races get shorter. The main changes explained with diagrams and checked against the FIA rulebook.',
       date='2027-01-01', crumb='2027 Engine Rules Explained', event='2027 Formula 1 season')
a.accent('#27F4D2').css(CSS)
a.body(
    K.hero('Explainer', '2027-01-01', 'January 1, 2027', 'F1 2027 Engine Rules Explained: More Engine, Less Electric',
           'In 2026 a full battery ran flat after about 11 seconds of full electric power. In 2027 it lasts 15. Here is what the FIA changed, and what it does to the car and the race.', 6)
    + K.intro('January 1', f'Last year&rsquo;s Formula 1 cars got almost half their power from electricity, and drivers had to keep managing it, even on a qualifying lap. For 2027 the FIA has moved the balance back towards the engine: '
              f'the V6 goes up from {ice["2026"]} to <strong>{ice["2027"]} kW</strong>, and the electric motor comes down from {mg["2026"]} to <strong>{mg["2027"]} kW</strong>. Races also lose 15 km. '
              'We read the 2026 and 2027 rulebooks side by side, and the numbers below come from them or from the FIA and Formula 1.')
    + K.section('See what changes inside the car', 'Pick a season. Fuel flow, electric power and battery are limits in the FIA rulebook. Engine power is the figure Formula 1 has published. The 2028 step is already approved.', XRAY,
                K.note(f'Our own simplified drawing, not to scale. Limits: {link("C27", "FIA 2027 technical rules")} and, for engine power, the {link("F1", "table published by Formula 1")}.'))
    + K.section('The new power split',
                f'A Formula 1 power unit has two halves. The combustion engine burns fuel. The electric motor, called the MGU-K, drives the car from a battery and turns into a generator to recharge it. In 2026 the two were close to equal, at {F["split"]["2026"]}. In 2027 the split is {F["split"]["2027"]}, and in 2028 it reaches {F["split"]["2028"]}.',
                SPLIT,
                f'Add the two together and the 2027 car has slightly less peak power in normal running: {total["2027"]} kW, about {hp(total["2027"])} hp, against {total["2026"]} kW, about {hp(total["2026"])} hp. What it gains is time at full power, because the battery is bigger and empties more slowly.')
    + K.section('Why: the 11-second battery',
                f'The FIA says the changes are meant to fix {link("FIA", "&ldquo;issues related to energy management&rdquo;")} and to &ldquo;make Qualifying more flat-out&rdquo;. One sum shows the problem. In 2026 the battery could give {bat["2026"]:g} MJ, and the motor could use it at {mg["2026"]} kW. That is {sec["2026"]} seconds of full electric power.',
                f'In 2027 the battery may use {bat["2027"]} MJ and the motor is limited to {mg["2027"]} kW, which gives {sec["2027"]:.0f} seconds. Press the button to watch both in real time.',
                BATT,
                K.note('Our calculation: usable battery energy divided by the normal power limit. It leaves out losses and any energy recovered along the way, so it is a comparison, not a lap simulation.'),
                f'Recharging gets faster too. The motor may now recover energy at up to {hv["2027"]} kW, up from {hv["2026"]} kW, so a heavy braking zone can put more back. The total a car may recover stays at 8.5 MJ on a normal lap, and the FIA can still set a lower figure at some circuits. New for 2027 is a higher 10 MJ limit for laps such as formation laps, laps behind the safety car and out-laps in qualifying.')
    + K.section('Overtake Mode becomes a real power gap',
                'Overtake Mode is the extra electric power a driver can use when close enough to the car ahead. In a 2026 race it did not raise the peak: the basic limit was 350 kW in both modes, and the gap opened above 290 km/h, where normal mode had to fade out. (Overtake also lets the driver recover up to 0.5 MJ extra on a lap, and that stays.)',
                CURVE,
                f'In 2027 the normal limit drops to {mg["2027"]} kW while Overtake stays at {ot["2027"]} kW. In a race or Sprint the attacking driver has 50 kW more, about {hp(50)} hp, written into the rule itself. Qualifying is different: there the limit is 300 kW. In both years the FIA can also cap normal race power at 250 kW in some parts of a track.',
                K.note('The 2026 lines follow the formula in the rulebook. For 2027 the FIA has moved the high-speed fade into a separate document that is not part of the rulebook, so our 2027 line stops at 290 km/h, where the 2026 fade began. That is not a 2027 cut-off. <span class="rx-sw">Swipe the chart sideways to see all of it.</span>'))
    + K.section('Races get shorter',
                f'A Grand Prix must now cover the fewest laps that pass 290 km, down from 305 km. Formula 1 {link("F1COM", "links the cut to the higher fuel flow")} and puts it at two or three laps. At the opening race in Bahrain, a 5.412 km lap, our calculation takes it from 57 laps to 54. Monaco keeps its own 260 km rule. The cut is for 2027 only: the approved changes for 2028 go back to 305 km.',
                LAPS,
                'The clock changes as well. A race used to have to finish within three hours, stoppages included. That limit is gone, and each event now has a fixed cut-off time instead. Formula 1 says the limit of two hours of actual racing stays. The aim is to give fans a full race more often when there is a long stoppage.')
    + K.section('The main changes in one table', TABLE,
                K.note('Testing in 2026: each team could run on up to three days of the private Barcelona test and six in Bahrain. Smaller changes, for example to floors and wing tests, are not listed. Each article number opens the official document.'))
    + K.section('What stays the same',
                'The cars do not get lighter: the minimum is still 724 kg plus tyres, or 726 kg plus tyres in qualifying. The maximum wheelbase, the 8.5 MJ recharge limit for a normal lap and the rule that the electric motor normally cannot help a standing start until 50 km/h are also unchanged.')
    + K.section('What comes next',
                f'The second step is already in the rulebook. In 2028 fuel flow rises to {ff["2028"]:,} MJ/h, 13% above 2026, the usable battery grows to {bat["2028"]:.1f} MJ and recharging goes up to {hv["2028"]} kW. Formula 1 puts the engine at {ice["2028"]} kW.',
                'One thing could still move. The FIA has left a note in the 2027 rules saying the way electric power is delivered can be modified if there is clear evidence of problems. The first real look comes at the '
                '<a href="f1-2027-pre-season-guide-launches-testing-opener.html">Bahrain test on February 24&ndash;27</a>, and the first race is on <a href="calendar.html">March 14</a>. New to these cars? Start with our <a href="f1-2026-regulations-explained.html">guide to the 2026 rules</a>.')
    + K.end_content())
a.related([('f1-2027-pre-season-guide-launches-testing-opener.html', 'Guide', 'F1 2027 Pre-Season Guide: Launches, Testing and the Opener'),
           ('f1-2026-regulations-explained.html', 'Explainer', 'F1 2026 Regulations Explained'),
           ('f1-2026-season-review-antonelli-title-in-numbers.html', 'Season Review', 'Antonelli&rsquo;s Title Year: The 2026 F1 Season in Numbers'),
           ('calendar.html', 'Calendar', 'The 2027 F1 Calendar')])
a.share('F1 2027 engine rules explained: more engine, less electric, shorter races.')
a.js(JS)
a.write()
K.add_to_manifest({'slug': SLUG, 'title': 'F1 2027 Engine Rules Explained: What Changes and Why', 'featuredTitle': 'F1 2027 Engine Rules Explained: More Engine, Less Electric',
                   'excerpt': 'In 2026 a full battery ran flat after about 11 seconds of full electric power. In 2027 it lasts 15. What the FIA changed, with diagrams, checked against the rulebook.',
                   'date': '2027-01-01', 'category': 'technical', 'label': 'Explainer', 'event': '2027 Rules', 'visualSelector': '#xray',
                   'visualAlt': 'Cutaway drawing of a Formula 1 car with the 2027 limits: fuel flow 3,150 MJ/h, engine 420 kW, electric motor 300 kW, usable battery 4.5 MJ'})
