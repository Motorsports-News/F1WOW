/* test-quiz.js [base] [screenshot folder] - checks the quiz questions against the data, then plays every day in Chrome. */
const { chromium } = require(process.env.PLAYWRIGHT_CORE || 'C:/Users/Smart Joules/AppData/Roaming/npm/node_modules/@executeautomation/playwright-mcp-server/node_modules/playwright-core');
const BASE = process.argv[2] || 'http://127.0.0.1:8010', SHOTS = process.argv[3];
const { days } = require('../data/quiz.json'), tracks = require('../data/quiz-tracks.json');
const races = require('../data/api/2026/results.json').MRData.RaceTable.Races;
let bad = 0;
const ok = (n, v, x) => { if (!v) bad++; console.log(v ? 'ok  ' : 'FAIL', n, v ? '' : x ?? ''); };
const wrongData = [], seen = new Set();
days.forEach((d, i) => {
    if (d.map(q => q.type).join() !== 'track,odd,podium,order,who') wrongData.push(`day ${i + 1} types`);
    d.forEach(q => {
        if (!/^https:\/\//.test(q.src[1]) || !q.why) wrongData.push(q.q);
        if (q.options && (new Set(q.options).size !== 4 || !q.options[q.answer])) wrongData.push(q.q);
        if (q.type === 'track' && (!tracks[q.track] || (q.q === 'Which circuit is this?' && q.options[q.answer] !== q.track))) wrongData.push(q.track);
        if (q.type === 'order' && [...q.order].sort().join() !== '0,1,2,3') wrongData.push(q.q);
        if (q.type === 'podium' && q.q.includes('2026')) {
            const same = races.filter(r => q.podium.every(([n, g, t], k) => r.Results[k].Driver.familyName === n && +r.Results[k].grid === g && r.Results[k].Constructor.constructorId === t));
            if (same.length !== 1 || !q.src[1].includes('/results/2026/')) wrongData.push(q.podium.join());
        }
        const text = JSON.stringify(q);
        if (/undefined|None|NaN|\bno times\b/.test(text)) wrongData.push(text);
        if (seen.has(q.q + (q.track || '') + [...(q.options || q.items.map(x => x[0]))].sort())) wrongData.push('repeated: ' + text);
        seen.add(q.q + (q.track || '') + [...(q.options || q.items.map(x => x[0]))].sort());
    });
});
ok(`${days.length * 5} questions are consistent with the data`, !wrongData.length, wrongData);
(async () => {
    const b = await chromium.launch({ executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe' });
    const play = async (day, size, right) => {
        const phone = size[0] < 500, c = await b.newContext({ viewport: { width: size[0], height: size[1] }, permissions: ['clipboard-read', 'clipboard-write'] }), p = await c.newPage(), errs = [];
        p.on('pageerror', e => errs.push(e.message));
        await p.addInitScript(() => localStorage.setItem('cookie-consent', 'declined'));
        await p.addInitScript(() => { navigator.clipboard.writeText = async t => { window.copied = t; }; });   // the real clipboard is shared by all players
        await p.goto(`${BASE}/f1-quiz.html?day=${day}`); await p.waitForSelector('#loBegin:enabled');
        const no = p.getByText('Essential only'); if (await no.isVisible().catch(() => false)) await no.click();
        const shot = async n => { if (SHOTS) { await p.waitForTimeout(n.includes('1') ? 1900 : 250); await p.screenshot({ path: `${SHOTS}/q-${phone ? 'phone' : 'desk'}-${n}.png` }); } };
        if (day === 1) await shot('0');
        await p.click('#loBegin');
        const wide = []; let order = true;
        for (const [i, q] of days[day - 1].entries()) {
            if (day === 1) await shot(`${i + 1}a`);
            if (q.type === 'order') { for (const k of right ? q.order : [...q.order].reverse()) await p.click(`.lo-slot >> nth=${k}`); if (day === 1) await shot('4b'); if (await p.evaluate(() => [...document.querySelectorAll('.is-picked')].some(b => getComputedStyle(b).getPropertyValue('--f').trim() !== '#fff'))) order = false; await p.click('.lo-orderbox .lo-go'); } else {
                if (q.type === 'who' && !right) await p.click('.lo-more');
                await p.click(`.lo-slot >> nth=${right ? q.answer : (q.answer + 1) % 4}`);
            }
            if (day === 1) { await p.waitForTimeout(400); await shot(`${i + 1}c`); }
            if (SHOTS && phone && [30].includes(day)) { await p.waitForTimeout(500); await p.screenshot({ path: `${SHOTS}/d${day}-${i + 1}.png`, fullPage: true }); }
            if (await p.locator('.is-on').count() !== i + 1) order = false;
            if (!await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth)) wide.push(i + 1);
            if (i === 1) { await p.reload(); await p.waitForSelector('#loBegin:enabled'); if (await p.innerText('#loBegin') !== 'CONTINUE') order = false; await p.click('#loBegin'); } else await p.click('#loAnswer .lo-go');
        }
        await p.waitForTimeout(1100);
        if (day === 1) await shot('end');
        const t = await p.innerText('#loTotal'), want = right ? '500' : '0';
        await p.click('#loShare'); const clip = await p.evaluate(() => window.copied || '');
        ok(`day ${day} ${phone ? 'phone' : 'desktop'} ${right ? 'all right' : 'all wrong'}: score, lights, resume, share, width, errors`,
            t === want && order && !wide.length && !errs.length && clip.includes(`${want}/500`) && clip.includes('f1-quiz.html') && await p.locator('.is-on').count() === 0, { t, order, wide, errs, clip });
        await c.close();
    };
    await Promise.all([play(1, [1366, 768], true), play(1, [390, 844], false), play(2, [1366, 768], false), play(2, [390, 844], true), play(3, [1366, 768], true), play(3, [360, 640], false)]);
    // every later day once on a small phone and once on a desktop, one all right and the other all wrong, six at a time
    const queue = days.slice(3).flatMap((_, i) => [[i + 4, [360, 640], i % 2 === 0], [i + 4, [1366, 768], i % 2 === 1]]);
    await Promise.all([...Array(6)].map(async () => { while (queue.length) await play(...queue.shift()); }));
    {   // score history: three days in a row, then a gap and a new month
        const c = await b.newContext({ viewport: { width: 1366, height: 900 } }), p = await c.newPage(), errs = [], put = {};
        p.on('pageerror', e => errs.push(e.message));
        const read = async day => { await p.goto(`${BASE}/f1-quiz.html?day=${day}`); await p.waitForSelector('#loBegin:enabled', { state: 'attached' }); return (await p.innerText('#loFacts').catch(() => '')).replace(/\s+/g, ' '); };
        await read(1); ok('no history shown to a new visitor', !await p.isVisible('#loSeason'));
        [[0, [100, 0, 100, 50, 50]], [1, [100, 100, 100, 100, 100]], [30, [0, 0, 0, 25, 0]]].forEach(([d, a]) => { put[d] = a; });
        await p.evaluate(log => localStorage.setItem('f1wow_quiz', JSON.stringify({ day: 30, done: log[30], streak: 1, best: 2, last: 30, log })), put);
        let t = await read(3); ok('day 3: yesterday 500, January and all time 825', /Yesterday 500 January 2027 825 3 played, average 275 All time 825 3 played, best 500/.test(t), t);
        if (SHOTS) { await p.locator('#loSeason').scrollIntoViewIfNeeded(); await p.screenshot({ path: `${SHOTS}/q-season.png` }); }
        await p.click('#loBegin'); ok('history hidden while playing', !await p.isVisible('#loSeason'));
        t = await read(2); ok('a finished day cannot be played again', await p.isVisible('#loEnd') && await p.innerText('#loTotal') === '500');
        t = await read(33); ok('new month starts at 0, yesterday not played', /Yesterday Not played February 2027 0 No quiz played All time 825/.test(t), t);
        await p.click('#loPrev'); ok('earlier month opens', /January 2027 825/.test((await p.innerText('#loFacts')).replace(/\s+/g, ' ')) && await p.locator('#loDays li').count() === 31);
        await p.evaluate(() => localStorage.setItem('f1wow_quiz', '{"done":[],"log":5}')); await read(1); ok('broken saved data is ignored', !errs.length, errs);
        await c.close();
    }
    await b.close();
    console.log(bad ? `${bad} FAILED` : 'ALL PASSED'); process.exit(bad ? 1 : 0);
})();
