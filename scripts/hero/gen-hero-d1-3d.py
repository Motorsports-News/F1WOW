"""D1 in 2.5D: depth-shaded carbon car, metallic wheels with visible tread width, highlights, soft contact
shadow, and a slight yaw as it passes (front visible on entry, rear on exit). F1WOW kept crisp: whole-pixel
GPU transforms + dark outline on the letters. Writes hero-d1-3d.html. Scratch only."""
import os

HERE = os.path.dirname(os.path.abspath(__file__)) + '/'
g3 = open(HERE + 'gen-hero-variants3.py', encoding='utf-8').read()
exec(g3[:g3.index("for key, style in (('d1'")])      # geometry, BODY etc., src, TIMING_CSS, timing_js, BASE_CSS

INK = '#d9d9de'


def wheel3d(c, gid):
    cx, cy = c
    spokes = ''.join(f'<path d="M0 -6 L0 -20" transform="rotate({a})"/>' for a in range(0, 360, 36))
    return f'''<g transform="translate({cx} {cy})">
      <ellipse cx="5" cy="-1" rx="31" ry="33" fill="#050507"/>
      <circle r="33" fill="url(#tyre)"/>
      <circle r="33" fill="none" stroke="rgba(255,255,255,.22)" stroke-width="1"/>
      <circle r="28.5" fill="none" stroke="#e10600" stroke-width="2.2"/>
      <circle r="22" fill="url(#{gid})"/>
      <g class="hx-spin" stroke="#c9ccd2" stroke-opacity=".7" stroke-width="2.2" stroke-linecap="round">{spokes}</g>
      <circle r="22" fill="none" stroke="rgba(255,255,255,.35)" stroke-width="1"/>
      <circle r="6" fill="url(#hub)"/>
      <path d="M-24 -18 A30 30 0 0 1 10 -30" stroke="rgba(255,255,255,.18)" stroke-width="2" fill="none"/></g>'''


DEFS = '''<defs>
  <linearGradient id="cb3" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3a3a43"/><stop offset=".35" stop-color="#1f1f26"/><stop offset=".75" stop-color="#121217"/><stop offset="1" stop-color="#07070a"/></linearGradient>
  <linearGradient id="rd3" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ff4a3d"/><stop offset=".45" stop-color="#e10600"/><stop offset="1" stop-color="#8a0300"/></linearGradient>
  <linearGradient id="spec" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".55"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
  <radialGradient id="tyre" cx=".42" cy=".38" r=".7"><stop offset="0" stop-color="#2a2a30"/><stop offset=".7" stop-color="#121215"/><stop offset="1" stop-color="#050506"/></radialGradient>
  <radialGradient id="rimR" cx=".35" cy=".3" r=".8"><stop offset="0" stop-color="#4a4d55"/><stop offset=".6" stop-color="#202228"/><stop offset="1" stop-color="#0d0e11"/></radialGradient>
  <radialGradient id="rimF" cx=".35" cy=".3" r=".8"><stop offset="0" stop-color="#4a4d55"/><stop offset=".6" stop-color="#202228"/><stop offset="1" stop-color="#0d0e11"/></radialGradient>
  <radialGradient id="hub" cx=".4" cy=".35" r=".7"><stop offset="0" stop-color="#e10600"/><stop offset="1" stop-color="#6e0200"/></radialGradient>
  <linearGradient id="haloG" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#6b6e76"/><stop offset=".5" stop-color="#e8e9ec"/><stop offset="1" stop-color="#6b6e76"/></linearGradient>
  <radialGradient id="helm" cx=".38" cy=".3" r=".8"><stop offset="0" stop-color="#ffffff"/><stop offset=".7" stop-color="#d6d6da"/><stop offset="1" stop-color="#8c8c93"/></radialGradient>
  <filter id="soft" x="-20%" y="-200%" width="140%" height="500%"><feGaussianBlur stdDeviation="3"/></filter>
</defs>'''

CAR3D = f'''<svg class="hx-svg" viewBox="0 0 520 112" aria-hidden="true" stroke-linejoin="round" stroke-linecap="round" text-rendering="geometricPrecision">{DEFS}
  <ellipse cx="252" cy="104" rx="236" ry="6" fill="#000" opacity=".75" filter="url(#soft)"/>
  <ellipse cx="96" cy="104" rx="34" ry="3" fill="#000"/><ellipse cx="404" cy="104" rx="34" ry="3" fill="#000"/>
  <!-- far-side rear wing endplate + wing mount (depth) -->
  <path d="M20 17 L57 15 L60 62 L46 69 L23 61 Z" fill="#0b0b0e"/>
  <path d="M50 62 L66 70 M46 40 C54 44 58 52 62 60" stroke="#55565d" stroke-width="2.4" fill="none"/>
  <path d="{REAR_WING}" fill="url(#cb3)" stroke="rgba(255,255,255,.28)" stroke-width="1"/>
  <path d="M17 25 L52 24" stroke="url(#rd3)" stroke-width="5.5"/><path d="M18 34 L53 33" stroke="#e10600" stroke-width="2.6"/>
  <path d="M96 71 L132 60 M96 71 L134 78 M404 71 L360 57 M404 71 L362 74 M404 71 L372 50" stroke="#6a6c73" stroke-width="1.6" fill="none"/>
  <circle cx="270" cy="43" r="8.5" fill="url(#helm)"/><path d="M264.5 40.5 H278.5" stroke="#e10600" stroke-width="3.4"/>
  <!-- body with depth -->
  <path d="{BODY}" fill="url(#cb3)"/>
  <path d="M100 76 C130 66 172 58 214 54 L306 52 C350 55 410 62 470 71 L471 74 C410 66 350 60 300 60 C250 62 190 68 150 76 C130 80 114 84 104 86 Z" fill="url(#rd3)"/>
  <path d="M192 31 L204 22 C209 17 222 16 229 20 L237 32 C224 30 206 30 192 31 Z" fill="url(#rd3)"/>
  <!-- specular highlights along the top surfaces -->
  <path d="M70 58 C110 52 152 41 190 32" stroke="url(#spec)" stroke-width="1.6" fill="none"/>
  <path d="M308 50 C350 54 410 61 466 69" stroke="url(#spec)" stroke-width="1.4" fill="none"/>
  <path d="M206 21 C212 18 220 18 226 20" stroke="rgba(255,255,255,.6)" stroke-width="1.2" fill="none"/>
  <!-- sidepod volume: shadow under the shoulder, inlet, undercut -->
  <path d="{SIDEPOD_TOP}" stroke="rgba(255,255,255,.22)" stroke-width="1" fill="none"/>
  <path d="M295 71 C270 83 222 89 168 91 L150 94 L300 92 Z" fill="rgba(0,0,0,.55)"/>
  <path d="{INLET}" stroke="#0a0a0d" stroke-width="3" fill="none"/><path d="M304 55 C297 57 294 63 296 70" stroke="rgba(255,255,255,.35)" stroke-width="1" fill="none"/>
  <path d="M142 98 L334 96" stroke="#000" stroke-width="2"/>
  <!-- brand: crisp, outlined so it reads while moving -->
  <text x="232" y="80.5" text-anchor="middle" fill="#fff" stroke="#3a0100" stroke-width="2.4" paint-order="stroke" font-family="Barlow Condensed, sans-serif" font-weight="800" font-style="italic" font-size="24" letter-spacing="1.6">F1WOW</text>
  <text x="34" y="56" text-anchor="middle" fill="#fff" font-family="Barlow Condensed, sans-serif" font-weight="800" font-size="9" letter-spacing=".5">F1WOW</text>
  <!-- halo + mirror -->
  <path d="{HALO}" stroke="url(#haloG)" stroke-width="3" fill="none"/>
  <path d="{HALO_PILLAR}" stroke="#b7b9bf" stroke-width="2.4"/>
  <path d="M302 45 h9 v-4 h-9 z" fill="#2a2a30" stroke="rgba(255,255,255,.4)" stroke-width=".8"/>
  <!-- front wing with depth (far endplate behind) -->
  <path d="M424 94 L492 89 L494 97 L422 99 Z" fill="#0b0b0e"/>
  <path d="{FRONT_WING}" fill="url(#cb3)" stroke="rgba(255,255,255,.3)" stroke-width="1"/>
  <path d="{FW_FLAP}" stroke="url(#rd3)" stroke-width="3.2" fill="none"/><path d="M489 75 L491 100" stroke="#b7b9bf" stroke-width="1.4"/>
  {wheel3d(RW, 'rimR')}{wheel3d(FW, 'rimF')}
</svg>'''

HTML = d_html('carbon').replace(car('carbon'), CAR3D)
CSS = D3_CSS + '''
        .hero-section .car-layer { perspective: 1400px; }
        .dx-car { transform-style: preserve-3d; backface-visibility: hidden; }
        .dx-car .hx-svg { transform: rotateY(var(--yaw, 0deg)); transform-origin: 50% 80%; transition: none; }
        .dx-lines i { background: linear-gradient(90deg, transparent, rgba(244,244,244,.22)) !important; }
'''
# whole-pixel GPU moves (crisp text) + yaw from +14deg (approaching) to -14deg (leaving)
JS3 = timing_js(4600, drive_car=True).replace(
    "if (car) car.style.transform = 'translateX(' + (f * (window.innerWidth + 520) - 470) + 'px)';",
    "if (!car) return; var x = Math.round(f * (window.innerWidth + 620) - (car.offsetWidth + 40));"
    " car.style.transform = 'translate3d(' + x + 'px,0,0)';"
    " var mid = (x + car.offsetWidth / 2) / window.innerWidth - .5;"
    " car.style.setProperty('--yaw', (-mid * 28).toFixed(1) + 'deg');")
assert 'translate3d' in JS3
s = src[:A0] + HTML + src[A1:]
s = s.replace('<head>', '<head>\n    <base href="/">', 1)
s = s.replace('</head>', '    <style>' + CSS + '    </style>\n</head>', 1)
s = s.replace('</body>', JS3 + '\n</body>', 1)
s = s.replace('<title>', '<title>[Preview D1 3D] ', 1)
open(HERE + 'hero-d1-3d.html', 'w', encoding='utf-8', newline='').write(s)
open(HERE + 'car-3d-sheet.html', 'w', encoding='utf-8').write(
    '<!DOCTYPE html><html><head><meta charset="utf-8"><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:ital,wght@0,800;1,800&display=swap">'
    '<style>body{background:#131318;margin:0;padding:30px}svg{width:920px;display:block;margin-bottom:30px}</style></head><body>'
    + car('carbon') + CAR3D + '</body></html>')
print('wrote hero-d1-3d.html + car-3d-sheet.html')
