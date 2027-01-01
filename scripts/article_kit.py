"""article_kit.py — build a new F1wow article from an existing, already-tested article shell.

Usage pattern (see .claude/skills/f1wow-article/SKILL.md for the full workflow):

    import sys; sys.path.insert(0, 'E:/Insta/scripts')
    from article_kit import *
    a = Article('my-new-slug.html', shell=SHELL_DATA)
    a.meta(title='Search Title ≤60 chars', h1='Display headline', desc='150–160 char description',
           date='2026-12-07', crumb='Short breadcrumb name', event='2026 Abu Dhabi Grand Prix')
    a.accent('#5B8FE0')                                   # story accent (team colour, lifted for contrast)
    a.css(CHART_CSS)                                      # only if using reach/line/butterfly charts
    a.body(hero(...) + intro(...) + section(...) + ...)    # article content, built from helpers below
    a.related([(slug, label, title), ...])                # exactly 4 cards
    a.share('Short share sentence')
    a.js(COUNTDOWN_JS)                                    # optional
    a.write()

Every chart is static HTML/SVG with real text: it reads with JS off, in screenshots, and for
screen readers (role="img" + aria-label). Nothing is hidden behind scroll animations.
"""
import html
import json
import re

from season import ROOT  # noqa: E402
SHELL_DATA = 'hadjar-maiden-pole-abu-dhabi-gp-2026.html'   # has pole-slate, career strip, gap table, bar list CSS
SITE = 'https://f1wownews.com/'


# ============================================================ shell
class Article:
    def __init__(self, slug, shell=SHELL_DATA):
        assert slug.endswith('.html') and re.fullmatch(r'[a-z0-9-]+\.html', slug), slug
        self.slug, self.shell = slug, shell
        self.s = open(ROOT + shell, encoding='utf-8').read()

    def meta(self, title, h1, desc, date, crumb, event, tag='Formula 1'):
        """title: <title>/og/twitter (≤60 chars before ' - F1wow News'); h1: JSON-LD headline (plain text);
        tag: main driver or team of the story (article:tag). desc: meta/og/twitter/JSON-LD description; date: YYYY-MM-DD; crumb: breadcrumb + BreadcrumbList name."""
        assert len(title) <= 60, f'title too long for Google ({len(title)} > 60)'
        assert len(desc) <= 160, f'description too long for Google ({len(desc)} > 160)'
        s = self.s
        old_title = re.search(r'<title>(.*?) - F1wow News</title>', s).group(1)
        s = s.replace(old_title + ' - F1wow News', title + ' - F1wow News')
        s = s.replace(self.shell[:-5], self.slug[:-5])                      # canonical, og:url, og:image, share URLs
        for prop in ('<meta name="description" content="', '<meta property="og:description" content="',
                     '<meta name="twitter:description" content="'):
            s = re.sub(re.escape(prop) + r'[^"]*', lambda m: prop + html.escape(desc, quote=True), s, count=1)
        s = re.sub(r'"headline": "[^"]*"', '"headline": ' + json.dumps(h1), s, count=1)
        s = re.sub(r'("@type": "NewsArticle".*?"description": )"[^"]*"', lambda m: m.group(1) + json.dumps(desc), s, count=1, flags=re.S)
        s = re.sub(r'"datePublished": "[^"]*"', f'"datePublished": "{date}"', s, count=1)
        s = re.sub(r'"dateModified": "[^"]*"', f'"dateModified": "{date}"', s, count=1)
        s = re.sub(r'(<meta property="article:published_time" content=")[^"]*', lambda m: m.group(1) + date, s, count=1)
        s = re.sub(r'(<meta property="article:tag" content=")[^"]*', lambda m: m.group(1) + html.escape(tag, quote=True), s, count=1)
        s = re.sub(r'("about":\s*\[?\s*\{\s*"@type": "Thing",\s*"name": )"[^"]*"', lambda m: m.group(1) + json.dumps(event), s, count=1)
        s = re.sub(r'("position": 2, "name": )"[^"]*"', lambda m: m.group(1) + json.dumps(crumb), s, count=1)
        s = re.sub(r'(<nav class="breadcrumb".*?<span aria-current="page">)[^<]*', lambda m: m.group(1) + crumb, s, count=1, flags=re.S)
        self.s = s
        return self

    def accent(self, hex_colour):
        """Story accent used by pole-slate, career strip highlight, bar-list highlight, gap-table pole row."""
        self.s = re.sub(r'--gas: [^;]+;', f'--gas: {hex_colour};', self.s, count=1)
        r, g, b = (int(hex_colour[i:i + 2], 16) for i in (1, 3, 5))
        self.s = re.sub(r'(rgba\()\d+, \d+, \d+(, 0\.(?:13|16|42|22|55)\))', rf'\g<1>{r}, {g}, {b}\2', self.s)
        return self

    def css(self, extra):
        self.s = self.s.replace('/* IMP:CSS:END */', extra + '\n/* IMP:CSS:END */', 1)
        return self

    def body(self, content):
        a = self.s.index('        <article class="article-full">')
        b = self.s.index('                <!-- Share Section -->')
        self.s = self.s[:a] + '        <article class="article-full">\n' + content + '\n' + self.s[b:]
        return self

    def related(self, cards):
        assert len(cards) == 4, 'use exactly 4 related cards'
        inner = ''.join(f'''                    <a href="{slug}" class="related-card">
                        <span class="related-category">{label}</span>
                        <h3>{title}</h3>
                    </a>
''' for slug, label, title in cards)
        ra = self.s.index('<div class="related-grid">') + len('<div class="related-grid">\n')
        rb = self.s.index('                </div>\n            </div>\n        </section>', ra)
        self.s = self.s[:ra] + inner + self.s[rb:]
        return self

    def share(self, text):
        q = re.sub(r'[^A-Za-z0-9-]', lambda m: '%%%02X' % ord(m.group(0)), text)
        self.s = re.sub(r'(api\.whatsapp\.com/send\?text=)[^"]*', lambda m: m.group(1) + q + '%20-%20' + SITE + self.slug, self.s)
        self.s = re.sub(r'(twitter\.com/intent/tweet\?text=)[^&]*', lambda m: m.group(1) + q, self.s)
        return self

    def js(self, script_body):
        a = self.s.index('<script>/* IMP:JS:START */')
        b = self.s.index('/* IMP:JS:END */</script>') + len('/* IMP:JS:END */</script>')
        self.s = self.s[:a] + '<script>/* IMP:JS:START */\n' + script_body + '\n/* IMP:JS:END */</script>' + self.s[b:]
        return self

    def write(self):
        s = self.s
        body = s.split('<article class="article-full">')[1].split('<!-- Related Articles -->')[0]
        # guardrails: no emoji in headings, no markdown leaks, no leftover shell story
        for h in re.findall(r'<h[1-4][^>]*>(.*?)</h[1-4]>', body, re.S):
            assert not re.search('[\U0001F300-\U0001FAFF\u2600-\u27BF\u2300-\u23FF]', h), f'emoji in heading: {h}'
        assert '**' not in body, 'markdown bold leaked'
        assert self.slug[:-5] in s.split('</head>')[0], 'slug missing from head'
        open(ROOT + self.slug, 'w', encoding='utf-8', newline='').write(s)
        words = len(re.sub(r'<[^>]+>', ' ', body).split())
        print(f'wrote {self.slug}: {len(s)} bytes, ~{words} words in body')
        return words


# ============================================================ content blocks
def hero(category, date_iso, date_label, h1, standfirst, minutes):
    return f'''            <div class="article-hero">
                <div class="article-hero-bg"></div>
                <div class="container">
                    <div class="article-meta-top">
                        <span class="article-category">{category}</span>
                        <span class="article-date"><time datetime="{date_iso}">{date_label}</time></span>
                    </div>
                    <h1 class="article-title-full">{h1}</h1>
                    <p class="article-subtitle-full">{standfirst}</p>
                    <div class="article-meta-footer">
                        <span class="article-author">By <a href="about.html" class="author-link">F1wow Team</a></span>
                        <span class="article-read-time">{minutes} min read</span>
                    </div>
                </div>
            </div>

            <div class="article-content">
'''


def intro(dateline, text):
    return f'''                <div class="article-intro">
                    <p><strong>{dateline}</strong> &mdash; {text}</p>
                </div>
'''


def section(h2, *blocks):
    inner = '\n'.join(b if b.lstrip().startswith('<') else f'                    <p>{b}</p>' for b in blocks)
    return f'''
                <div class="article-section">
                    <h2>{h2}</h2>
{inner}
                </div>
'''


def end_content():
    """Close .article-content; call after the last section (share block follows from the shell)."""
    return ''


def note(text):
    return f'<p class="chart-note">{text}</p>'


def stat_slate(label, big, sub, facts):
    """Headline stat panel (pole time, winning margin...). facts: [(label, value), ...] max 3."""
    dl = ''.join(f'<div><dt>{k}</dt><dd>{v}</dd></div>' for k, v in facts)
    return f'''                <div class="pole-slate">
                    <div class="ps-main"><span class="ps-label">{label}</span><span class="ps-time">{big}</span><span class="ps-margin">{sub}</span></div>
                    <dl class="ps-facts">{dl}</dl>
                </div>
'''


def gap_table(rows, caption, time_head='Time'):
    """rows: (pos, driver, team, team_css_colour, time, gap_or_None). First row is the highlighted reference."""
    worst = max([r[5] for r in rows if r[5]] or [1])
    out = []
    for pos, drv, team, col, t, gap in rows:
        if gap is None:
            out.append(f'<tr class="is-pole" style="--team:{col}"><td class="rank">{pos}</td><td class="driver">{drv}</td><td class="team">{team}</td><td class="time">{t}</td><td class="gapcell is-pole-gap"><span class="gapnum">&mdash;</span></td></tr>')
        else:
            out.append(f'<tr style="--team:{col}"><td class="rank">{pos}</td><td class="driver">{drv}</td><td class="team">{team}</td><td class="time">{t}</td><td class="gapcell"><span class="gapbar"><i style="--s:{gap / worst:.3f}"></i></span><span class="gapnum">+{gap:.3f}</span></td></tr>')
    return f'''                    <div class="table-wrap"><table class="q3-table" id="q3Table">
                        <caption class="sr-only">{caption}</caption>
                        <thead><tr><th scope="col">Pos</th><th scope="col">Driver</th><th scope="col">Team</th><th scope="col">{time_head}</th><th scope="col">Gap</th></tr></thead>
                        <tbody>{''.join(out)}</tbody>
                    </table></div>
'''


def bar_list(rows, aria, chart_id, note_text=None):
    """Ranked horizontal bars (wait-chart). rows: (name, value, value_label, right_text, highlight)."""
    mx = max(r[1] for r in rows) or 1
    li = ''.join(f'''<li class="wait-row{' is-hi' if hi else ''}" style="--s:{v / mx:.4f};--i:{k}">
                            <span class="w-name">{n}</span><span class="w-track"><i></i><b class="w-num">{lab}</b></span><span class="w-where">{right}</span>
                        </li>''' for k, (n, v, lab, right, hi) in enumerate(rows))
    return (f'''                    <ol class="wait-chart" id="{chart_id}" role="list" aria-label="{aria}">{li}</ol>
''' + (f'                    {note(note_text)}\n' if note_text else ''))


def career_strip(starts, title, sub, flag, ledger, aria, pole_label=None):
    """starts: [(label, grid_int_or_0, kind)] kind in {'', 'podium', 'win', 'absent', 'pole'}; axis built by caller via sub.
    Bar height = grid slot (P1 tallest). ledger: [(number, text), ...]."""
    ticks = []
    for i, (lab, grid, kind) in enumerate(starts):
        h = 100 if kind == 'pole' else (12 if grid == 0 else round(100 - (grid - 1) * 84 / 21))
        cls = {'podium': 'tick is-podium', 'win': 'tick is-win', 'absent': 'tick is-absent', 'pole': 'tick is-pole'}.get(kind, 'tick')
        attrs = f'tabindex="0" role="listitem" aria-label="{lab}"' if kind in ('podium', 'win', 'pole') else 'aria-hidden="true"'
        style = f'--i:{i}' if kind == 'absent' else f'--h:{h}%;--i:{i}'
        ticks.append(f'<span class="{cls}" style="{style}" data-label="{lab}" {attrs}></span>')
    led = ''.join(f'<span><b class="n">{n}</b> {t}</span>' for n, t in ledger)
    return f'''                <figure class="career-strip" id="careerStrip">
                    <figcaption class="cs-head"><span class="cs-title">{title}</span><span class="cs-sub">{sub}</span></figcaption>
                    {f'<p class="cs-flag"><span>{flag} <span aria-hidden="true">&darr;</span></span></p>' if flag else ''}
                    <div class="cs-plot" role="list" aria-label="{aria}">{''.join(ticks)}</div>
                    <p class="cs-tip" id="csTip" role="status" aria-live="polite">Hover or focus a bar to see the race</p>
                    <div class="cs-ledger">{led}</div>
                </figure>
'''


def lights_out(start_utc_iso, label, fallback, grid_line=''):
    g = f'<span class="lo-grid">{grid_line}</span>' if grid_line else ''
    return f'''                    <div class="lights-out" id="lightsOut" data-start="{start_utc_iso}">
                        <span class="lo-label">{label}</span><span class="lo-clock" id="loClock">{fallback}</span>{g}
                    </div>
'''


COUNTDOWN_JS = '''    (function () {
        var lo = document.getElementById('lightsOut'), clock = document.getElementById('loClock');
        if (!lo || !clock) return;
        var start = new Date(lo.getAttribute('data-start')).getTime();
        if (isNaN(start)) return;
        (function tick() {
            var d = start - Date.now();
            if (d <= 0) { clock.textContent = d > -2 * 3600 * 1000 ? 'Race under way' : 'Race finished'; return; }
            var h = Math.floor(d / 3600000), m = Math.floor(d / 60000) % 60, s = Math.floor(d / 1000) % 60;
            clock.textContent = (h > 24 ? Math.floor(h / 24) + 'd ' + (h % 24) + 'h' : h + 'h ' + ('0' + m).slice(-2) + 'm ' + ('0' + s).slice(-2) + 's') + ' to lights out';
            setTimeout(tick, 1000);
        })();
    })();'''

STRIP_JS = '''    (function () {
        var plot = document.querySelector('.cs-plot'), tip = document.getElementById('csTip');
        if (!plot || !tip) return;
        var idle = tip.textContent;
        var show = function (t) { if (t && t.dataset && t.dataset.label) { tip.textContent = t.dataset.label; tip.classList.add('is-live'); } };
        var clear = function () { tip.textContent = idle; tip.classList.remove('is-live'); };
        plot.addEventListener('pointerover', function (e) { show(e.target.closest('.tick')); });
        plot.addEventListener('pointerleave', clear);
        plot.addEventListener('focusin', function (e) { show(e.target.closest('.tick')); });
        plot.addEventListener('focusout', clear);
    })();'''

# reach / line / butterfly charts live in finale_charts.py (CHART_CSS, reach, butterfly) — re-exported here.
import sys as _sys
_sys.path.insert(0, ROOT + 'scripts')
from finale_charts import CHART_CSS, reach, butterfly  # noqa: E402


def line_chart(series, labels, ymax, ystep, aria, annotate=None, label_every=5, xtitle=None, ytitle=None):
    """Multi-line SVG chart. series: [(name, colour, [values...])]; labels: x labels per point.
    annotate: (index, text) puts a note at that x. End labels show name + last value."""
    W, H, L, R, T, B = 720, 300, 44, 110, 16, 34
    if xtitle or ytitle:      # room for axis titles: wider left margin, taller bottom
        H, L, B = 336, 64, 62
    n = len(labels)
    x = lambda i: L + (W - L - R) * (i / (n - 1))
    y = lambda v: T + (H - T - B) * (1 - v / ymax)
    grid = ''.join(f'<line x1="{L}" x2="{W - R}" y1="{y(v):.1f}" y2="{y(v):.1f}"/><text class="ylab" x="{L - 8}" y="{y(v) + 4:.1f}" text-anchor="end">{v}</text>'
                   for v in range(0, ymax + 1, ystep))
    xl = ''.join(f'<text class="xlab" x="{x(i):.1f}" y="{H - B + 22}" text-anchor="middle">{labels[i]}</text>'
                 for i in range(n) if i % label_every == 0 or i == n - 1)
    lines, ends = '', ''
    for k, (name, col, vals) in enumerate(series):
        pts = ' '.join(f'{x(i):.1f},{y(v):.1f}' for i, v in enumerate(vals))
        lines += f'<polyline points="{pts}" fill="none" stroke="{col}" stroke-width="3" stroke-linejoin="round"/>'
        ends += f'<text class="end" x="{x(n - 1) + 10:.1f}" y="{y(vals[-1]) + 4 + k * 16:.1f}" fill="{col}">{name} {vals[-1]:g}</text>'
    ann = ''
    if annotate:
        i, text = annotate
        ann = f'<line class="gapline" x1="{x(i):.1f}" x2="{x(i):.1f}" y1="{T}" y2="{H - B}"/><text class="note" x="{x(i) - 6:.1f}" y="{T + 14}" text-anchor="end">{text}</text>'
    axt = ''
    if ytitle:
        mid = (T + H - B) / 2
        axt += f'<text class="axt" transform="rotate(-90 14 {mid:.1f})" x="14" y="{mid:.1f}" text-anchor="middle">{ytitle}</text>'
    if xtitle:
        axt += f'<text class="axt" x="{(L + W - R) / 2:.1f}" y="{H - 8}" text-anchor="middle">{xtitle}</text>'
    return f'''                    <figure class="duel"><svg viewBox="0 0 {W} {H}" data-geom="{W},{L},{R},{T},{H - B}" role="img" aria-label="{html.escape(aria, quote=True)}">
                        <g class="grid">{grid}</g>{xl}{axt}{ann}{lines}{ends}
                    </svg></figure>
'''


def add_to_manifest(entry):
    """Append an articles.json entry (2-space indent, UTF-8). Required: slug title excerpt date category label."""
    for k in ('slug', 'title', 'excerpt', 'date', 'category', 'label'):
        assert k in entry, k
    assert entry['category'] in ('race', 'news', 'technical'), entry['category']
    p = ROOT + 'articles.json'
    d = json.load(open(p, encoding='utf-8'))
    d['articles'] = [a for a in d['articles'] if a['slug'] != entry['slug']] + [entry]
    open(p, 'w', encoding='utf-8', newline='').write(json.dumps(d, indent=2, ensure_ascii=False) + '\n')
    print('articles.json:', entry['slug'])
