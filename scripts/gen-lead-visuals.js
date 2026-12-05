// gen-lead-visuals.js — crops each article's own best visual (chart, photo, figure, results table)
// into images/lead/<slug>.jpg so the homepage can lead with real article material.
//
// Needs the local preview server: `python server.py` (port 8000).
// Usage: node scripts/gen-lead-visuals.js [slug.html ...]   (no args = every article in articles.json)
// Per-article override in articles.json: "visualSelector": "<css selector>"  or  "visual": false  to skip.
const fs = require('fs');
const path = require('path');
const { chromium } = require('C:/Users/Smart Joules/AppData/Roaming/npm/node_modules/@executeautomation/playwright-mcp-server/node_modules/playwright-core');

const root = path.join(__dirname, '..');
const OUT_DIR = path.join(root, 'images', 'lead');
const BASE = 'http://localhost:8000/';
const manifest = JSON.parse(fs.readFileSync(path.join(root, 'articles.json'), 'utf8'));
const wanted = process.argv.slice(2);
const list = manifest.articles.filter(a => !wanted.length || wanted.includes(a.slug));

// Runs in the page: score candidate visuals inside the article body and return the best one's selector path.
function pickVisual(override) {
    const scope = document.querySelector('.article-full') || document.querySelector('main');
    if (!scope) return null;
    const mark = el => { el.setAttribute('data-lead-visual', '1'); return { w: el.getBoundingClientRect().width, h: el.getBoundingClientRect().height, kind: el.tagName.toLowerCase() + (el.className && typeof el.className === 'string' ? '.' + el.className.split(' ')[0] : '') }; };
    if (override) { const el = scope.querySelector(override); return el ? mark(el) : null; }
    const skip = el => el.closest('.share-section, .related-articles, .ig-embed, .instagram-media, header, footer, nav, .article-meta-footer, .breadcrumb');
    const cands = [];
    const push = (el, base) => {
        if (skip(el)) return;
        const r = el.getBoundingClientRect();
        if (r.width < 300 || r.height < 140 || r.height > 900) return;
        const ratio = r.width / r.height;
        if (ratio < 0.9 || ratio > 4.5) return;
        cands.push({ el, score: base + Math.min(r.width * r.height, 500000) / 100000 });
    };
    scope.querySelectorAll('img').forEach(el => { if (el.naturalWidth >= 500) push(el, 6); });
    scope.querySelectorAll('svg').forEach(el => { if (el.querySelectorAll('rect,path,line,circle,polyline').length >= 15) push(el.closest('figure, [class*="chart"], [class*="viz"]') || el, 5); });
    scope.querySelectorAll('figure, [class*="chart"], [class*="bars"], [class*="viz"]').forEach(el => {
        if (el.querySelectorAll('div, span, rect').length >= 15) push(el, 4);
    });
    // tables are deliberately not candidates: as thumbnails they read as walls of text
    if (!cands.length) return null;
    // prefer the earliest strong candidate: score minus a small penalty for depth into the article
    const top = scope.getBoundingClientRect().top;
    cands.forEach(c => { c.score -= (c.el.getBoundingClientRect().top - top) / 4000; });
    cands.sort((a, b) => b.score - a.score);
    return mark(cands[0].el);
}

(async () => {
    fs.mkdirSync(OUT_DIR, { recursive: true });
    const browser = await chromium.launch({ executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe', headless: true });
    const ctx = await browser.newContext({ viewport: { width: 1200, height: 900 }, deviceScaleFactor: 1.5 });
    await ctx.addInitScript(() => localStorage.setItem('f1wow_cookie_consent', 'essential'));
    const report = [];
    for (const a of list) {
        const out = path.join(OUT_DIR, a.slug.replace(/\.html$/, '.jpg'));
        if (a.visual === false) { if (fs.existsSync(out)) fs.unlinkSync(out); report.push(`skip   ${a.slug}`); continue; }
        const page = await ctx.newPage();
        await page.goto(BASE + a.slug, { waitUntil: 'load' });
        await page.waitForTimeout(1500);
        await page.evaluate(() => { const b = document.querySelector('.cookie-banner, #cookieConsent'); if (b) b.remove(); });
        const pick = await page.evaluate(pickVisual, a.visualSelector || null);
        if (!pick) { if (fs.existsSync(out)) fs.unlinkSync(out); report.push(`none   ${a.slug}`); await page.close(); continue; }
        // keep the picture, drop the words: titles, captions, hover hints and stat ledgers live in the headline already
        await page.evaluate(() => {
            const el = document.querySelector('[data-lead-visual]');
            el.querySelectorAll('figcaption, h1, h2, h3, h4, h5, h6, [class*="tip"], [class*="hint"], [class*="ledger"], [class*="caption"], [class*="note"], [class*="source"]')
                .forEach(n => { n.style.display = 'none'; });
            el.style.padding = '20px 24px';
            el.style.background = '#16161f';
            el.style.boxSizing = 'border-box';
        });
        const el = await page.$('[data-lead-visual]');
        await el.scrollIntoViewIfNeeded();
        await page.waitForTimeout(1200); // let any draw-in animation finish
        await el.screenshot({ path: out, type: 'jpeg', quality: 82 });
        report.push(`ok     ${a.slug}  <- ${pick.kind} ${Math.round(pick.w)}x${Math.round(pick.h)}`);
        await page.close();
    }
    await browser.close();
    console.log(report.join('\n'));
})();
