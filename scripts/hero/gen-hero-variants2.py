"""Round 2 previews for the homepage car band (owner liked B line-drawing + C timing).
Writes hero-b2 / b3 / c2 / d.html next to this file. Scratch only, never commit.
Fact on the blueprint: max wheelbase 3,400 mm (FIA 2026 technical regulations announcement)."""
import os

ROOT = 'E:/Insta/'
OUT = os.path.dirname(os.path.abspath(__file__)) + '/'
src = open(ROOT + 'index.html', encoding='utf-8').read()
if '<!-- Race Track -->' not in src:       # the new car band is already on index.html: start from the pre-car homepage
    import subprocess
    src = subprocess.check_output(['git', 'show', 'c333e52:index.html'], cwd=ROOT).decode('utf-8')
A0 = src.index('            <!-- Race Track -->')
A1 = src.index('            <div class="container hero-lead">')

INK = '#f4f4f4'


def wheel(cx, cy, r):
    s = r * 0.58
    d = s * 0.71
    return f'''<g transform="translate({cx} {cy})">
      <circle r="{r}" fill="#0c0c10" stroke="{INK}" stroke-width="1.6"/>
      <circle r="{r - 4}" fill="none" stroke="rgba(244,244,244,.18)" stroke-width="1"/>
      <circle r="{s:.1f}" fill="#16161d" stroke="rgba(244,244,244,.6)" stroke-width="1.1"/>
      <g class="hx-spin"><path d="M0 -{s:.1f} V{s:.1f} M-{s:.1f} 0 H{s:.1f} M-{d:.1f} -{d:.1f} L{d:.1f} {d:.1f} M{d:.1f} -{d:.1f} L-{d:.1f} {d:.1f}" stroke="rgba(244,244,244,.5)" stroke-width="1"/></g>
      <circle r="2.6" fill="#e10600"/></g>'''


# 2026-style car, side view, nose right. viewBox 0 0 420 110, ground at y=104.
CAR = f'''<svg class="hx-svg" viewBox="0 0 420 110" aria-hidden="true" fill="none" stroke-linejoin="round" stroke-linecap="round">
  <ellipse cx="206" cy="104" rx="170" ry="4" fill="rgba(0,0,0,.55)"/>
  <!-- rear wing: endplate, mainplane + flap, beam wing -->
  <path d="M10 18 H46 V58 L30 66 H10 Z" fill="#14141b" stroke="{INK}" stroke-width="1.5"/>
  <path d="M13 23 H43" stroke="#e10600" stroke-width="3"/><path d="M13 30 H43" stroke="{INK}" stroke-width="1.2"/>
  <path d="M16 62 H46" stroke="{INK}" stroke-width="1.2"/>
  <!-- suspension -->
  <path d="M84 82 L118 62 M84 82 L120 74 M332 83 L298 60 M332 83 L300 72" stroke="rgba(244,244,244,.55)" stroke-width="1.2"/>
  <!-- body: gearbox, engine cover, airbox, cockpit, nose, floor -->
  <path d="M46 70 V56 C74 52 102 46 130 40 L152 28 C160 22 170 20 178 22 L186 28 L198 42 L252 46 C292 52 334 60 384 70 L388 76 L352 78 L310 84 L104 88 L46 80 Z" fill="#14141b" stroke="{INK}" stroke-width="1.6"/>
  <!-- livery -->
  <path d="M58 58 C84 53 108 47 130 42 L152 30 C160 25 170 23 177 25 L184 31 L194 44 L196 52 L132 58 L60 66 Z" fill="#E10600"/>
  <path d="M254 48 C294 54 336 62 384 71 L385 74 C336 66 294 59 252 54 Z" fill="#E10600"/>
  <!-- sidepod inlet + undercut, floor edge -->
  <path d="M236 52 C228 55 226 63 230 70" stroke="{INK}" stroke-width="1.3"/>
  <path d="M230 70 C200 74 160 78 120 80" stroke="rgba(244,244,244,.45)" stroke-width="1.1"/>
  <path d="M104 88 H310" stroke="rgba(244,244,244,.35)" stroke-width="1"/>
  <text x="138" y="55" fill="{INK}" stroke="none" font-family="Barlow Condensed, sans-serif" font-weight="700" font-size="12" letter-spacing=".5">F1WOW</text>
  <!-- halo + helmet -->
  <circle cx="222" cy="38" r="7.5" fill="{INK}" stroke="none"/><path d="M218.5 36.5 H229.5" stroke="#e10600" stroke-width="3"/>
  <path d="M198 42 C206 28 234 26 248 44 M242 33 L250 46" stroke="{INK}" stroke-width="2.4"/>
  <!-- front wing: elements + endplate -->
  <path d="M346 92 H404 V98 H344 Z" fill="#14141b" stroke="{INK}" stroke-width="1.4"/>
  <path d="M348 88 C366 86 386 84 404 80" stroke="#e10600" stroke-width="2.4"/>
  <path d="M404 78 V98" stroke="{INK}" stroke-width="1.4"/>
  {wheel(84, 82, 22)}
  {wheel(332, 83, 21)}
</svg>'''

BASE_CSS = '''
        .hero-section .track.hx-track { height: 118px; background: linear-gradient(180deg, #1b1b21, #131318); }
        .hero-section .track.hx-track::before { height: 4px; animation-duration: .6s; opacity: .85; }
        .hero-section .track.hx-track::after { content: none; }
        .hx-car { position: absolute; bottom: 8px; left: 0; width: 420px; will-change: transform; }
        .hx-svg { position: relative; display: block; width: 100%; height: auto; }
        .hx-spin { animation: hxSpin .26s linear infinite; }
        @keyframes hxSpin { to { transform: rotate(360deg); } }
        .hx-lines { position: absolute; right: 99%; top: 16%; width: 40vw; height: 66%; pointer-events: none; }
        .hx-lines i { position: absolute; right: 0; height: 1px; background: linear-gradient(90deg, transparent, rgba(244,244,244,.5)); }
        .hx-lines i:nth-child(1) { top: 6%; width: 55%; } .hx-lines i:nth-child(2) { top: 34%; width: 92%; }
        .hx-lines i:nth-child(3) { top: 60%; width: 38%; background: linear-gradient(90deg, transparent, rgba(225,6,0,.85)); }
        .hx-lines i:nth-child(4) { top: 88%; width: 72%; }
        .hero-paused .hx-car { animation: none; opacity: 0; }
        @media (max-width: 860px) { .hero-section .track.hx-track { height: 92px; } .hx-car { width: 250px; } }
        @media (prefers-reduced-motion: reduce) { .hx-car, .hx-spin { animation: none !important; } .hx-car { left: 50%; transform: translateX(-50%); } .hx-lines { display: none; } }
'''
LINES = '<span class="hx-lines"><i></i><i></i><i></i><i></i></span>'

# ---- B2: refined drawing, passes with a "camera pan" (enters fast, eases through centre, exits)
B2_HTML = f'''            <!-- Race Track (B2) -->
            <div class="track hx-track"></div>
            <div class="car-layer"><div class="hx-car b2-car">{LINES}{CAR}</div></div>
'''
B2_CSS = BASE_CSS + '''
        .b2-car { animation: b2Run 4.6s cubic-bezier(.22,.61,.36,1) infinite; }
        @keyframes b2Run {
            0%   { transform: translateX(-460px); }
            38%  { transform: translateX(calc(50vw - 260px)); }
            62%  { transform: translateX(calc(50vw - 160px)); }
            100% { transform: translateX(calc(100vw + 80px)); }
        }
'''

# ---- B3: blueprint: grid paper, dimension line that travels with the car
B3_HTML = f'''            <!-- Race Track (B3 blueprint) -->
            <div class="track hx-track b3-track"></div>
            <div class="car-layer"><div class="hx-car b3-car">{CAR}
                <span class="b3-dim"><i></i><b>MAX WHEELBASE 3,400 MM</b></span></div></div>
'''
B3_CSS = BASE_CSS + '''
        .hero-section .track.b3-track {
            background:
              linear-gradient(rgba(255,255,255,.045) 1px, transparent 1px) 0 0/24px 24px,
              linear-gradient(90deg, rgba(255,255,255,.045) 1px, transparent 1px) 0 0/24px 24px,
              linear-gradient(180deg, #17171e, #121217);
        }
        .hero-section .track.b3-track::before { background: linear-gradient(90deg, rgba(225,6,0,.6), rgba(225,6,0,.15)); height: 1px; animation: none; }
        .b3-car { bottom: 22px; animation: b3Run 7s cubic-bezier(.45,.05,.55,.95) infinite; }
        .b3-dim { position: absolute; left: 20%; right: 21%; bottom: -16px; height: 10px; border-left: 1px solid rgba(244,244,244,.6); border-right: 1px solid rgba(244,244,244,.6); }
        .b3-dim i { position: absolute; left: 0; right: 0; top: 50%; border-top: 1px solid rgba(244,244,244,.6); }
        .b3-dim b { position: absolute; left: 50%; top: -4px; transform: translateX(-50%); padding: 0 8px; background: #141419;
            font: 600 11px 'Chakra Petch', sans-serif; letter-spacing: .08em; color: rgba(244,244,244,.8); white-space: nowrap; }
        @keyframes b3Run {
            0%   { transform: translateX(-480px); }
            40%, 60% { transform: translateX(calc(50vw - 210px)); }
            100% { transform: translateX(calc(100vw + 80px)); }
        }
        @media (max-width: 860px) { .b3-car { bottom: 18px; } .b3-dim b { font-size: 9px; } }
'''

# ---- C2: refined live timing: sectors colour the line itself, lap counter /58, fastest-lap flash
PATH = 'M0 60 C110 60 170 28 280 30 S430 66 540 64 S660 24 780 26 S920 66 1030 62 S1150 42 1200 44'
C2_HTML = f'''            <!-- Race Track (C2 live timing) -->
            <div class="track tc-track">
                <svg class="tc-map" viewBox="0 0 1200 90" preserveAspectRatio="none" aria-hidden="true">
                    <path id="tcPath" d="{PATH}" class="tc-base"/>
                    <path id="tcSeg1" d="{PATH}" class="tc-seg"/><path id="tcSeg2" d="{PATH}" class="tc-seg"/><path id="tcSeg3" d="{PATH}" class="tc-seg"/>
                    <path id="tcTrail" d="{PATH}" class="tc-trail"/>
                    <circle id="tcDot" r="5.5" fill="#fff"/>
                </svg>
                <div class="container tc-board" aria-hidden="true">
                    <span class="tc-lap">Lap <b id="tcLapN">1</b>/58</span>
                    <span class="tc-s" id="tcS1">S1</span><span class="tc-s" id="tcS2">S2</span><span class="tc-s" id="tcS3">S3</span>
                    <span class="tc-time" id="tcTime">0:00.000</span>
                    <span class="tc-best" id="tcBest">Fastest lap</span>
                </div>
            </div>
'''
TIMING_CSS = '''
        .hero-section .track.tc-track { height: 118px; z-index: 1; background: linear-gradient(180deg, #16161c, #101015); border-top: 1px solid rgba(255,255,255,.07); }
        .hero-section .track.tc-track::before, .hero-section .track.tc-track::after { content: none; }
        .tc-map { position: absolute; left: 0; right: 0; top: 4px; width: 100%; height: 66px; }
        .tc-base { fill: none; stroke: rgba(255,255,255,.14); stroke-width: 2; }
        .tc-seg { fill: none; stroke-width: 2.5; stroke: transparent; transition: stroke .3s ease; }
        .tc-seg.is-purple { stroke: #9d4edd; } .tc-seg.is-green { stroke: #22b26b; } .tc-seg.is-yellow { stroke: #e6b800; }
        .tc-trail { fill: none; stroke: #e10600; stroke-width: 3.5; stroke-linecap: round; }
        .tc-board { position: absolute; left: 0; right: 0; bottom: 10px; display: flex; align-items: center; justify-content: center; gap: 6px;
            font-family: 'Barlow Condensed', sans-serif; font-weight: 700; color: #fff; font-size: 15px; }
        .tc-lap { color: rgba(255,255,255,.65); margin-right: 6px; white-space: nowrap; } .tc-lap b { color: #fff; }
        .tc-s { min-width: 46px; text-align: center; padding: 3px 6px; border-radius: 3px; background: rgba(255,255,255,.07); color: rgba(255,255,255,.5); transition: background-color .25s ease, color .25s ease; }
        .tc-s.is-purple { background: #8e2bd6; color: #fff; } .tc-s.is-green { background: #1f9d55; color: #fff; } .tc-s.is-yellow { background: #d8a800; color: #111; }
        .tc-time { min-width: 88px; margin-left: 8px; font-variant-numeric: tabular-nums; font-size: 19px; }
        .tc-best { margin-left: 10px; padding: 3px 8px; border-radius: 3px; background: #8e2bd6; text-transform: uppercase; font-size: 12px; letter-spacing: .06em; opacity: 0; transition: opacity .3s ease; }
        .tc-best.on { opacity: 1; }
        @media (max-width: 860px) { .hero-section .track.tc-track { height: 92px; } .tc-map { height: 48px; } .tc-board { font-size: 13px; bottom: 6px; gap: 4px; }
            .tc-best { display: none; } .tc-board { justify-content: center; } .tc-s { min-width: 34px; } .tc-time { font-size: 15px; min-width: 70px; } }
'''
C2_CSS = TIMING_CSS


def timing_js(lap_ms=6400, drive_car=False):
    car = '''
    var car = document.querySelector('.dx-car');
    function moveCar(f) { if (car) car.style.transform = 'translateX(' + (f * (window.innerWidth + 520) - 470) + 'px)'; }''' if drive_car else 'function moveCar(){}'
    return f'''<script>
(function () {{
    var path = document.getElementById('tcPath'), trail = document.getElementById('tcTrail'), dot = document.getElementById('tcDot');
    if (!path) return;
    var L = path.getTotalLength(), LAP = {lap_ms}, TRAIL = 140;
    var secs = ['tcS1', 'tcS2', 'tcS3'].map(function (id) {{ return document.getElementById(id); }});
    var segs = ['tcSeg1', 'tcSeg2', 'tcSeg3'].map(function (id) {{ return document.getElementById(id); }});
    var timeEl = document.getElementById('tcTime'), lapEl = document.getElementById('tcLapN'), best = document.getElementById('tcBest');
    var plan = [['is-green', 'is-green', 'is-yellow'], ['is-green', 'is-purple', 'is-green'], ['is-purple', 'is-purple', 'is-purple']];
    segs.forEach(function (s, i) {{ s.style.strokeDasharray = '0 ' + (i * L / 3) + ' ' + (L / 3) + ' ' + L; }});
    if (trail) trail.style.strokeDasharray = TRAIL + ' ' + L;{car}
    function place(f) {{
        var p = path.getPointAtLength(f * L);
        dot.setAttribute('cx', p.x); dot.setAttribute('cy', p.y);
        if (trail) trail.style.strokeDashoffset = -(f * L - TRAIL);
        moveCar(f);
    }}
    function paint(i, c) {{ secs[i].className = 'tc-s ' + c; if (segs[i]) segs[i].setAttribute('class', 'tc-seg ' + c); }}
    function clear() {{ secs.forEach(function (s, i) {{ s.className = 'tc-s'; if (segs[i]) segs[i].setAttribute('class', 'tc-seg'); }}); }}
    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) {{ place(.5); plan[2].forEach(function (c, i) {{ paint(i, c); }}); timeEl.textContent = '1:27.335'; return; }}
    var t0 = null, lap = -1, clearAt = 0;
    function frame(t) {{
        if (document.documentElement.classList.contains('hero-paused')) {{ requestAnimationFrame(frame); return; }}
        if (t0 === null) t0 = t;
        var el = t - t0, n = Math.floor(el / LAP), f = (el % LAP) / LAP, c = plan[n % 3];
        if (n !== lap) {{
            if (lap >= 0) {{ paint(2, plan[lap % 3][2]); if (best && lap % 3 === 2) best.classList.add('on'); clearAt = t + 900; }}
            lap = n;
        }}
        if (clearAt && t >= clearAt) {{ clearAt = 0; clear(); if (best) best.classList.remove('on'); }}
        lapEl.textContent = (lap % 58) + 1;
        place(f);
        if (!clearAt) for (var i = 0; i < 2; i++) if (f >= (i + 1) / 3 && secs[i].className === 'tc-s') paint(i, c[i]);
        var ms = Math.round(f * (n % 3 === 2 ? 87335 : 88120 + (n % 3) * 210));
        timeEl.textContent = Math.floor(ms / 60000) + ':' + ('0' + Math.floor(ms / 1000) % 60).slice(-2) + '.' + ('00' + ms % 1000).slice(-3);
        requestAnimationFrame(frame);
    }}
    requestAnimationFrame(frame);
}})();
</script>'''


# ---- D: hybrid: line-drawing car crosses the band, its run IS the lap; sectors light as it passes
D_HTML = f'''            <!-- Race Track (D hybrid) -->
            <div class="track tc-track dx-track">
                <svg class="tc-map dx-map" viewBox="0 0 1200 20" preserveAspectRatio="none" aria-hidden="true">
                    <path id="tcPath" d="M0 10 H1200" class="tc-base"/>
                    <path id="tcSeg1" d="M0 10 H1200" class="tc-seg"/><path id="tcSeg2" d="M0 10 H1200" class="tc-seg"/><path id="tcSeg3" d="M0 10 H1200" class="tc-seg"/>
                    <line x1="400" x2="400" y1="0" y2="20" class="dx-tick"/><line x1="800" x2="800" y1="0" y2="20" class="dx-tick"/>
                    <circle id="tcDot" r="0"/>
                </svg>
                <div class="container tc-board dx-board" aria-hidden="true">
                    <span class="tc-lap">Lap <b id="tcLapN">1</b>/58</span>
                    <span class="tc-s" id="tcS1">S1</span><span class="tc-s" id="tcS2">S2</span><span class="tc-s" id="tcS3">S3</span>
                    <span class="tc-time" id="tcTime">0:00.000</span>
                    <span class="tc-best" id="tcBest">Fastest lap</span>
                </div>
            </div>
            <div class="car-layer"><div class="hx-car dx-car">{LINES}{CAR}</div></div>
'''
D_CSS = BASE_CSS + TIMING_CSS + '''
        .hero-section .track.dx-track { height: 132px; }
        .dx-map { top: 74px; height: 8px; }
        .dx-tick { stroke: rgba(255,255,255,.35); }
        .dx-board { bottom: 10px; }
        .dx-car { bottom: 52px; width: 300px; animation: none; transform: translateX(-470px); }
        .hero-section > .container.hero-lead { padding-bottom: 170px; }
        @media (max-width: 860px) { .hero-section .track.dx-track { height: 104px; } .dx-map { top: 58px; } .dx-car { width: 190px; bottom: 44px; }
            .hero-section > .container.hero-lead { padding-bottom: 128px; } }
'''

VARIANTS = (('b2', B2_HTML, B2_CSS, ''), ('b3', B3_HTML, B3_CSS, ''),
            ('c2', C2_HTML, C2_CSS, timing_js()), ('d', D_HTML, D_CSS, timing_js(4200, drive_car=True)))
for key, html, css, js in VARIANTS:
    s = src[:A0] + html + src[A1:]
    s = s.replace('<head>', '<head>\n    <base href="/">', 1)
    s = s.replace('</head>', '    <style>' + css + '    </style>\n</head>', 1)
    s = s.replace('</body>', js + '\n</body>', 1)
    s = s.replace('<title>', '<title>[Preview ' + key.upper() + '] ', 1)
    open(OUT + f'hero-{key}.html', 'w', encoding='utf-8', newline='').write(s)
    print('wrote', f'scripts/scratch-hero/hero-{key}.html')
