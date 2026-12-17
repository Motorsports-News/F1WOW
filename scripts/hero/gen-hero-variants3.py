"""Round 3: option D (car run = lap, sectors light up) with a properly proportioned 2026 car in 3 styles.
Scale: 500 px = 5.5 m (91 px/m), ground y=104, 18-inch wheels (720 mm -> r 33), wheelbase 62% of length.
Writes hero-d1/d2/d3.html. Scratch only, never commit."""
import os

HERE = os.path.dirname(os.path.abspath(__file__)) + '/'
prev = open(HERE + 'gen-hero-variants2.py', encoding='utf-8').read()
exec(prev[:prev.index('VARIANTS = (')])        # reuse src, A0/A1, TIMING_CSS, timing_js, LINES

# ------------------------------------------------------------------ geometry (shared by all styles)
RW, FW = (96, 71), (404, 71)          # rear / front axle
BODY = ('M58 60 C110 53 152 41 192 31 L204 22 C209 17 222 16 229 20 L237 32 L246 46 L302 48 '
        'C342 52 402 60 470 70 C477 71 480 73 479 76 C478 78 474 79 470 79 C432 78 404 78 374 80 '
        'L360 86 L334 96 L142 98 L112 96 C92 92 72 86 58 80 Z')
SIDEPOD_TOP = 'M306 54 C262 52 204 54 152 62 C130 66 112 72 100 78'
INLET = 'M306 54 C298 55 293 62 295 71'
UNDERCUT = 'M295 71 C270 83 222 89 168 91'
HALO = 'M246 46 C254 30 290 27 305 44'
HALO_PILLAR = 'M300 33 L309 47'
REAR_WING = 'M14 19 L52 17 L55 66 L41 73 L17 64 Z'
FRONT_WING = 'M420 96 L488 91 L491 100 L418 102 Z'
FW_FLAP = 'M424 90 C446 88 468 84 489 77'


def wheel(c, ink, ring, rim_fill):
    cx, cy = c
    spokes = ''.join(f'<path d="M0 0 L0 -20" transform="rotate({a})"/>' for a in range(0, 360, 36))
    return f'''<g transform="translate({cx} {cy})">
      <circle r="33" fill="#0a0a0d" stroke="{ink}" stroke-width="1.2"/>
      <circle r="28.5" fill="none" stroke="{ring}" stroke-width="2"/>
      <circle r="22" fill="{rim_fill}" stroke="{ink}" stroke-opacity=".55" stroke-width="1"/>
      <g class="hx-spin" stroke="{ink}" stroke-opacity=".38" stroke-width="1.6">{spokes}</g>
      <circle r="6" fill="#0a0a0d" stroke="{ink}" stroke-opacity=".6" stroke-width="1"/></g>'''


def car(style):
    if style == 'carbon':       # realistic: carbon body, red livery sweep, big white F1WOW
        ink, ring = '#d9d9de', '#e10600'
        defs = '''<defs><linearGradient id="cb" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2a2a31"/><stop offset=".55" stop-color="#16161b"/><stop offset="1" stop-color="#0c0c10"/></linearGradient>
          <linearGradient id="rd" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ff2a1f"/><stop offset="1" stop-color="#b80500"/></linearGradient></defs>'''
        body = f'<path d="{BODY}" fill="url(#cb)" stroke="{ink}" stroke-opacity=".5" stroke-width="1"/>'
        livery = ('<path d="M100 76 C130 66 172 58 214 54 L306 52 C350 55 410 62 470 71 L471 74 C410 66 350 60 300 60 '
                  'C250 62 190 68 150 76 C130 80 114 84 104 86 Z" fill="url(#rd)"/>'
                  '<path d="M192 31 L204 22 C209 17 222 16 229 20 L237 32 C224 30 206 30 192 31 Z" fill="url(#rd)"/>')
        wings = (f'<path d="{REAR_WING}" fill="#121216" stroke="{ink}" stroke-opacity=".55" stroke-width="1"/>'
                 '<path d="M17 25 L52 24" stroke="url(#rd)" stroke-width="5"/><path d="M18 34 L53 33" stroke="#e10600" stroke-width="2.5"/>'
                 f'<path d="{FRONT_WING}" fill="#121216" stroke="{ink}" stroke-opacity=".55" stroke-width="1"/>'
                 f'<path d="{FW_FLAP}" stroke="#e10600" stroke-width="3" fill="none"/><path d="M489 75 L491 100" stroke="{ink}" stroke-width="1.2"/>')
        brand = ('<text x="236" y="80" text-anchor="middle" fill="#fff" font-family="Barlow Condensed, sans-serif" font-weight="800" '
                 'font-style="italic" font-size="21" letter-spacing="1.5">F1WOW</text>'
                 '<text x="34" y="56" text-anchor="middle" fill="#fff" font-family="Barlow Condensed, sans-serif" font-weight="800" font-size="8.5" letter-spacing=".5">F1WOW</text>')
        rim = '#1d1d24'
    elif style == 'hairline':   # technical: hairline white edges, black body, single red pinstripe
        ink, ring = '#f4f4f4', 'rgba(244,244,244,.25)'
        defs = ''
        body = f'<path d="{BODY}" fill="#0e0e12" stroke="{ink}" stroke-width="1.1"/>'
        livery = ('<path d="M104 84 C150 74 220 64 300 60 C350 60 410 66 470 73" fill="none" stroke="#e10600" stroke-width="2.2"/>'
                  '<path d="M120 60 L190 44 M150 66 L196 56" stroke="rgba(244,244,244,.18)" stroke-width="1" fill="none"/>')
        wings = (f'<path d="{REAR_WING}" fill="#0e0e12" stroke="{ink}" stroke-width="1.1"/>'
                 f'<path d="M17 25 L52 24 M18 33 L53 32" stroke="{ink}" stroke-width="1"/>'
                 f'<path d="{FRONT_WING}" fill="#0e0e12" stroke="{ink}" stroke-width="1.1"/>'
                 f'<path d="{FW_FLAP}" stroke="{ink}" stroke-width="1" fill="none"/><path d="M489 75 L491 100" stroke="{ink}" stroke-width="1.1"/>')
        brand = ('<text x="232" y="81" text-anchor="middle" fill="none" stroke="#f4f4f4" stroke-width=".9" font-family="Barlow Condensed, sans-serif" '
                 'font-weight="800" font-size="22" letter-spacing="2">F1WOW</text>'
                 '<text x="35" y="52" text-anchor="middle" fill="#e10600" font-family="Barlow Condensed, sans-serif" font-weight="800" font-size="10" letter-spacing=".5">F1WOW</text>')
        rim = '#0e0e12'
    else:                        # poster: flat red car, black aero, white F1WOW
        ink, ring = '#f4f4f4', '#f4f4f4'
        defs = ''
        body = f'<path d="{BODY}" fill="#E10600"/>'
        livery = ('<path d="M334 96 L142 98 L112 96 C92 92 72 86 58 80 L60 72 C100 80 140 86 300 88 L360 86 Z" fill="#0d0d10"/>'
                  '<path d="M374 80 C404 78 432 78 470 79 C474 79 478 78 479 76 L470 76 C430 74 400 74 370 76 Z" fill="#0d0d10"/>')
        wings = (f'<path d="{REAR_WING}" fill="#0d0d10"/><path d="M17 25 L52 24" stroke="#E10600" stroke-width="4"/>'
                 f'<path d="{FRONT_WING}" fill="#0d0d10"/><path d="{FW_FLAP}" stroke="#0d0d10" stroke-width="3.5" fill="none"/>'
                 '<path d="M489 75 L491 100" stroke="#0d0d10" stroke-width="2"/>')
        brand = ('<text x="234" y="80" text-anchor="middle" fill="#fff" font-family="Barlow Condensed, sans-serif" font-weight="800" '
                 'font-size="23" letter-spacing="1">F1WOW</text>')
        rim = '#18181d'
    lines = (f'<path d="{SIDEPOD_TOP}" stroke="{ink}" stroke-opacity=".5" stroke-width="1" fill="none"/>'
             f'<path d="{INLET}" stroke="{ink}" stroke-opacity=".8" stroke-width="1.2" fill="none"/>'
             f'<path d="{UNDERCUT}" stroke="{ink}" stroke-opacity=".35" stroke-width="1" fill="none"/>'
             '<path d="M142 98 L334 96" stroke="rgba(244,244,244,.25)" stroke-width="1"/>') if style != 'poster' else \
            (f'<path d="{INLET}" stroke="#0d0d10" stroke-width="1.6" fill="none"/>'
             f'<path d="{UNDERCUT}" stroke="#0d0d10" stroke-opacity=".55" stroke-width="1.2" fill="none"/>')
    mount = (f'<path d="M50 62 L66 70 M46 40 C54 44 58 52 62 60" stroke="{"#0d0d10" if style == "poster" else ink}" '
             f'stroke-opacity=".6" stroke-width="2" fill="none"/>')
    susp = (f'<path d="M96 71 L132 60 M96 71 L134 78 M404 71 L360 57 M404 71 L362 74 M404 71 L372 50" '
            f'stroke="{ink}" stroke-opacity=".55" stroke-width="1.1" fill="none"/>')
    helmet = '<circle cx="270" cy="43" r="8.5" fill="#f4f4f4"/><path d="M265 40.5 H278" stroke="#e10600" stroke-width="3.2"/>'
    cockpit = (f'<path d="{HALO}" stroke="{"#0d0d10" if style == "poster" else ink}" stroke-width="2.6" fill="none"/>'
               f'<path d="{HALO_PILLAR}" stroke="{"#0d0d10" if style == "poster" else ink}" stroke-width="2.2"/>'
               f'<path d="M302 45 h9 v-4 h-9 z" fill="{"#0d0d10" if style == "poster" else ink}" opacity=".8"/>')
    return f'''<svg class="hx-svg" viewBox="0 0 520 110" aria-hidden="true" stroke-linejoin="round" stroke-linecap="round">{defs}
  <ellipse cx="252" cy="104.5" rx="230" ry="3.5" fill="rgba(0,0,0,.6)"/>
  {mount}{wings}{susp}{helmet}{body}{livery}{lines}{brand}{cockpit}
  {wheel(RW, ink, ring, rim)}{wheel(FW, ink, ring, rim)}
</svg>'''


SUBTLE_LINES = '<span class="hx-lines dx-lines"><i></i><i></i><i></i></span>'


def d_html(style):
    return f'''            <!-- Race Track (D, {style}) -->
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
            <div class="car-layer"><div class="hx-car dx-car">{SUBTLE_LINES}{car(style)}</div></div>
'''


D3_CSS = BASE_CSS + TIMING_CSS + '''
        .hero-section .track.dx-track { height: 158px; }
        .dx-map { top: 104px; height: 8px; }
        .dx-tick { stroke: rgba(255,255,255,.35); }
        .dx-board { bottom: 8px; }
        .dx-car { bottom: 50px; width: 480px; animation: none; transform: translateX(-560px); }
        .dx-lines { top: 30%; height: 50%; width: 30vw; }
        .dx-lines i { background: linear-gradient(90deg, transparent, rgba(244,244,244,.28)) !important; }
        .dx-lines i:nth-child(1) { top: 0; width: 70%; } .dx-lines i:nth-child(2) { top: 45%; width: 100%; } .dx-lines i:nth-child(3) { top: 90%; width: 50%; }
        .hero-section > .container.hero-lead { padding-bottom: 190px; }
        @media (max-width: 860px) { .hero-section .track.dx-track { height: 118px; } .dx-map { top: 76px; } .dx-car { width: 280px; bottom: 38px; }
            .hero-section > .container.hero-lead { padding-bottom: 140px; } }
'''
JS = timing_js(4600, drive_car=True).replace('(f * (window.innerWidth + 520) - 470)', '(f * (window.innerWidth + 620) - (car.offsetWidth + 40))')

for key, style in (('d1', 'carbon'), ('d2', 'hairline'), ('d3', 'poster')):
    s = src[:A0] + d_html(style) + src[A1:]
    s = s.replace('<head>', '<head>\n    <base href="/">', 1)
    s = s.replace('</head>', '    <style>' + D3_CSS + '    </style>\n</head>', 1)
    s = s.replace('</body>', JS + '\n</body>', 1)
    s = s.replace('<title>', '<title>[Preview ' + key.upper() + '] ', 1)
    open(HERE + f'hero-{key}.html', 'w', encoding='utf-8', newline='').write(s)
    print('wrote', f'scripts/scratch-hero/hero-{key}.html')

# a still image of the three cars side by side, for quick comparison
sheet = '<!DOCTYPE html><html><head><meta charset="utf-8"><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:ital,wght@0,800;1,800&display=swap"><style>body{background:#131318;margin:0;padding:30px;font-family:sans-serif;color:#aaa}div{margin:0 0 26px}svg{width:900px;display:block}</style></head><body>'
for key, style in (('D1 carbon', 'carbon'), ('D2 hairline', 'hairline'), ('D3 poster', 'poster')):
    sheet += f'<div><p>{key}</p>{car(style)}</div>'
open(HERE + 'cars-sheet.html', 'w', encoding='utf-8').write(sheet + '</body></html>')
print('wrote scripts/scratch-hero/cars-sheet.html')
