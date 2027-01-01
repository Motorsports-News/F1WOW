/* Lights Out: the daily F1 quiz (f1-quiz.html). Five questions, five start lights.
   Questions: data/quiz.json. Track outlines: data/quiz-tracks.json (scripts/build-quiz-tracks.py). Progress stays in this browser. */
(function () {
    const KEY = 'f1wow_quiz', URL_ = 'https://f1wownews.com/f1-quiz.html', NS = 'http://www.w3.org/2000/svg';
    const TEAM = { mercedes: '#27F4D2', red_bull: '#5B8FE0', mclaren: '#FF8700', ferrari: '#FF4B5C' };
    const $ = id => document.getElementById(id);
    const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
    const track = (n, p) => { try { gtag('event', n, p || {}); } catch (e) { /* analytics is optional */ } };
    const h = (tag, cls, ...kids) => { const n = document.createElement(tag); if (cls) n.className = cls; n.append(...kids); return n; };
    const s = (tag, at) => { const n = document.createElementNS(NS, tag); Object.entries(at).forEach(([k, v]) => n.setAttribute(k, v)); return n; };
    const nth = n => n + (['th', 'st', 'nd', 'rd'][n % 100 > 10 && n % 100 < 14 ? 0 : n % 10] || 'th');
    let bank, tracks, day, save, at = 0, locked = false;

    const load = () => {
        const empty = { day: -1, done: [], streak: 0, best: 0, last: -2, log: {} };
        try { const v = JSON.parse(localStorage.getItem(KEY)); return v && Array.isArray(v.done) ? { ...empty, ...v, log: v.log && typeof v.log === 'object' ? v.log : {} } : empty; } catch (e) { return empty; }
    };
    const store = () => { try { localStorage.setItem(KEY, JSON.stringify(save)); } catch (e) { /* private mode */ } };
    const today = () => {
        const d = new Date(), [y, m, a] = bank.start.split('-').map(Number), ask = Number(new URLSearchParams(location.search).get('day'));
        if (ask > 0 && location.hostname !== 'f1wownews.com') return ask - 1;      // ?day=2 previews a day, never on the live site
        return Math.max(0, Math.floor((Date.UTC(d.getFullYear(), d.getMonth(), d.getDate()) - Date.UTC(y, m - 1, a)) / 864e5));
    };
    const questions = () => bank.days[day % bank.days.length];
    /* ---- score history: save.log = { day number: [five scores] } ---- */
    const sum = a => a.reduce((t, x) => t + x, 0);
    const dateOf = n => { const [y, m, a] = bank.start.split('-').map(Number); return new Date(y, m - 1, a + n); };
    const monthKey = d => d.getFullYear() * 12 + d.getMonth();
    const monthName = k => new Date(Math.floor(k / 12), k % 12, 1).toLocaleDateString('en-GB', { month: 'long', year: 'numeric' });
    const played = () => Object.entries(save.log).map(([n, a]) => ({ n: +n, date: dateOf(+n), pts: sum(a) }));
    const points = n => n.toLocaleString('en-US');
    let month = null;

    function drawSeason() {
        const all = played(), now = monthKey(dateOf(day));
        $('loSeason').hidden = !all.length;
        if (!all.length) return;
        month = month === null ? now : month;
        const mine = all.filter(x => monthKey(x.date) === month), pts = l => sum(l.map(x => x.pts)), before = all.find(x => x.n === day - 1);
        const facts = [['Yesterday', before ? points(before.pts) : 'Not played', ''], [monthName(month), points(pts(mine)), mine.length ? `${mine.length} played, average ${Math.round(pts(mine) / mine.length)}` : 'No quiz played'],
            ['All time', points(pts(all)), `${all.length} played, best ${Math.max(...all.map(x => x.pts))}`]];
        $('loFacts').replaceChildren(...facts.map(([k, v, more]) => h('div', '', h('dt', '', k), h('dd', v === 'Not played' ? 'is-text' : '', v), h('dd', 'lo-more2', more))));
        const first = new Date(Math.floor(month / 12), month % 12, 1), days = new Date(Math.floor(month / 12), month % 12 + 1, 0).getDate();
        const cells = Array.from({ length: days }, (_, i) => {
            const hit = mine.find(x => x.date.getDate() === i + 1), li = h('li', hit ? `is-${hit.pts === 500 ? 'perfect' : hit.pts >= 300 ? 'good' : hit.pts > 0 ? 'some' : 'none'}` : '', h('span', '', String(i + 1)), h('b', '', hit ? String(hit.pts) : ''));
            if (month === now && i + 1 === dateOf(day).getDate()) li.classList.add('is-today');
            li.setAttribute('aria-label', `${i + 1} ${monthName(month)}: ${hit ? hit.pts + ' points' : 'not played'}`);
            return li;
        });
        cells[0].style.gridColumnStart = (first.getDay() + 6) % 7 + 1;
        $('loMonth').textContent = monthName(month);
        $('loDays').replaceChildren(...cells);
        $('loPrev').disabled = month <= Math.min(...all.map(x => monthKey(x.date)));
        $('loNextM').disabled = month >= now;
    }

    const total = () => save.done.reduce((t, x) => t + x, 0);
    const grade = p => (p === 100 ? 'perfect' : p >= 50 ? 'good' : p > 0 ? 'some' : 'none');

    function lights(on) {
        document.querySelectorAll('.lo-light').forEach((l, i) => l.classList.toggle('is-on', i < on));
        $('loLights').setAttribute('aria-label', `${on} of 5 lights on`);
        $('loScore').textContent = total();
    }
    function show(id) { ['loIntro', 'loPlay', 'loEnd'].forEach(x => { $(x).hidden = x !== id; }); $('loSeason').hidden = id === 'loPlay' || !Object.keys(save.log).length; }

    /* ---- the picture for each kind of question ---- */
    function drawTrack(name) {
        const t = tracks[name], d = 'M' + t.p.map(p => p.join(' ')).join('L') + 'Z';
        const svg = s('svg', { viewBox: `-40 -40 ${t.w + 80} ${t.h + 80}`, class: 'lo-track', role: 'img', 'aria-label': 'Outline of a Formula 1 circuit' });
        const [a, b] = t.p, len = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, nx = -(b[1] - a[1]) / len * 34, ny = (b[0] - a[0]) / len * 34;
        svg.append(s('path', { d, class: 'lo-road' }), s('path', { d, class: 'lo-line', pathLength: 1 }), s('line', { x1: a[0] - nx, y1: a[1] - ny, x2: a[0] + nx, y2: a[1] + ny, class: 'lo-start' }));
        return svg;
    }
    function drawPodium(rows) {
        const box = h('div', 'lo-podium');
        [1, 0, 2].forEach(i => {
            const [name, grid, team] = rows[i], step = h('div', `lo-step lo-step-${i + 1}`, h('b', '', String(i + 1)), h('span', '', grid === 1 ? 'started on pole' : grid === 'pit' ? 'started in the pit lane' : `started ${nth(grid)}`));
            step.style.setProperty('--c', TEAM[team]);
            box.append(h('div', 'lo-place', h('strong', '', name), step));
        });
        return box;
    }

    function slots(labels, onPick) {
        const box = h('div', 'lo-slots');
        labels.forEach((t, i) => { const b = h('button', 'lo-slot', h('span', 'lo-mark'), h('span', 'lo-name', t)); b.type = 'button'; b.addEventListener('click', () => !locked && onPick(i, b)); box.append(b); });
        return box;
    }
    function finish(points, q, head) {
        locked = true;
        save = { ...save, done: [...save.done, points] };
        if (save.done.length === 5) {
            const streak = save.last === day - 1 ? save.streak + 1 : 1;
            save = { ...save, streak, best: Math.max(save.best, streak), last: day, log: { ...save.log, [day]: save.done } };
            track('quiz_finish', { quiz: day + 1, score: total() });
        }
        store();
        lights(save.done.length);
        const link = h('a', '', q.src[0]); link.href = q.src[1]; link.target = '_blank'; link.rel = 'noopener';
        const next = h('button', 'lo-go', save.done.length === 5 ? 'See my score' : 'Next question'); next.type = 'button';
        next.addEventListener('click', () => (save.done.length === 5 ? end(true) : ask(save.done.length)));
        const title = h('p', `lo-verdict is-${grade(points)}`, points ? `${head} +${points}` : head);
        $('loAnswer').replaceChildren(h('div', '', title, h('p', 'lo-why', q.why), h('p', 'lo-src', 'Source: ', link)), next);
        $('loAnswer').hidden = false;
        next.focus({ preventScroll: true });      // Enter goes straight on
        $('loAnswer').scrollIntoView({ block: 'nearest', behavior: calm ? 'auto' : 'smooth' });
    }
    function single(q, worth) {
        const box = slots(q.options, (i, b) => {
            [...box.children].forEach((c, k) => { c.disabled = true; c.classList.add(k === q.answer ? 'is-right' : k === i ? 'is-wrong' : 'is-off'); });
            const right = i === q.answer;
            finish(right ? worth() : 0, q, right ? 'Correct.' : `It is ${q.options[q.answer]}.`);
        });
        return box;
    }

    const kinds = {
        track: q => [drawTrack(q.track), single(q, () => 100)],
        podium: q => [drawPodium(q.podium), single(q, () => 100)],
        odd: q => [null, single(q, () => 100)],
        who: q => {
            let open = 1;
            const list = h('ol', 'lo-clues'), more = h('button', 'lo-more'), worth = () => 125 - open * 25;
            more.type = 'button';
            const paint = () => {
                list.replaceChildren(...q.clues.slice(0, open).map(c => h('li', '', c)));
                more.hidden = open === q.clues.length;
                more.textContent = `Show another clue (answer worth ${worth() - 25})`;
            };
            more.addEventListener('click', () => { if (!locked) { open++; paint(); } });
            paint();
            const answers = single(q, () => { more.hidden = true; return worth(); });
            answers.addEventListener('click', () => { more.hidden = locked || open === q.clues.length; });
            return [h('div', 'lo-cluebox', list, more), answers];
        },
        order: q => {
            let picks = [];
            const lock = h('button', 'lo-go', 'Lock in this order'); lock.type = 'button'; lock.disabled = true;
            const box = slots(q.items.map(i => i[0]), i => { picks = picks.includes(i) ? picks.filter(p => p !== i) : [...picks, i]; paint(); });
            const paint = () => {
                [...box.children].forEach((b, i) => { const n = picks.indexOf(i); b.classList.toggle('is-picked', n >= 0); b.querySelector('.lo-mark').textContent = n >= 0 ? n + 1 : ''; b.setAttribute('aria-pressed', String(n >= 0)); });
                lock.disabled = picks.length < q.items.length;
            };
            lock.addEventListener('click', () => {
                const hit = picks.filter((p, n) => p === q.order[n]).length;
                [...box.children].forEach((b, i) => {
                    const n = q.order.indexOf(i);
                    b.disabled = true; b.classList.remove('is-picked'); b.classList.add(picks[n] === i ? 'is-right' : 'is-wrong');
                    b.style.order = n; b.querySelector('.lo-mark').textContent = n + 1; b.querySelector('.lo-name').append(h('small', '', q.items[i][1] + (picks[n] === i ? '' : `, you said ${nth(picks.indexOf(i) + 1)}`)));
                });
                lock.hidden = true;
                finish(hit * 25, q, hit === 4 ? 'All four correct.' : `${hit} of 4 in the right place.`);
            });
            paint();
            return [null, h('div', 'lo-orderbox', box, lock)];
        }
    };

    function ask(i) {
        at = i; locked = false;
        const q = questions()[i], [picture, answers] = kinds[q.type](q);
        show('loPlay');
        lights(i);
        $('loQ').textContent = q.q;
        $('loHint').textContent = q.hint || '';
        $('loStage').className = `lo-stage${picture ? ' has-picture' : ''}`;
        $('loStage').replaceChildren(...[picture, answers].filter(Boolean));
        $('loAnswer').hidden = true;
        if (i) $('loQ').focus({ preventScroll: true });
        if (i || $('quiz').getBoundingClientRect().top < 0) $('quiz').scrollIntoView({ block: 'start', behavior: 'auto' });
    }

    function end(fresh) {
        show('loEnd');
        lights(5);
        const t = total();
        setTimeout(() => lights(0), fresh && !calm ? 900 : 0);      // lights out
        $('loTotal').textContent = t;
        $('loLine').textContent = t === 500 ? 'Pole position. Nobody can beat that.' : t >= 375 ? 'Front row. You know your Formula 1.' : t >= 200 ? 'In the points. Tomorrow is a new grid.' : 'A tricky one today. Come back tomorrow.';
        $('loRows').replaceChildren(...questions().map((q, i) => h('li', `is-${grade(save.done[i])}`, h('span', '', q.type === 'order' ? q.order.map(k => q.items[k][0].split(' ').pop()).join(', ') : q.options[q.answer]), h('b', '', String(save.done[i])))));
        drawSeason();
        $('loStreak').textContent = `${save.streak} ${save.streak === 1 ? 'day' : 'days'} in a row. Best: ${save.best}.`;
        $('loShareMsg').textContent = '';
        if (fresh) $('loTotal').focus({ preventScroll: true });
        if (fresh) $('quiz').scrollIntoView({ block: 'start' });
    }
    async function share() {
        const marks = save.done.map(p => ({ perfect: '🟪', good: '🟩', some: '🟨', none: '🟥' })[grade(p)]).join('');
        const mine = played().filter(x => monthKey(x.date) === monthKey(dateOf(day)));
        const sofar = mine.length > 1 ? `\n${dateOf(day).toLocaleDateString('en-GB', { month: 'long' })}: ${points(sum(mine.map(x => x.pts)))} points from ${mine.length} quizzes` : '';
        const text = `F1wow Lights Out #${day + 1}: ${total()}/500\n${marks}${sofar}\nCan you beat me?`;
        track('quiz_share', { quiz: day + 1 });
        try {
            if (navigator.share && matchMedia('(pointer: coarse)').matches) { await navigator.share({ text, url: URL_ }); return; }
            await navigator.clipboard.writeText(`${text}\n${URL_}`);
            $('loShareMsg').textContent = 'Copied. Paste it in any chat.';
        } catch (e) { if (e.name !== 'AbortError') $('loShareMsg').textContent = 'Could not copy on this browser.'; }
    }
    function clock() {
        const n = new Date(), m = Math.ceil((new Date(n.getFullYear(), n.getMonth(), n.getDate() + 1) - n) / 6e4);
        $('loNext').textContent = `Next quiz in ${Math.floor(m / 60)} h ${m % 60} min.`;
    }
    function begin() {
        day = today();
        save = load();
        if (save.day !== day) save = { ...save, day, done: save.log[day] || [], streak: save.last >= day - 1 ? save.streak : 0 };
        month = null;
        drawSeason();
        $('loNo').textContent = `Quiz ${day + 1}`;
        lights(save.done.length);
        if (save.done.length === 5) end(false); else { $('loBegin').textContent = save.done.length ? 'Continue' : 'Start'; show('loIntro'); }
    }

    Promise.all(['data/quiz.json', 'data/quiz-tracks.json'].map(u => fetch(u).then(r => { if (!r.ok) throw new Error(r.status); return r.json(); }))).then(([b, t]) => {
        bank = b; tracks = t;
        $('loArt').replaceChildren(drawTrack('Suzuka'));
        begin(); clock(); setInterval(clock, 3e4);
        $('loBegin').disabled = false;
        $('loBegin').addEventListener('click', () => { if (!save.done.length) track('quiz_start', { quiz: day + 1 }); ask(save.done.length); });
        $('loShare').addEventListener('click', share);
        $('loPrev').addEventListener('click', () => { month--; drawSeason(); });
        $('loNextM').addEventListener('click', () => { month++; drawSeason(); });
        document.addEventListener('visibilitychange', () => { if (!document.hidden && day !== today()) begin(); });
    }).catch(() => { $('loBegin').textContent = 'Could not load. Refresh the page.'; });
})();
