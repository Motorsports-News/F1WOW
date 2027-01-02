/* gen-circuit-card.js - og-circuit-<country>.jpg, the link picture of every circuit guide, from the page's own map.
   Everything stays inside the middle 630 x 630, because apps crop link pictures to a square. Run from the repo root after gen-circuit.py. */
const fs = require('fs');
const { chromium } = require(process.env.PLAYWRIGHT_CORE || 'C:/Users/Smart Joules/AppData/Roaming/npm/node_modules/@executeautomation/playwright-mcp-server/node_modules/playwright-core');
const css = fs.readFileSync('circuit.css', 'utf8');
const build = file => {
    const page = fs.readFileSync(file, 'utf8');
    const map = page.slice(page.indexOf('<div class="cg-map"'));
    const svg = map.match(/<svg[\s\S]*?<\/svg>/)[0].replace(/<circle[^>]*>/, '');
    return `<link href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@800&display=block" rel="stylesheet"><style>${css}
body{margin:0;width:1200px;height:630px;background:#15151e;color:#fff;font-family:'Barlow Condensed';text-transform:uppercase;font-weight:800}
.box{position:absolute;left:295px;top:0;width:610px;height:630px;text-align:center}.m{position:absolute;left:5px;top:128px;width:600px;height:416px;display:flex;align-items:center}.m svg{width:600px}
.t{position:absolute;top:34px;width:100%;font-size:78px;line-height:1;white-space:nowrap}.b{position:absolute;bottom:34px;width:100%;font-size:40px;line-height:1}.b em{font-style:normal;color:#ff4136}</style>
<div class="box"><div class="t">${map.match(/data-card="([^"]+)"/)[1]}</div><div class="m">${svg}</div><div class="b"><em>F1wow</em> circuit guide</div></div>`;
};
(async () => {
    const b = await chromium.launch({ executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe' });
    try {
        const p = await b.newPage({ viewport: { width: 1200, height: 630 } });
        for (const file of fs.readdirSync('.').filter(f => /^circuit-.*\.html$/.test(f))) {
            await p.setContent(build(file), { waitUntil: 'networkidle' });
            await p.evaluate(() => document.fonts.ready);
            await p.screenshot({ path: `og-${file.replace('.html', '.jpg')}`, type: 'jpeg', quality: 88 });
        }
    } finally { await b.close(); }
})();
