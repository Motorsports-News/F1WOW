/* Interactive calendar: tabs (2027 schedule | 2026 results), sprint filter, next-race banner, .ics downloads.
   Markup is static (gen-calendar-page.py); this only adds behaviour, so the page reads fine without JS. */
(function () {
    'use strict';
    var root = document.getElementById('calendar');
    if (!root) return;

    // ---- tabs (also #2026 / #2027 in the URL) ----
    var tabs = [].slice.call(root.querySelectorAll('.cal-tab'));
    function show(year, push) {
        tabs.forEach(function (t) {
            var on = t.dataset.tab === year;
            t.setAttribute('aria-selected', on ? 'true' : 'false');
            t.tabIndex = on ? 0 : -1;
            document.getElementById(t.getAttribute('aria-controls')).hidden = !on;
        });
        if (push && history.replaceState) history.replaceState(null, '', '#' + year);
    }
    tabs.forEach(function (t, i) {
        t.addEventListener('click', function () { show(t.dataset.tab, true); });
        t.addEventListener('keydown', function (e) {
            var j = e.key === 'ArrowRight' ? i + 1 : e.key === 'ArrowLeft' ? i - 1 : -1;
            if (j < 0 || j >= tabs.length) return;
            e.preventDefault(); tabs[j].focus(); show(tabs[j].dataset.tab, true);
        });
    });
    show(/2026/.test(location.hash) ? '2026' : '2027', false);

    // ---- 2027 items ----
    var items = [].slice.call(document.querySelectorAll('#panel27 .cal-item'));
    var countEl = document.getElementById('calCount');
    var utc = function (iso) { return Date.parse(iso + 'T00:00:00Z'); };
    var MON = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];

    // next race: first race whose weekend has not finished yet
    var now = Date.now();
    var next = items.filter(function (x) { return utc(x.dataset.race) + 86400000 > now; })[0];
    if (next) {
        next.classList.add('is-next');
        var days = Math.max(0, Math.ceil((utc(next.dataset.start) - now) / 86400000));
        var started = utc(next.dataset.start) <= now;
        document.getElementById('calNextName').textContent = next.dataset.name;
        document.getElementById('calNextDates').textContent = next.dataset.dates;
        document.getElementById('calNextDays').textContent = started ? 'Now' : days;
        document.querySelector('#calNext .cal-next-count span').textContent = started ? 'race weekend' : (days === 1 ? 'day to go' : 'days to go');
        document.getElementById('calNext').hidden = false;
    }

    // ---- sprint filter ----
    var btns = [].slice.call(document.querySelectorAll('.cal-fbtn'));
    function filter(kind) {
        var n = 0;
        items.forEach(function (x) {
            var on = kind === 'all' || x.dataset.sprint === '1';
            x.parentNode.hidden = !on;
            if (on) n++;
        });
        [].forEach.call(document.querySelectorAll('#panel27 .cal-month'), function (m) {   // hide month headings with no visible race
            m.hidden = ![].some.call(m.querySelectorAll('li'), function (li) { return !li.hidden; });
        });
        btns.forEach(function (b) { b.setAttribute('aria-pressed', b.dataset.filter === kind ? 'true' : 'false'); });
        countEl.textContent = kind === 'all' ? 'Showing all ' + n + ' rounds. Tap a race for circuit details.' : 'Showing ' + n + ' of ' + items.length + ' rounds with a Sprint.';
    }
    btns.forEach(function (b) { b.addEventListener('click', function () { filter(b.dataset.filter); }); });
    filter('all');

    // ---- .ics (all-day event over the race weekend; session times are not published yet) ----
    function ymd(iso, plusDays) {
        var d = new Date(utc(iso) + (plusDays || 0) * 86400000);
        return d.getUTCFullYear() + ('0' + (d.getUTCMonth() + 1)).slice(-2) + ('0' + d.getUTCDate()).slice(-2);
    }
    function esc(t) { return String(t).replace(/([,;\\])/g, '\\$1'); }
    function vevent(x) {
        var stamp = new Date().toISOString().replace(/[-:]/g, '').replace(/\.\d+/, '');
        return ['BEGIN:VEVENT', 'UID:f1wow-2027-' + x.dataset.race + '@f1wownews.com', 'DTSTAMP:' + stamp,
            'DTSTART;VALUE=DATE:' + ymd(x.dataset.start), 'DTEND;VALUE=DATE:' + ymd(x.dataset.race, 1),
            'SUMMARY:' + esc('F1: ' + x.dataset.name + (x.dataset.sprint === '1' ? ' (Sprint weekend)' : '')),
            'LOCATION:' + esc(x.dataset.place), 'DESCRIPTION:' + esc('Race weekend dates. Session times to be confirmed. f1wownews.com/calendar.html'),
            'END:VEVENT'].join('\r\n');
    }
    function download(list, filename) {
        var body = ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//F1wow News//Calendar 2027//EN', 'CALSCALE:GREGORIAN'].concat(list.map(vevent), ['END:VCALENDAR']).join('\r\n') + '\r\n';
        var url = URL.createObjectURL(new Blob([body], { type: 'text/calendar;charset=utf-8' }));
        var a = document.createElement('a'); a.href = url; a.download = filename;
        document.body.appendChild(a); a.click(); a.remove();
        setTimeout(function () { URL.revokeObjectURL(url); }, 2000);
    }
    root.addEventListener('click', function (e) {
        var b = e.target.closest('[data-ics]');
        if (!b) return;
        if (b.dataset.ics === 'all') download(items, 'f1-2027-calendar.ics');
        else {
            var it = b.closest('.cal-item');
            download([it], 'f1-2027-' + it.dataset.name.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '') + '.ics');
        }
    });
})();
