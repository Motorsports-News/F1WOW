/* Pagination for the category archive pages (News, Race Reports): 10 cards per page, text pager under the list.
   Same behaviour as the Articles page (stories.html), which keeps its own inline copy because it also has search + tabs. */
(function () {
    'use strict';
    var grid = document.querySelector('.articles-grid'), pager = document.getElementById('pager');
    if (!grid || !pager) return;
    var SIZE = 10, page = 1;
    var cards = [].slice.call(grid.querySelectorAll('.article-preview-card'));

    function btn(label, target, state) {
        var b = document.createElement('button');
        b.type = 'button'; b.className = 'pager-btn'; b.textContent = label;
        if (state === 'current') { b.setAttribute('aria-current', 'page'); b.setAttribute('aria-label', 'Page ' + label + ', current page'); }
        else if (state === 'disabled') { b.disabled = true; }
        else {
            b.setAttribute('aria-label', /^\d+$/.test(label) ? 'Page ' + label : label + ' page');
            b.addEventListener('click', function () { page = target; render(); grid.scrollIntoView({ block: 'start' }); });
        }
        return b;
    }

    function numbers(pages) {
        var out = [1];
        for (var i = page - 1; i <= page + 1; i++) if (i > 1 && i < pages && out.indexOf(i) < 0) out.push(i);
        if (pages > 1) out.push(pages);
        return out;
    }

    function render() {
        var pages = Math.ceil(cards.length / SIZE);
        cards.forEach(function (c, i) { c.classList.toggle('is-paged-out', Math.floor(i / SIZE) + 1 !== page); });
        pager.innerHTML = '';
        if (pages <= 1) { pager.hidden = true; return; }
        pager.hidden = false;
        var st = document.createElement('p');
        st.className = 'pager-status'; st.setAttribute('aria-live', 'polite');
        st.textContent = 'Showing ' + ((page - 1) * SIZE + 1) + '\u2013' + Math.min(cards.length, page * SIZE) + ' of ' + cards.length + ' articles';
        pager.appendChild(st);
        pager.appendChild(btn('Previous', page - 1, page === 1 ? 'disabled' : ''));
        var last = 0;
        numbers(pages).forEach(function (n) {
            if (last && n - last > 1) { var e = document.createElement('span'); e.textContent = '\u2026'; e.style.color = 'rgba(255,255,255,.4)'; pager.appendChild(e); }
            pager.appendChild(btn(String(n), n, n === page ? 'current' : '')); last = n;
        });
        pager.appendChild(btn('Next', page + 1, page === pages ? 'disabled' : ''));
    }
    render();
})();
