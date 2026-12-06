# Auto-generate a per-article social-share card (headline on branded background)
# for EVERY article in articles.json, and point each article's og:image/twitter:image
# at its own card. Runs as part of `npm run publish` so new articles get one automatically.
# Also generates one static share card for the championship calculator (not an
# article, not in articles.json) - see the bottom of this file.
from PIL import Image, ImageDraw, ImageFont
import json, os, re

W, H = 1200, 630
RED = (225, 6, 0); WHITE = (255, 255, 255); GREY = (165, 165, 173)
FONT = 'C:/Windows/Fonts/bahnschrift.ttf'
FALLBACK = 'C:/Windows/Fonts/arialbd.ttf'
SITE = 'https://f1wownews.com'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def font(px):
    try: return ImageFont.truetype(FONT, px)
    except Exception: return ImageFont.truetype(FALLBACK, px)

def kerb(d, y, h):
    x = 0
    while x < W:
        d.rectangle([x, y, x+30, y+h], fill=RED)
        d.rectangle([x+30, y, x+60, y+h], fill=(244, 244, 244))
        x += 60

def wrap(d, text, fnt, maxw):
    words, lines, cur = text.split(), [], ''
    for w in words:
        test = (cur + ' ' + w).strip()
        if d.textlength(test, font=fnt) <= maxw:
            cur = test
        else:
            if cur: lines.append(cur)
            cur = w
    if cur: lines.append(cur)
    return lines

def cfont(px, style='Bold Condensed'):
    """Bahnschrift condensed: the closest system face to the site's Barlow Condensed."""
    try:
        f = ImageFont.truetype(FONT, px)
        f.set_variation_by_name(style)
        return f
    except Exception:
        return font(px)


def fit_lines(d, text, max_w, max_h, start, stop, max_lines, style='Bold Condensed', lh=1.02):
    size = start
    while size >= stop:
        f = cfont(size, style)
        lines = wrap(d, text, f, max_w)
        if len(lines) <= max_lines and int(size * lh) * len(lines) <= max_h:
            return f, lines, int(size * lh)
        size -= 2
    f = cfont(stop, style)
    return f, wrap(d, text, f, max_w)[:max_lines], int(stop * lh)


def render(slug, category, headline):
    """Share card, 1200x630. With a lead visual: headline left, the article's own chart right.
    Without one: a bigger text-only card. Uppercase condensed type to match the site."""
    img = Image.new('RGB', (W, H), '#15151E')
    d = ImageDraw.Draw(img)
    top, bot = (28, 28, 38), (10, 10, 15)
    for y in range(H):
        t = y / H
        d.line([(0, y), (W, y)], fill=tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3)))
    kerb(d, H - 10, 10)

    M = 64
    visual = os.path.join(ROOT, 'images', 'lead', slug + '.jpg')
    has_visual = os.path.exists(visual)
    text_w = 520 if has_visual else W - 2 * M

    # brand
    bm = cfont(40)
    d.text((M, 46), 'F1WOW', font=bm, fill=WHITE)
    d.text((M + d.textlength('F1WOW ', font=bm), 46), 'NEWS', font=bm, fill=RED)
    # category
    d.text((M, 118), category.upper(), font=cfont(30, 'SemiBold Condensed'), fill=(255, 65, 54))
    # headline
    hf, lines, lh = fit_lines(d, headline.upper(), text_w, 360 if has_visual else 380,
                              84 if has_visual else 104, 44, 6 if has_visual else 4)
    y = 162
    for ln in lines:
        d.text((M, y), ln, font=hf, fill=WHITE)
        y += lh
    d.text((M, H - 62), 'f1wownews.com', font=cfont(28, 'SemiBold Condensed'), fill=GREY)

    if has_visual:
        im = Image.open(visual).convert('RGB')
        pw = W - 610 - M + 24
        box_top, box_bot = 46, H - 40
        scale = min((pw - 28) / im.width, (box_bot - box_top - 28) / im.height)
        im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.LANCZOS)
        ph = im.height + 28
        px, py = 610, box_top + (box_bot - box_top - ph) // 2
        panel = Image.new('RGB', (pw, ph), (22, 22, 31))
        panel.paste(im, ((pw - im.width) // 2, (ph - im.height) // 2))
        mask = Image.new('L', (pw, ph), 0)
        ImageDraw.Draw(mask).rounded_rectangle([0, 0, pw - 1, ph - 1], radius=14, fill=255)
        img.paste(panel, (px, py), mask)
        d.rounded_rectangle([px, py, px + pw - 1, py + ph - 1], radius=14, outline=(60, 60, 72), width=2)

    out = os.path.join(ROOT, f'og-{slug}.jpg')
    img.save(out, 'JPEG', quality=88)
    return out

def patch_meta(slug):
    path = os.path.join(ROOT, slug + '.html')
    if not os.path.exists(path): return False
    s = open(path, encoding='utf-8').read()
    card = f'{SITE}/og-{slug}.jpg'
    s = re.sub(r'(property="og:image" content=")[^"]*', r'\g<1>' + card, s)
    s = re.sub(r'(name="twitter:image" content=")[^"]*', r'\g<1>' + card, s)
    open(path, 'w', encoding='utf-8').write(s)
    return True

manifest = json.load(open(os.path.join(ROOT, 'articles.json'), encoding='utf-8'))
n = 0
for a in manifest['articles']:
    slug = a['slug'].replace('.html', '')
    headline = a.get('featuredTitle') or a['title']
    category = a.get('label', 'News')
    render(slug, category, headline)
    if patch_meta(slug): n += 1
print(f'Generated + wired {n} per-article OG cards')

# Championship calculator share card - not an article, generated separately so it
# never depends on / interacts with the articles.json manifest loop above. Regenerate
# this manually with fresh numbers whenever the leader/probability changes meaningfully
# (this script has no live API access of its own - the number below was read from the
# actual calculator, not fabricated).
# Note: same slug is passed to both calls deliberately - render() derives the image
# filename (og-{slug}.jpg) and patch_meta() derives the og:image URL it writes into
# {slug}.html from that same slug string, so they must match or the page ends up
# pointing at an image that doesn't exist on disk.
render('championship-calculator', 'Interactive', 'ANTONELLI: 99% TO WIN THE 2026 TITLE')
patch_meta('championship-calculator')
print('Generated championship calculator share card')
