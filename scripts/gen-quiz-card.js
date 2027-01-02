/* gen-quiz-card.js - og-f1-quiz-wheel.jpg, the picture WhatsApp, Instagram and others show for f1-quiz.html.
   Apps cut link pictures to a square or a wide box, so everything that matters stays inside the middle 630 x 630.
   Apps also keep old pictures for weeks: after a redesign, save under a new file name and update f1-quiz.html.
   Run from the repo root. */
const fs = require('fs');
const { chromium } = require(process.env.PLAYWRIGHT_CORE || 'C:/Users/Smart Joules/AppData/Roaming/npm/node_modules/@executeautomation/playwright-mcp-server/node_modules/playwright-core');
const wheel = 'data:image/jpeg;base64,' + fs.readFileSync('scripts/quiz-card-wheel.jpg').toString('base64');
const html = `<link href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@800&display=block" rel="stylesheet">
<style>*{margin:0}body{background:#0b0c10}canvas{display:block}i{font:800 9px 'Barlow Condensed'}</style><i>F1</i><canvas id="c" width="1200" height="630" style="position:absolute;inset:0"></canvas>`;
(async () => {
    const b = await chromium.launch({ executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe' });
    try {
        const p = await b.newPage({ viewport: { width: 1200, height: 630 } });
        await p.setContent(html, { waitUntil: 'networkidle' });
        await p.evaluate(async src => {
            await document.fonts.load('800 100px "Barlow Condensed"', 'F1 QUIZ');
            const img = new Image(); img.src = src; await img.decode();
            const c = document.getElementById('c').getContext('2d');
            const w = 626, k = w / img.width, x = (1200 - w) / 2, sh = 630 / k, sy = img.height - sh - 62;
            // the studio background carries on to both sides of the wheel picture
            c.filter = 'blur(10px)';
            c.drawImage(img, 0, sy, 6, sh, -40, -20, x + 100, 670);
            c.drawImage(img, img.width - 6, sy, 6, sh, x + w - 60, -20, x + 100, 670);
            c.filter = 'none';
            // soft left and right edges, so no seam shows
            const o = new OffscreenCanvas(w, 630), e = o.getContext('2d'), m = e.createLinearGradient(0, 0, w, 0);
            [[0, 0], [.02, 1], [.98, 1], [1, 0]].forEach(([t, a]) => m.addColorStop(t, `rgba(0,0,0,${a})`));
            e.drawImage(img, 0, sy, img.width, sh, 0, 0, w, 630);
            e.globalCompositeOperation = 'destination-in'; e.fillStyle = m; e.fillRect(0, 0, w, 630);
            c.drawImage(o, x, 0);
            for (const [a, z] of [[0, x], [1200, x + w]]) {
                const g = c.createLinearGradient(a, 0, z, 0);
                g.addColorStop(0, 'rgba(6,7,10,.75)'); g.addColorStop(1, 'rgba(6,7,10,0)');
                c.fillStyle = g; c.fillRect(Math.min(a, z), 0, x, 630);
            }
            c.textAlign = 'center'; c.fillStyle = '#fff'; c.font = '800 100px "Barlow Condensed"';
            c.font = `800 ${Math.floor(100 * 570 / c.measureText('DAILY F1 QUIZ').width)}px "Barlow Condensed"`;
            c.fillText('DAILY F1 QUIZ', 600, 146);
        }, wheel);
        await p.screenshot({ path: 'og-f1-quiz-wheel.jpg', type: 'jpeg', quality: 90 });
    } finally { await b.close(); }
})().catch(e => { console.error(e.message); process.exit(1); });
