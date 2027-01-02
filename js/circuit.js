// Circuit guide pages: drag through a real pole lap. Data is the JSON block #cgData (scripts/gen-circuit.py).
(function () {
    const $ = id => document.getElementById(id);
    const src = $('cgData');
    if (!src) return;
    const D = JSON.parse(src.textContent), lap = D.lap, end = lap[lap.length - 1];
    const range = $('cgRange'), play = $('cgPlay'), SPEEDUP = 3;
    const mix = (a, b, u) => a + (b - a) * u;
    let shown = 1, raf = 0;

    // Lap state where column `col` (0 = seconds, 1 = share of the lap) reaches `v`
    const state = (col, v) => {
        let i = lap.findIndex(r => r[col] >= v);
        if (i < 0) i = lap.length - 1;
        if (i === 0) i = 1;
        const a = lap[i - 1], b = lap[i], u = Math.max(0, Math.min(1, (v - a[col]) / ((b[col] - a[col]) || 1)));
        const near = u < 0.5 ? a : b;
        return { t: mix(a[0], b[0], u), f: mix(a[1], b[1], u), x: mix(a[2], b[2], u), y: mix(a[3], b[3], u), v: mix(a[4], b[4], u), thr: mix(a[5], b[5], u), brk: near[6], gear: near[7] };
    };
    // nearest corner, if the car is close to one
    const corner = f => D.corners.map(c => ({ n: c.n, d: Math.min(Math.abs(c.at - f), Math.abs(c.f - f)) })).filter(c => c.d < 0.013).sort((a, b) => a.d - b.d)[0];
    const clock = t => Math.floor(t / 60) + ':' + (t % 60).toFixed(3).padStart(6, '0');

    const label = n => {
        if (n === shown) return;
        shown = n;
        const c = D.corners.find(x => x.n === n), el = $('cgTurn');
        el.textContent = '';
        const b = document.createElement('b'), s = document.createElement('span');
        b.textContent = c ? 'Turn ' + c.n : 'On the straight';
        s.textContent = c ? c.note || 'A ' + c.side + '-hander.' : '';
        el.append(b, ' ', s);
        document.querySelectorAll('.cg-c').forEach(x => x.classList.toggle('is-on', +x.dataset.c === n));
    };
    const draw = (s, n) => {
        $('cgDot').setAttribute('cx', s.x.toFixed(1));
        $('cgDot').setAttribute('cy', s.y.toFixed(1));
        $('cgCur').style.left = (s.f * 100).toFixed(2) + '%';
        $('cgSpeed').textContent = Math.round(s.v);
        $('cgGear').textContent = s.gear;
        $('cgTime').textContent = clock(s.t);
        $('cgThr').style.transform = 'scaleX(' + (s.thr / 100).toFixed(2) + ')';
        $('cgBrk').style.transform = 'scaleX(' + s.brk + ')';
        range.value = Math.round(s.f * 1000);
        const c = n ? { n } : corner(s.f);
        label(c ? c.n : 0);
        range.setAttribute('aria-valuetext', (c ? 'Turn ' + c.n + ', ' : '') + Math.round(s.v) + ' kilometres per hour');
    };
    const stop = () => { cancelAnimationFrame(raf); raf = 0; play.textContent = 'Play the lap'; };
    const go = n => { stop(); draw(state(1, D.corners.find(c => c.n === n).at), n); };

    range.addEventListener('input', () => { stop(); draw(state(1, range.value / 1000)); });
    document.querySelectorAll('.cg-c').forEach(b => b.addEventListener('click', () => go(+b.dataset.c)));
    document.querySelectorAll('.cg-show').forEach(b => b.addEventListener('click', () => {
        go(+b.dataset.c);
        const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
        document.querySelector('.cg-map').scrollIntoView({ behavior: calm ? 'auto' : 'smooth', block: 'center' });
    }));
    play.hidden = false;
    play.addEventListener('click', () => {
        if (raf) return stop();
        let from = state(1, range.value / 1000).t;
        if (from > end[0] - 0.5) from = 0;
        let t0 = null;
        $('cgTurn').setAttribute('aria-live', 'off');
        play.textContent = 'Pause';
        const step = now => {
            if (t0 === null) t0 = now;
            const t = from + (now - t0) / 1000 * SPEEDUP;
            draw(state(0, Math.min(t, end[0])));
            if (t >= end[0]) { stop(); return; }
            raf = requestAnimationFrame(step);
        };
        raf = requestAnimationFrame(step);
    });
    document.querySelector('.cg-c[data-c="1"]').classList.add('is-on');

    // Session times on the visitor's own clock, with their usual 12 or 24 hour style. Each day is converted on its own (US clocks change on race day).
    const h12 = new Intl.DateTimeFormat(undefined, { hour: 'numeric' }).resolvedOptions().hour12;
    const hhmm = (d, timeZone) => d.toLocaleTimeString(h12 ? 'en-US' : 'en-GB', { hour: h12 ? 'numeric' : '2-digit', minute: '2-digit', timeZone });
    document.querySelectorAll('.cg-you').forEach(el => {
        if (el.dataset.utc) {
            const d = new Date(el.dataset.utc), day = document.createElement('span'), time = document.createElement('b');
            const p = type => d.toLocaleDateString('en-GB', { [type]: type === 'day' ? 'numeric' : 'short' });
            day.textContent = p('weekday') + ' ' + p('day') + ' ' + p('month');
            time.textContent = hhmm(d);
            el.nextElementSibling.querySelector('b').textContent = hhmm(d, D.zone);
            el.append(day, ' ', time);
        }
        el.hidden = false;
    });
    const zone = Intl.DateTimeFormat().resolvedOptions().timeZone;
    const part = new Intl.DateTimeFormat('en', { timeZoneName: 'longGeneric' }).formatToParts(new Date('2027-03-14T15:00Z')).find(x => x.type === 'timeZoneName');
    $('cgZone').textContent = 'Your time is set from this device: ' + (part ? part.value : zone) + '.';
    $('cgZone').hidden = false;
})();
