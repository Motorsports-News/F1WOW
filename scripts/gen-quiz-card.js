/* gen-quiz-card.js - og-f1-quiz.jpg, the picture WhatsApp and others show for f1-quiz.html. Run from the repo root. */
const { chromium } = require(process.env.PLAYWRIGHT_CORE || 'C:/Users/Smart Joules/AppData/Roaming/npm/node_modules/@executeautomation/playwright-mcp-server/node_modules/playwright-core');
const t = require('../data/quiz-tracks.json').Suzuka, d = 'M' + t.p.map(p => p.join(' ')).join('L') + 'Z';
const html = `<link href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@600;800&display=block" rel="stylesheet"><style>
*{margin:0;box-sizing:border-box}body{width:1200px;height:630px;background:#0e0e13;color:#fff;font-family:'Barlow Condensed';position:relative;overflow:hidden}
.l{position:absolute;top:0;left:64px;display:flex;gap:12px}.l div{width:78px;padding:34px 0 16px;background:#23232c;border-radius:0 0 10px 10px;display:grid;justify-items:center;gap:10px}.l i{width:48px;height:48px;border-radius:50%;background:#ff1e12;border:3px solid #ff6a60}
h1{position:absolute;left:64px;top:236px;font:800 168px/.84 'Barlow Condensed'}p{position:absolute;left:68px;top:420px;font:600 54px/1.08 'Barlow Condensed'}b{position:absolute;left:68px;bottom:36px;font:800 34px/1 'Barlow Condensed'}b span{color:#ff2a1c}
svg{position:absolute;right:34px;top:40px;width:520px}</style>
<div class="l">${'<div><i></i><i></i></div>'.repeat(5)}</div><svg viewBox="-40 -40 ${t.w + 80} ${t.h + 80}" fill="none" stroke-linejoin="round"><path d="${d}" stroke="#33333f" stroke-width="50"/><path d="${d}" stroke="#fff" stroke-width="13"/></svg>
<h1>LIGHTS OUT</h1><p>The daily F1 quiz.<br>5 tricky questions. Can you get 500?</p><b>F1WOW <span>NEWS</span></b>`;
(async () => {
    const b = await chromium.launch({ executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe' }), p = await b.newPage({ viewport: { width: 1200, height: 630 } });
    await p.setContent(html, { waitUntil: 'networkidle' }); await p.evaluate(() => document.fonts.ready);
    await p.screenshot({ path: 'og-f1-quiz.jpg', type: 'jpeg', quality: 88 }); await b.close();
})();
