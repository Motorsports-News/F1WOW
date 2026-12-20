// build-home.js — regenerates the homepage front page (lead, secondary, latest), the full
// archive (stories.html), category pages, and data.json from articles.json (single source of truth).
//
// Publish workflow:
//   1. Add the article HTML file
//   2. Add one entry to articles.json
//   3. Optional lead visual: `python server.py` then `node scripts/gen-lead-visuals.js <slug>.html`
//      (crops the article's own chart/photo into images/lead/; set "visualAlt" in articles.json)
//   4. npm run publish   (this script + OG cards + sitemap)
//   5. commit + push
const fs = require('fs');
const path = require('path');
const root = path.join(__dirname, '..');

const MONTHS = ['January','February','March','April','May','June','July','August','September','October','November','December'];
const fmtDate = iso => {
    const [y, m, d] = iso.split('-').map(Number);
    return `${MONTHS[m - 1]} ${d}, ${y}`;
};
const fmtShort = iso => {
    const [, m, d] = iso.split('-').map(Number);
    return `${MONTHS[m - 1].slice(0, 3)} ${d}`;
};

const SECONDARY_COUNT = 3;
const LATEST_COUNT = 6;

const manifest = JSON.parse(fs.readFileSync(path.join(root, 'articles.json'), 'utf8'));
// newest first; break same-date ties by manifest order (last added = newest)
const articles = manifest.articles
    .map((a, i) => ({ a, i }))
    .sort((x, y) => y.a.date.localeCompare(x.a.date) || y.i - x.i)
    .map(x => x.a);
const newest = articles[0];

// sanity: every slug must exist as a file
for (const a of articles) {
    if (!fs.existsSync(path.join(root, a.slug))) {
        console.error(`ERROR: articles.json references missing file: ${a.slug}`);
        process.exit(1);
    }
}

const esc = s => String(s).replace(/&(?!amp;|lt;|gt;|quot;|#)/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
const visualPath = a => `images/lead/${a.slug.replace(/\.html$/, '.jpg')}`;
const hasVisual = a => a.visual !== false && fs.existsSync(path.join(root, visualPath(a)));

function thumbBlock(a, indent) {
    // lead chart/photo when the article has one; otherwise a typographic tile from the event (or label) so every row has a consistent visual
    if (hasVisual(a)) {
        return `${indent}    <span class="story-thumb" aria-hidden="true"><img src="${visualPath(a)}" alt="" loading="lazy" decoding="async" width="240" height="120"></span>\n`;
    }
    return `${indent}    <span class="story-thumb story-thumb--tile story-thumb--${a.category}" aria-hidden="true"><b>${esc(a.event || a.label)}</b><i>${esc(a.label)}</i></span>\n`;
}

function gridCard(a, indent) {
    return `${indent}<a href="${a.slug}" class="article-preview-card" data-category="${a.category}">
${thumbBlock(a, indent)}${indent}    <div class="article-preview-content">
${indent}        <div class="article-preview-meta">
${indent}            <span class="preview-category">${esc(a.label)}</span>
${indent}            <span class="preview-date">${fmtDate(a.date)}</span>
${indent}        </div>
${indent}        <h2 class="article-preview-title">${esc(a.title)}</h2>
${indent}        <p class="article-preview-excerpt">${esc(a.excerpt)}</p>
${indent}    </div>
${indent}</a>`;
}

function leadBlock(a) {
    const visual = hasVisual(a)
        ? `
                    <a href="${a.slug}" class="lead-visual" tabindex="-1" aria-hidden="true">
                        <img src="${visualPath(a)}" alt="${esc(a.visualAlt || '')}" loading="eager" decoding="async">
                    </a>`
        : '';
    const meta = [`<time datetime="${a.date}">${fmtDate(a.date)}</time>`];
    if (a.event) meta.push(`<span>${esc(a.event)}</span>`);
    return `                <article class="lead-story${visual ? '' : ' lead-story--text'}">${visual}
                    <div class="lead-text">
                        <p class="story-kicker">${esc(a.label)}</p>
                        <h2 class="lead-title"><a href="${a.slug}">${esc(a.featuredTitle || a.title)}</a></h2>
                        <p class="lead-excerpt">${esc(a.excerpt)}</p>
                        <p class="story-meta">${meta.join('<span aria-hidden="true"> · </span>')}</p>
                    </div>
                </article>`;
}

function secondaryBlock(list) {
    return list.map(a => `                <article class="secondary-story">
                    <p class="story-kicker">${esc(a.label)}</p>
                    <h3 class="secondary-title"><a href="${a.slug}">${esc(a.featuredTitle || a.title)}</a></h3>
                    <p class="secondary-excerpt">${esc(a.excerpt)}</p>
                    <p class="story-meta"><time datetime="${a.date}">${fmtDate(a.date)}</time></p>
                </article>`).join('\n');
}

function latestBlock(list) {
    return list.map(a => `                    <li class="latest-item">
                        <time datetime="${a.date}" class="latest-date">${fmtShort(a.date)}</time>
                        <a href="${a.slug}" class="latest-title">${esc(a.featuredTitle || a.title)}</a>
                        <span class="latest-label">${esc(a.label)}</span>
                    </li>`).join('\n');
}

function splice(content, tag, replacement, file) {
    const start = `<!-- BUILD:${tag}:START -->`;
    const end = `<!-- BUILD:${tag}:END -->`;
    const i = content.indexOf(start);
    const j = content.indexOf(end);
    if (i === -1 || j === -1) { console.error(`ERROR: markers ${tag} not found in ${file}`); process.exit(1); }
    return content.slice(0, i + start.length) + '\n' + replacement + '\n                ' + content.slice(j);
}

// ---- index.html (front page) ----
let idx = fs.readFileSync(path.join(root, 'index.html'), 'utf8');
const secondary = articles.slice(1, 1 + SECONDARY_COUNT);
const latest = articles.slice(1 + SECONDARY_COUNT, 1 + SECONDARY_COUNT + LATEST_COUNT);
idx = splice(idx, 'LEAD', leadBlock(newest), 'index.html');
idx = splice(idx, 'SECONDARY', secondaryBlock(secondary), 'index.html');
idx = splice(idx, 'LATEST', latestBlock(latest), 'index.html');
idx = idx.replace(/(<a href="stories\.html" class="section-link">All )\d+( articles)/, `$1${articles.length}$2`);
fs.writeFileSync(path.join(root, 'index.html'), idx);
console.log(`index.html: lead=${newest.slug}${hasVisual(newest) ? ' (with visual)' : ''}, secondary=${secondary.length}, latest=${latest.length}`);

// ---- stories.html (full archive with search + filters) ----
let st = fs.readFileSync(path.join(root, 'stories.html'), 'utf8');
st = splice(st, 'GRID', articles.map(a => gridCard(a, '                    ')).join('\n'), 'stories.html');
fs.writeFileSync(path.join(root, 'stories.html'), st);
console.log(`stories.html: ${articles.length} cards`);

// ---- category pages ----
const CATS = { 'race-reports.html': 'race', 'news.html': 'news', 'technical.html': 'technical' };
for (const [file, cat] of Object.entries(CATS)) {
    let c = fs.readFileSync(path.join(root, file), 'utf8');
    const list = articles.filter(a => a.category === cat);
    c = splice(c, 'GRID', list.map(a => gridCard(a, '                    ')).join('\n'), file);
    fs.writeFileSync(path.join(root, file), c);
    console.log(`${file}: ${list.length} cards`);
}

// ---- data.json ----
const dataJson = {
    latestPost: {
        title: newest.featuredTitle || newest.title,
        quote: newest.excerpt,
        driver: newest.driver || '',
        source: '@f1wow',
        sourceLink: 'https://www.instagram.com/f1wow/',
        image: 'f1-car-hero.webp',
        date: fmtDate(newest.date),
        event: newest.event || '',
        articleLink: newest.slug,
        tags: ['f1', 'f12026', 'formula1']
    }
};
fs.writeFileSync(path.join(root, 'data.json'), JSON.stringify(dataJson, null, 2));
console.log('data.json: latestPost =', newest.slug);
