// compare.js — driver head-to-head tool (compare.html). Data: data/compare-<season>.json, built by
// scripts/build-compare-data.py. URL state: ?a=<driverId>&b=<driverId>&r=<all|last5|break> (shareable).
(function () {
    'use strict';
    const app = document.getElementById('cmpApp');
    const selA = document.getElementById('pickA');
    const selB = document.getElementById('pickB');
    const quick = document.getElementById('quickPicks');
    if (!app || !selA || !selB) return;

    const esc = s => String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);
    const fmt = n => (Math.round(n * 10) / 10).toString();
    const STATUS = { R: 'DNF', D: 'DSQ', W: 'DNS', N: 'NC', E: 'EX', F: 'DNQ' };
    const RANGES = {
        all: { label: 'Whole season', lede: 'this season' },
        last5: { label: 'Last 5 races', lede: 'the last five races' },
        brk: { label: 'Since the summer break', lede: 'the races since the summer break' }
    };
    let D = null, list = [], range = 'all', reason = '';
    let cur = null;           // { a, b, ca, cb, chart } for the rendered pair

    function lighten(hex, k) {
        const n = parseInt(hex.slice(1), 16);
        const ch = s => Math.round(((n >> s) & 255) + (255 - ((n >> s) & 255)) * k);
        return '#' + [16, 8, 0].map(s => ch(s).toString(16).padStart(2, '0')).join('');
    }

    // Round indices (into D.rounds) inside the selected range.
    function rangeIdx() {
        const raced = D.rounds.map((r, i) => r.raced ? i : -1).filter(i => i >= 0);
        if (range === 'last5') return new Set(raced.slice(-5));
        if (range === 'brk' && hasBreak()) return new Set(raced.filter(i => D.rounds[i].round >= D.breakRound));
        return new Set(D.rounds.map((r, i) => i));
    }

    function stats(d, other, idx) {
        let qW = 0, rW = 0, both = 0, pts = 0;
        const fin = [], qs = [];
        let dnf = 0, poles = 0;
        d.rounds.forEach((x, i) => {
            if (!idx.has(i) || !x) return;
            if (x.pole) poles++;          // official pole (grid-penalty cases credited to the P1 starter)
            const y = other.rounds[i];
            const raced = D.rounds[i].raced;
            if (x.q) qs.push(x.q);
            if (y && x.q && y.q && x.q < y.q) qW++;
            if (!raced) return;
            pts += x.p;
            if (x.f) fin.push(x.f);
            if (x.st && x.st !== 'W') dnf++;   // retirements: DNS is not a retirement
            if (y) { both++; if ((x.f || y.f) && (x.f || 99) < (y.f || 99)) rW++; }
        });
        return {
            qW, rW, both, dnf,
            pts: range === 'all' ? d.pts : pts,      // whole season: the official total
            wins: fin.filter(p => p === 1).length,
            pods: fin.filter(p => p <= 3).length,
            poles,
            top10: fin.filter(p => p <= 10).length,
            best: fin.length ? Math.min(...fin) : null,
            avgQ: qs.length ? qs.reduce((s, v) => s + v, 0) / qs.length : null
        };
    }

    // ---------------------------------------------------------------- tally (animated in place)
    const ROWS = [
        ['qW', 'Qualifying<br>head-to-head', 'more'], ['rW', 'Race<br>head-to-head', 'more'],
        ['pts', 'Points', 'more', fmt], ['wins', 'Wins', 'more'], ['pods', 'Podiums', 'more'],
        ['poles', 'Poles', 'more'], ['top10', 'Points finishes', 'more'],
        ['best', 'Best finish', 'pos', v => 'P' + v], ['avgQ', 'Average<br>qualifying', 'pos', v => v.toFixed(1)],
        ['dnf', 'Retirements', 'fewer']
    ];
    function tallyShell() {
        return '<div class="tally">' + ROWS.map(([k, label]) => `<div class="t-row" data-k="${k}">
            <div class="t-side a" style="--c:var(--ca)"><span class="t-val"></span><span class="t-bar"><i></i></span></div>
            <div class="t-label">${label}</div>
            <div class="t-side b" style="--c:var(--cb)"><span class="t-bar"><i></i></span><span class="t-val"></span></div>
        </div>`).join('') + '</div>';
    }
    function fillTally(sa, sb) {
        ROWS.forEach(([k, , mode, show]) => {
            const row = app.querySelector(`.t-row[data-k="${k}"]`);
            const a = sa[k] ?? null, b = sb[k] ?? null;
            let wa, wb, winA, winB;
            if (mode === 'pos') {
                wa = a ? (23 - a) / 22 : 0; wb = b ? (23 - b) / 22 : 0;
                winA = a !== null && (b === null || a < b); winB = b !== null && (a === null || b < a);
            } else {
                const m = Math.max(a || 0, b || 0) || 1;
                wa = (a || 0) / m; wb = (b || 0) / m;
                winA = mode === 'more' ? a > b : a < b; winB = mode === 'more' ? b > a : b < a;
            }
            const txt = v => v === null ? '–' : String(show ? show(v) : v);
            const [sideA, sideB] = row.querySelectorAll('.t-side');
            sideA.classList.toggle('win', !!winA); sideB.classList.toggle('win', !!winB);
            sideA.querySelector('.t-val').textContent = txt(a);
            sideB.querySelector('.t-val').textContent = txt(b);
            sideA.querySelector('i').style.setProperty('--w', wa.toFixed(3));
            sideB.querySelector('i').style.setProperty('--w', wb.toFixed(3));
        });
    }

    // ---------------------------------------------------------------- progression chart + scrubber
    function chart(a, b, ca, cb) {
        const idx = D.rounds.map((r, i) => r.raced ? i : -1).filter(i => i >= 0);
        const cum = d => { let t = 0; return idx.map(i => { const x = d.rounds[i]; t += x ? x.p : 0; return t; }); };
        const sa = cum(a), sb = cum(b), n = idx.length;
        const ymax = Math.max(50, Math.ceil(Math.max(sa[n - 1], sb[n - 1]) / 50) * 50);
        // Draw at the real width (up to 720) so labels stay readable on phones.
        const W = Math.round(Math.max(320, Math.min(720, app.clientWidth || 720)));
        const narrow = W < 520;
        const H = narrow ? 240 : 280, L = narrow ? 34 : 40, R = narrow ? 84 : 120, T = 14, B = 30;
        const x = i => L + (W - L - R) * (n > 1 ? i / (n - 1) : 0);
        const y = v => T + (H - T - B) * (1 - v / ymax);
        const step = ymax <= 100 ? 25 : ymax <= 250 ? 50 : 100;
        let grid = '';
        for (let v = 0; v <= ymax; v += step) grid += `<line x1="${L}" x2="${W - R}" y1="${y(v).toFixed(1)}" y2="${y(v).toFixed(1)}"/><text x="${L - 8}" y="${(y(v) + 4).toFixed(1)}" text-anchor="end">${v}</text>`;
        let xl = '';
        idx.forEach((ri, i) => { if (i % (narrow ? 7 : 5) === 0 || i === n - 1) xl += `<text x="${x(i).toFixed(1)}" y="${H - 8}" text-anchor="middle">R${D.rounds[ri].round}</text>`; });
        const line = (s, c, dash) => `<polyline points="${s.map((v, i) => x(i).toFixed(1) + ',' + y(v).toFixed(1)).join(' ')}" fill="none" stroke="${c}" stroke-width="3" stroke-linejoin="round"${dash ? ' stroke-dasharray="7 5"' : ''}/>`;
        const ya = y(sa[n - 1]), yb = y(sb[n - 1]);
        const gap = Math.abs(ya - yb) < 16 ? (ya <= yb ? [-8, 10] : [10, -8]) : [4, 4];
        const same = a.colour === b.colour;
        cur.chart = { idx, sa, sb, x, y, W, H, L, R, T, B, n };
        return `<figure class="cmp-chart" id="cmpChart" tabindex="0" aria-label="Points progression. Use left and right arrow keys to step through the rounds.">
            <svg viewBox="0 0 ${W} ${H}" role="img" aria-label="${esc(a.family)} ${fmt(sa[n - 1])} points and ${esc(b.family)} ${fmt(sb[n - 1])} points, cumulative through round ${D.rounds[idx[n - 1]].round}">
                <rect class="range-band" x="0" y="${T}" width="0" height="${H - T - B}"/>
                <g class="grid">${grid}</g>${xl}${line(sb, cb, same)}${line(sa, ca, false)}
                <text class="end" x="${x(n - 1) + 10}" y="${(ya + gap[0]).toFixed(1)}" fill="${ca}">${esc(a.family)} ${fmt(sa[n - 1])}</text>
                <text class="end" x="${x(n - 1) + 10}" y="${(yb + gap[1]).toFixed(1)}" fill="${cb}">${esc(b.family)} ${fmt(sb[n - 1])}</text>
                <g class="scrub" opacity="0"><line class="scrub-line" x1="0" x2="0" y1="${T}" y2="${H - B}"/>
                    <circle class="dot-b" r="5" fill="${cb}"/><circle class="dot-a" r="5" fill="${ca}"/></g>
                <rect class="hit" x="0" y="0" width="${W}" height="${H}" fill="transparent"/>
            </svg>
            <div class="scrub-tip" hidden></div>
        </figure>
        <div class="cmp-legend"><span><i style="--c:${ca}"></i>${esc(a.given)} ${esc(a.family)}</span><span><i class="${same ? 'dash' : ''}" style="--c:${cb}"></i>${esc(b.given)} ${esc(b.family)}</span><span class="cmp-hint">Hover or drag across the graph, or tap a race below</span></div>`;
    }

    function result(x, raced) {
        if (!x) return 'did not race';
        if (!raced) return x.q ? 'qualified P' + x.q : '–';
        return finishText(x);
    }

    function finishText(x) {
        if (x.st) return (STATUS[x.st] || x.st) + (x.f ? ' (P' + x.f + ')' : '');
        return x.f ? 'P' + x.f : 'DNF';
    }

    let scrubAt = null;
    function scrub(i) {
        const C = cur && cur.chart; if (!C) return;
        const fig = document.getElementById('cmpChart'); if (!fig) return;
        const g = fig.querySelector('.scrub'), tip = fig.querySelector('.scrub-tip');
        app.querySelectorAll('.rbr tbody tr.is-focus').forEach(r => r.classList.remove('is-focus'));
        if (i === null) { g.setAttribute('opacity', '0'); tip.hidden = true; scrubAt = null; return; }
        i = Math.max(0, Math.min(C.n - 1, i)); scrubAt = i;
        const ri = C.idx[i], rd = D.rounds[ri];
        const px = C.x(i);
        g.setAttribute('opacity', '1');
        g.querySelector('.scrub-line').setAttribute('x1', px); g.querySelector('.scrub-line').setAttribute('x2', px);
        const da = g.querySelector('.dot-a'), db = g.querySelector('.dot-b');
        da.setAttribute('cx', px); da.setAttribute('cy', C.y(C.sa[i]));
        db.setAttribute('cx', px); db.setAttribute('cy', C.y(C.sb[i]));
        const xa = cur.a.rounds[ri], xb = cur.b.rounds[ri];
        tip.innerHTML = `<b>R${rd.round} ${esc(rd.name)}</b>
            <span style="--c:${cur.ca}"><i></i>${esc(cur.a.code)} ${result(xa, true)}<em>${fmt(C.sa[i])} pts</em></span>
            <span style="--c:${cur.cb}"><i></i>${esc(cur.b.code)} ${result(xb, true)}<em>${fmt(C.sb[i])} pts</em></span>`;
        tip.hidden = false;
        const w = fig.clientWidth, scale = w / C.W, tw = tip.offsetWidth;
        const left = Math.min(Math.max(px * scale - tw / 2, 0), w - tw);
        tip.style.transform = `translateX(${left.toFixed(0)}px)`;
        const tr = app.querySelector(`.rbr tbody tr[data-i="${ri}"]`);
        if (tr) tr.classList.add('is-focus');
    }

    function wireChart() {
        const C = cur.chart, fig = document.getElementById('cmpChart');
        const svg = fig.querySelector('svg'), hit = fig.querySelector('.hit');
        const toIndex = ev => {
            const r = svg.getBoundingClientRect();
            const vx = (ev.clientX - r.left) * (C.W / r.width);
            return Math.round((vx - C.L) / ((C.W - C.L - C.R) / Math.max(1, C.n - 1)));
        };
        hit.addEventListener('pointermove', ev => scrub(toIndex(ev)));
        hit.addEventListener('pointerdown', ev => { hit.setPointerCapture(ev.pointerId); scrub(toIndex(ev)); });
        hit.addEventListener('pointerleave', ev => { if (ev.pointerType === 'mouse') scrub(null); });
        fig.addEventListener('keydown', ev => {
            if (ev.key === 'ArrowRight' || ev.key === 'ArrowLeft') {
                ev.preventDefault();
                scrub(scrubAt === null ? (ev.key === 'ArrowRight' ? 0 : C.n - 1) : scrubAt + (ev.key === 'ArrowRight' ? 1 : -1));
            } else if (ev.key === 'Escape') scrub(null);
        });
        fig.addEventListener('blur', () => scrub(null));
        app.querySelectorAll('.rbr tbody tr[data-i]').forEach(tr => {
            tr.addEventListener('click', () => {
                const i = C.idx.indexOf(+tr.dataset.i);
                if (i < 0) return;
                scrub(i);
                fig.scrollIntoView({ behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth', block: 'center' });
            });
        });
    }

    // ---------------------------------------------------------------- race table
    function raceTable(a, b) {
        const cell = (x, y, raced) => {
            if (!x || !raced) return '<td class="na">&ndash;</td>';
            const ahead = y && (x.f || y.f) && (x.f || 99) < (y.f || 99);
            return `<td class="${ahead ? 'ahead' : ''}">${esc(result(x, raced))}</td>`;
        };
        const qcell = (x, y) => {
            if (!x || !x.q) return '<td class="na">&ndash;</td>';
            return `<td class="${y && y.q && x.q < y.q ? 'ahead' : ''}">${x.q}</td>`;
        };
        const rows = D.rounds.map((r, i) => {
            const x = a.rounds[i], y = b.rounds[i];
            return `<tr data-i="${i}"${r.raced ? ' tabindex="0"' : ''}><td class="r"><small>${r.round}</small>${esc(r.name)}</td>
                ${qcell(x, y).replace('<td', '<td style="--c:var(--ca)"')}${cell(x, y, r.raced).replace('<td', '<td style="--c:var(--ca)"')}
                ${qcell(y, x).replace('<td', '<td style="--c:var(--cb)"')}${cell(y, x, r.raced).replace('<td', '<td style="--c:var(--cb)"')}</tr>`;
        }).join('');
        return `<div class="table-wrap"><table class="rbr">
            <thead><tr><th scope="col" style="text-align:left">Round</th>
                <th scope="col" class="ca">${esc(a.code)} quali</th><th scope="col" class="ca">${esc(a.code)} race</th>
                <th scope="col" class="cb">${esc(b.code)} quali</th><th scope="col" class="cb">${esc(b.code)} race</th></tr></thead>
            <tbody>${rows}</tbody></table></div>
            <p class="cmp-note">Highlighted: who finished ahead in that session. &ndash; means the driver did not take part. Tap a race to see it on the graph. A retirement is any race not finished at the flag, including those where the driver was still classified, such as &ldquo;DNF (P16)&rdquo;; races a driver did not start are not counted as retirements.</p>`;
    }

    function career(a, b) {
        const items = [['Starts', 'starts', true], ['Wins', 'wins', true], ['Podiums', 'podiums', true], ['Poles', 'poles', true], ['Titles', 'titles', true], ['Debut', 'debut', false]];
        return '<dl class="career">' + items.map(([lab, k, hb]) => {
            const va = a.career[k], vb = b.career[k];
            const wa = hb ? va > vb : va < vb, wb = hb ? vb > va : vb < va;
            return `<div><dt>${lab}</dt><dd>${wa ? '<b>' + va + '</b>' : va}<span>&middot;</span>${wb ? '<b>' + vb + '</b>' : vb}</dd></div>`;
        }).join('') + '</dl>';
    }

    function head(d, side, c) {
        const name = d.page ? `<a href="driver-${esc(d.id)}.html">${esc(d.given)} ${esc(d.family)}</a>` : `${esc(d.given)} ${esc(d.family)}`;
        return `<div class="cmp-head ${side}" style="--c:${c}">
            <span class="cmp-num">${esc(d.num)}</span>
            <span class="cmp-name">${name}</span>
            <span class="cmp-sub">${esc(d.team)} &middot; ${esc(d.nat)}</span>
            <span class="cmp-sub"><b>${d.pos ? 'P' + d.pos : '&ndash;'}</b> in ${D.season} &middot; <b>${fmt(d.pts)}</b> points</span>
        </div>`;
    }

    // The summer-break filter appears once a race after the break has been run.
    function hasBreak() { return D.rounds.some(r => r.raced && r.round >= D.breakRound); }

    function rangeBar() {
        return `<div class="cmp-range" role="radiogroup" aria-label="Compare over">` +
            Object.entries(RANGES).filter(([k]) => k !== 'brk' || hasBreak()).map(([k, v]) => `<button type="button" role="radio" data-r="${k}" aria-checked="${k === range}">${v.label}</button>`).join('') +
            `</div>`;
    }

    // Everything that depends on the range: lede, tally, table dimming, chart band, URL.
    function applyRange() {
        const { a, b } = cur;
        const idx = rangeIdx();
        const sa = stats(a, b, idx), sb = stats(b, a, idx);
        const lead = (p, q) => p > q ? 'leads' : p < q ? 'trails' : 'is level';
        const bits = [];
        if (sa.both) bits.push(`${esc(a.family)} ${lead(sa.qW, sb.qW)} ${sa.qW}&ndash;${sb.qW} in qualifying and ${lead(sa.rW, sb.rW)} ${sa.rW}&ndash;${sb.rW} in races`);
        const gapPts = Math.abs(sa.pts - sb.pts);
        bits.push(gapPts ? `${esc(sa.pts >= sb.pts ? a.family : b.family)} has ${fmt(gapPts)} more points` : 'they are level on points');
        app.querySelector('.cmp-lede-h2h').innerHTML = `${a.team === b.team ? 'Team-mates in the same car. ' : ''}Across ${RANGES[range].lede} (${sa.both} race${sa.both === 1 ? '' : 's'} both started), ${bits.join(', and ')}.`;
        fillTally(sa, sb);
        app.querySelectorAll('.cmp-range button').forEach(btn => btn.setAttribute('aria-checked', String(btn.dataset.r === range)));
        app.querySelectorAll('.rbr tbody tr').forEach(tr => tr.classList.toggle('is-out', !idx.has(+tr.dataset.i)));
        const C = cur.chart, band = app.querySelector('.range-band');
        const inChart = C.idx.map((ri, i) => idx.has(ri) ? i : -1).filter(i => i >= 0);
        if (range === 'all' || !inChart.length) band.setAttribute('width', 0);
        else {
            const half = (C.x(1) - C.x(0)) / 2;
            const x0 = C.x(inChart[0]) - half, x1 = C.x(inChart[inChart.length - 1]) + half;
            band.setAttribute('x', x0.toFixed(1)); band.setAttribute('width', (x1 - x0).toFixed(1));
        }
        syncUrl();
    }

    function syncUrl() {
        const url = new URL(location.href);
        url.searchParams.set('a', cur.a.id); url.searchParams.set('b', cur.b.id);
        if (range === 'all') url.searchParams.delete('r'); else url.searchParams.set('r', range);
        history.replaceState(null, '', url);
        return url;
    }

    function render() {
        const a = D.drivers[selA.value], b = D.drivers[selB.value];
        if (!a || !b) return;
        const ca = a.colour, cb = a.colour === b.colour ? lighten(b.colour, 0.45) : b.colour;
        cur = { a, b, ca, cb, chart: null };
        selA.style.setProperty('--c', ca); selB.style.setProperty('--c', cb);
        app.style.setProperty('--ca', ca); app.style.setProperty('--cb', cb);
        app.innerHTML = `
            <div class="cmp-heads">${head(a, 'a', ca)}${head(b, 'b', cb)}</div>
            <div class="cmp-h2h-head"><h2>${D.season} head-to-head</h2>${rangeBar()}</div>
            <p class="cmp-lede cmp-lede-h2h"></p>
            ${tallyShell()}
            <h2>How their seasons unfolded</h2>
            <p class="cmp-lede">Points after every round, including sprints.</p>
            ${chart(a, b, ca, cb)}
            <h2>Race by race</h2>
            ${raceTable(a, b)}
            <h2>Career</h2>
            <p class="cmp-lede">All-time Formula 1 records. Poles are counted from 2003, when today's qualifying format began.</p>
            ${career(a, b)}
            <div class="cmp-share"><button type="button" id="cmpCopy">Copy link to this comparison</button><span id="cmpCopied" aria-live="polite"></span></div>
            <p class="cmp-note">Updated after round ${D.lastRound} of ${D.season}. Data: official results via the Jolpica F1 API.</p>`;
        app.classList.add('no-anim');            // first paint of a new pair: no bar animation
        applyRange();
        requestAnimationFrame(() => requestAnimationFrame(() => app.classList.remove('no-anim')));
        wireChart();
        app.querySelectorAll('.cmp-range button').forEach(btn => btn.addEventListener('click', () => { range = btn.dataset.r; applyRange(); }));
        app.querySelector('.cmp-range').addEventListener('keydown', ev => {
            if (ev.key !== 'ArrowRight' && ev.key !== 'ArrowLeft') return;
            const keys = Object.keys(RANGES).filter(k => k !== 'brk' || hasBreak()), i = keys.indexOf(range);
            range = keys[(i + (ev.key === 'ArrowRight' ? 1 : keys.length - 1)) % keys.length];
            applyRange();
            app.querySelector(`.cmp-range button[data-r="${range}"]`).focus();
        });
        document.title = `${a.family} vs ${b.family}: ${D.season} Head-to-Head - F1wow News`;
        quick.querySelectorAll('button[data-a]').forEach(btn => btn.setAttribute('aria-pressed', String(btn.dataset.a === a.id && btn.dataset.b === b.id)));
        document.getElementById('cmpReason').textContent = reason;
        document.getElementById('cmpCopy').onclick = () => {
            const url = syncUrl();
            navigator.clipboard.writeText(url.toString()).then(() => { document.getElementById('cmpCopied').textContent = 'Link copied'; },
                () => { document.getElementById('cmpCopied').textContent = url.toString(); });
            if (typeof gtag === 'function') gtag('event', 'compare_share', { pair: a.id + '_' + b.id, range });
        };
    }

    // ---------------------------------------------------------------- surprise pairs (from the data)
    function interestingPairs() {
        const out = [], seen = new Set();
        const add = (x, y, why) => { const k = [x.id, y.id].sort().join('|'); if (!seen.has(k)) { seen.add(k); out.push([x, y, why]); } };
        const byPos = list.filter(d => d.pos).sort((p, q) => p.pos - q.pos);
        byPos.forEach((d, i) => {
            const e = byPos[i + 1];
            if (e && d.pts - e.pts <= 20) add(d, e, `P${d.pos} and P${e.pos} in the championship, ${fmt(d.pts - e.pts)} point${d.pts - e.pts === 1 ? '' : 's'} apart`);
        });
        const all = rangeIdxAll();
        list.forEach(d => list.forEach(e => {
            if (d.id >= e.id) return;
            const shared = all.filter(i => d.rounds[i] && e.rounds[i] && d.rounds[i].team === e.rounds[i].team);
            if (!shared.length) return;
            if (d.team !== e.team) add(d, e, `Shared a ${d.rounds[shared[0]].team} garage for ${shared.length} race${shared.length === 1 ? '' : 's'} this season`);
            else {
                const sa = stats(d, e, new Set(all)), sb = stats(e, d, new Set(all));
                if (Math.abs(sa.qW - sb.qW) <= 3) add(d, e, `Team-mates split ${sa.qW}&ndash;${sb.qW} in qualifying`);
            }
        }));
        return out;
    }
    function rangeIdxAll() { return D.rounds.map((r, i) => i); }

    function setPair(aId, bId, why) {
        selA.value = aId; selB.value = bId; reason = why || ''; render();
    }

    function init(data) {
        D = data;
        list = Object.values(D.drivers).sort((x, y) => (x.pos || 99) - (y.pos || 99));
        const byTeam = {};
        list.forEach(d => { (byTeam[d.team] = byTeam[d.team] || []).push(d); });
        const opts = Object.entries(byTeam).map(([team, ds]) =>
            `<optgroup label="${esc(team)}">` + ds.map(d => `<option value="${esc(d.id)}">${esc(d.given)} ${esc(d.family)}</option>`).join('') + '</optgroup>').join('');
        selA.innerHTML = opts; selB.innerHTML = opts;
        Object.entries(byTeam).forEach(([, ds]) => {
            if (ds.length !== 2) return;
            const btn = document.createElement('button');
            btn.type = 'button'; btn.dataset.a = ds[0].id; btn.dataset.b = ds[1].id;
            btn.textContent = `${ds[0].family} v ${ds[1].family}`;
            btn.onclick = () => setPair(ds[0].id, ds[1].id, '');
            quick.appendChild(btn);
        });
        const pairs = interestingPairs();
        document.getElementById('cmpSwap').onclick = () => setPair(selB.value, selA.value, reason);
        document.getElementById('cmpSurprise').onclick = () => {
            const options = pairs.filter(([x, y]) => !((x.id === selA.value && y.id === selB.value) || (x.id === selB.value && y.id === selA.value)));
            const [x, y, why] = options[Math.floor(Math.random() * options.length)];
            setPair(x.id, y.id, why);
            if (typeof gtag === 'function') gtag('event', 'compare_surprise', { pair: x.id + '_' + y.id });
        };
        const q = new URLSearchParams(location.search);
        const pa = q.get('a'), pb = q.get('b');
        range = RANGES[q.get('r')] && (q.get('r') !== 'brk' || hasBreak()) ? q.get('r') : 'all';
        const first = Object.values(byTeam).find(ds => ds.length === 2) || list;
        selA.value = D.drivers[pa] ? pa : first[0].id;
        selB.value = D.drivers[pb] && pb !== selA.value ? pb : (first[1] || list[1]).id;
        selA.onchange = () => { if (selA.value === selB.value) selB.value = list.find(d => d.id !== selA.value).id; reason = ''; render(); };
        selB.onchange = () => { if (selA.value === selB.value) selA.value = list.find(d => d.id !== selB.value).id; reason = ''; render(); };
        render();
        let lastW = app.clientWidth, t = null;
        window.addEventListener('resize', () => {
            clearTimeout(t);
            t = setTimeout(() => { if (Math.abs(app.clientWidth - lastW) > 40) { lastW = app.clientWidth; render(); } }, 200);
        });
    }

    // Newest season first; last season's file until this season's first one is published.
    const ver = '.json?v=' + (document.querySelector('script[src*="compare.js"]')?.src.split('v=')[1] || '');
    const load = y => fetch('data/compare-' + y + ver).then(r => { if (!r.ok) throw new Error(r.status); return r.json(); });
    resultsSeason().then(y => load(y).catch(() => load(y - 1)))
        .then(init)
        .catch(() => { app.innerHTML = '<p class="cmp-lede">The comparison data could not be loaded. Please refresh the page.</p>'; });
})();
