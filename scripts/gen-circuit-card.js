/* gen-circuit-card.js - og-circuit-bahrain.jpg, the link picture of circuit-bahrain.html, from the page's own map.
   Everything stays inside the middle 630 x 630, because apps crop link pictures to a square. Run from the repo root after gen-circuit.py. */
const fs = require('fs');
const { chromium } = require(process.env.PLAYWRIGHT_CORE || 'C:/Users/Smart Joules/AppData/Roaming/npm/node_modules/@executeautomation/playwright-mcp-server/node_modules/playwright-core');
const page = fs.readFileSync('circuit-bahrain.html', 'utf8');
const svg = page.slice(page.indexOf('<div class="cg-map">')).match(/<svg[\s\S]*?<\/svg>/)[0].replace(/<circle[^>]*>/, '');
const css = fs.readFileSync('circuit.css', 'utf8');
const html = `<link href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@800&display=block" rel="stylesheet"><style>${css}
body{margin:0;width:1200px;height:630px;background:#15151e;color:#fff;font-family:'Barlow Condensed';text-transform:uppercase;font-weight:800}
.box{position:absolute;left:295px;top:0;width:610px;height:630px;text-align:center}.box svg{width:600px;position:absolute;left:5px;top:128px}
.t{position:absolute;top:34px;width:100%;font-size:78px;line-height:1;white-space:nowrap}.b{position:absolute;bottom:34px;width:100%;font-size:40px;line-height:1}.b em{font-style:normal;color:#ff4136}</style>
<div class="box"><div class="t">Bahrain in 1:29.841</div>${svg}<div class="b"><em>F1wow</em> circuit guide</div></div>`;
(async () => {
    const b = await chromium.launch({ executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe' });
    try {
        const p = await b.newPage({ viewport: { width: 1200, height: 630 } });
        await p.setContent(html, { waitUntil: 'networkidle' });
        await p.evaluate(() => document.fonts.ready);
        await p.screenshot({ path: 'og-circuit-bahrain.jpg', type: 'jpeg', quality: 88 });
    } finally { await b.close(); }
})();
