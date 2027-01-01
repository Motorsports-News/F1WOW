// Season rollover test: opens the key pages with the season switch set to 2026 and 2027 against a simulated Jolpica.
// Usage: node scripts/test-season-rollover.js [base url]   (serve this folder first)
const { chromium } = require('C:/Users/Smart Joules/AppData/Roaming/npm/node_modules/@executeautomation/playwright-mcp-server/node_modules/playwright-core');
const fs = require('fs'), path = require('path');
const ROOT = path.join(__dirname, '..'), BASE = process.argv[2] || 'http://localhost:8010';
const read = f => JSON.parse(fs.readFileSync(path.join(ROOT, 'data', f), 'utf8'));
const cal = read('calendar-2027.json').races, r1 = read('api/2026/1/results.json').MRData.RaceTable.Races[0];
const wrap = (o, total) => ({ MRData: { limit: '100', offset: '0', total: String(total), ...o } });
const sched = cal.map(r => ({ season: '2027', round: String(r.round), raceName: r.name + ' Grand Prix', date: r.raceDate, time: '15:00:00Z',
    Circuit: { circuitName: r.circuit, Location: { locality: r.city, country: r.name } }, ...(r.sprint ? { Sprint: { date: r.raceDate, time: '11:00:00Z' } } : {}) }));
const race1 = { ...sched[0], Results: r1.Results };
const pts = {}; r1.Results.forEach(x => { pts[x.Driver.driverId] = x; });
const order = Object.values(pts).sort((a, b) => b.points - a.points);
const teams = {}; r1.Results.forEach(x => { const t = teams[x.Constructor.constructorId] ||= { Constructor: x.Constructor, p: 0, w: 0 }; t.p += +x.points; t.w += x.position === '1' ? 1 : 0; });
function sim2027(url, started) {
    const p = url.split('/f1/2027')[1].split('?')[0];
    const table = R => wrap({ RaceTable: { season: '2027', Races: R } }, R.reduce((n, r) => n + (r.Results ? r.Results.length : 1), 0));
    if (p === '.json') return table(sched);
    if (/driverstandings/.test(p)) return wrap({ StandingsTable: { StandingsLists: started ? [{ season: '2027', round: '1', DriverStandings: order.map((x, i) => ({ position: String(i + 1), points: x.points, wins: x.position === '1' ? '1' : '0', Driver: x.Driver, Constructors: [x.Constructor] })) }] : [] } }, 1);
    if (/constructorstandings/.test(p)) return wrap({ StandingsTable: { StandingsLists: started ? [{ season: '2027', round: '1', ConstructorStandings: Object.values(teams).sort((a, b) => b.p - a.p).map((t, i) => ({ position: String(i + 1), points: String(t.p), wins: String(t.w), Constructor: t.Constructor })) }] : [] } }, 1);
    if (/results\/1/.test(p)) return table(started ? [{ ...race1, Results: [race1.Results[0]] }] : []);
    if (/results/.test(p)) return table(started ? [race1] : []);
    return table([]);
}
const SCEN = { now2026: [2026, null], pre2027: [2027, false], after2027: [2027, true], down2027: [2027, 'down'] };
const PAGES = ['index.html', 'championship.html', 'race-hub.html', 'championship-calculator.html', 'driver-russell.html', 'team-mercedes.html', 'drivers.html'];
(async () => {
    const b = await chromium.launch({ executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe', headless: true });
    const out = {};
    await Promise.all(Object.entries(SCEN).map(async ([name, [year, mode]]) => {
        const ctx = await b.newContext({ viewport: { width: 1366, height: 900 } }); out[name] = {};
        await ctx.route(/script\.js/, async r => r.fulfill({ contentType: 'text/javascript', body: fs.readFileSync(path.join(ROOT, 'script.js'), 'utf8').replace(/const CURRENT_YEAR = \d+;/, `const CURRENT_YEAR = ${year};`) }));
        let live = 0;
        await ctx.route(/api\.jolpi\.ca/, r => {
            live++;
            if (mode === 'down') return r.abort();
            return /\/f1\/2027/.test(r.request().url()) ? r.fulfill({ json: sim2027(r.request().url(), mode) }) : r.abort();
        });
        await ctx.route(/googletagmanager|google-analytics|googlesyndication|fonts\.g|instagram/, r => r.abort());
        for (const pg of PAGES) {
            const p = await ctx.newPage(), errs = []; p.on('pageerror', e => errs.push(e.message));
            await p.goto(`${BASE}/${pg}`, { waitUntil: 'domcontentloaded' }); await p.waitForTimeout(mode === 'down' ? 3500 : 2200);
            out[name][pg] = await p.evaluate(() => {
                const t = (s, n = 90) => { const e = document.querySelector(s); return e ? e.innerText.replace(/\s+/g, ' ').trim().slice(0, n) : undefined; };
                return JSON.parse(JSON.stringify({ strip: t('.race-strip'), season: [...document.querySelectorAll('[data-season],[data-log-season]')].map(e => e.textContent).join(','), drv: t('#driverStandings', 70), con: t('#constructorStandings', 50),
                    graph: document.querySelectorAll('#championshipSvg .data-point').length || undefined, hub: [t('#hubRound'), t('#hubTitle'), t('#hubCircuit'), t('#hubNext')].filter(Boolean).join(' | ') || undefined,
                    calc: t('.calc-season-done') || t('#calcResultsSection', 120), log: document.querySelector('.season-log-scroll tbody') ? document.querySelectorAll('.season-log-scroll tbody tr').length + ' rows' : undefined, tiles: [t('#statPos'), t('#statPts')].filter(Boolean).join('/') || undefined, roster: t('.roster-card', 50) }));
            });
            if (errs.length) out[name][pg].ERR = errs;
            await p.close();
        }
        out[name].jolpicaCalls = live;
    }));
    let bad = 0;
    const ok = (name, cond) => { console.log(cond ? 'ok  ' : 'FAIL', name); if (!cond) bad++; };
    for (const [n, o] of Object.entries(out)) {
        const y = n === 'after2027' ? 2027 : 2026, c = o['championship.html'];
        ok(n + ': no page errors', !Object.values(o).some(v => v && v.ERR));
        ok(n + ': standings headings say ' + y, c.season === [y, y, y].join());
        ok(n + ': standings show the right season', y === 2026 ? /Antonelli.*442/.test(c.drv) : /Russell.*25 pts/.test(c.drv));
        ok(n + ': graph drawn', c.graph === (y === 2026 ? 138 : 6));
        ok(n + ': profile heading and tile agree', o['driver-russell.html'].season === String(y) && o['driver-russell.html'].tiles === (y === 2026 ? 'P3/294' : 'P1/25'));
        ok(n + ': calculator', y === 2026 ? /2026 SEASON COMPLETE/.test(o['championship-calculator.html'].calc) : /Win Probability/.test(o['championship-calculator.html'].calc));
        ok(n + ': race hub', n === 'now2026' ? /COMPLETE . 2026/.test(o['race-hub.html'].hub) : /ROUND 1 . 2027/.test(o['race-hub.html'].hub));
        ok(n + ': homepage strip points to Bahrain', /BAHRAIN/.test(o['index.html'].strip));
    }
    ok('now2026: no calls to Jolpica', out.now2026.jolpicaCalls === 0);
    if (bad || process.argv.includes('-v')) console.log(JSON.stringify(out, null, 1));
    console.log(bad ? bad + ' FAILED' : 'ALL PASSED'); await b.close(); process.exit(bad ? 1 : 0);
})();
