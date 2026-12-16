"""Put the chosen hero car band (D1 3D: 2.5D car whose run is a lap, sector boxes S1-S3) on index.html.
Source of the markup/CSS/JS: scripts/scratch-hero/gen-hero-d1-3d.py (owner chose it 2026-12-16).
Replaces the old track + clip-art car markup, removes the old car CSS, adds the new CSS + JS."""
import re

ROOT = 'E:/Insta/'
g = open(ROOT + 'scripts/scratch-hero/gen-hero-d1-3d.py', encoding='utf-8').read()
ns = {'__file__': ROOT + 'scripts/scratch-hero/gen-hero-d1-3d.py'}
exec(g[:g.index('s = src[:A0] + HTML')], ns)          # defines HTML, CSS, JS3 (uses current index.html as src)
HTML, CSS, JS = ns['HTML'], ns['CSS'], ns['JS3']

p = ROOT + 'index.html'
s = open(p, encoding='utf-8').read()
assert 'dx-track' not in s, 'already applied'

# 1) markup: old track + car + speed lines -> new band
a = s.index('            <!-- Race Track -->')
b = s.index('            <div class="container hero-lead">')
s = s[:a] + HTML.replace('<!-- Race Track (D, carbon) -->', '<!-- Race Track: the car\'s run is a lap; sectors light up as it passes -->') + s[b:]

# 2) remove the old clip-art car CSS (rules that only styled .car-wrap / .speed-trail / .race-car)
dead = [r'\n        /\* Animated car \*/', r'\n        \.car-wrap \{[^}]*\}', r'\n        \.speed-trail \{[^}]*\}', r'\n        \.race-car \{[^}]*\}',
        r'\n        @keyframes raceBy \{(?:[^{}]*\{[^}]*\})*\s*\}', r'\n            \.car-wrap \{ width: 270px; \}', r'\n            \.speed-trail \{[^}]*\}',
        r'\n        \.hero-paused \.car-wrap \{[^}]*\}', r'\n        \.hero-paused \.speed-line \{[^}]*\}',
        r'\n        /\* car-wrap is square[^*]*\*/', r'\n        \.hero-section \.car-wrap \{[^}]*\}', r'\n            \.hero-section \.car-wrap \{[^}]*\}']
for pat in dead:
    s, n = re.subn(pat, '', s, count=1)
    assert n == 1, pat
s = s.replace('            .car-wrap { animation: none; left: 50%; transform: translate(-50%, -50%); }\n', '')
assert 'car-wrap' not in s and 'speed-trail' not in s and 'raceBy' not in s, 'old car CSS left'

# 3) new CSS + JS
s = s.replace('</head>', '    <style>/* hero car band (scripts/apply-hero-car.py) */' + CSS + '    </style>\n</head>', 1)
s = s.replace('    <script src="script.js', JS + '\n    <script src="script.js', 1)
open(p, 'w', encoding='utf-8', newline='').write(s)
print('index.html: hero car band replaced')
