// FormulaNews - F1wow Website Script

// Utility: Sanitize HTML to prevent XSS attacks
function sanitizeHTML(str) {
    const div = document.createElement('div');
    div.textContent = str;
    return div.innerHTML;
}

// F1 API Endpoints - Primary and backup
const API_BASE = 'https://api.jolpi.ca/ergast/f1';
// THE season switch. Change it to the new year in race week of round 1 (see scripts/README.md, "New season").
// Until that season has a race result, standings, graph, calculator and profiles keep showing last season's final numbers, labelled as such.
const CURRENT_YEAR = 2026;

// Static mirror of the Jolpica endpoints, rebuilt after every race (scripts/build-api-snapshot.py).
// 'https://api.jolpi.ca/ergast/f1/2026/results.json?limit=100&offset=200' -> 'data/api/2026/results.o200.json'
function apiSnapshotPath(url) {
    if (!url.startsWith(API_BASE + '/')) return null;
    const u = new URL(url);
    const path = u.pathname.replace(/^\/ergast\/f1\//, '').replace(/\.json$/, '');
    const offset = parseInt(u.searchParams.get('offset') || '0', 10);
    const paged = /\/(results|sprint|qualifying)$/.test(path) && u.searchParams.has('offset');
    return 'data/api/' + path + (paged ? '.o' + offset : '') + '.json';
}

async function snapshotJson(url) {
    const path = apiSnapshotPath(url);
    if (!path) return null;
    const res = await fetch(path + '?v=' + Math.floor(Date.now() / 600000));
    if (!res.ok) return null;
    const data = await res.json();
    // honour small limits on single-race requests (race hub asks for the podium with limit=3)
    const limit = parseInt(new URL(url).searchParams.get('limit') || '0', 10);
    const races = data?.MRData?.RaceTable?.Races;
    if (limit && limit < 30 && races?.length === 1 && races[0].Results) races[0].Results = races[0].Results.slice(0, limit);
    return data;
}

// Season complete (data/api/meta.json, written by build-api-snapshot.py): nothing can change any more, so serve the snapshot
// and do not spend the visitor's Jolpica quota (~500 requests/hour/IP) or wait for a slow/rate-limited API.
let seasonMetaPromise = null;
function seasonComplete() {
    if (!seasonMetaPromise) {
        seasonMetaPromise = fetch('data/api/meta.json?v=' + Math.floor(Date.now() / 600000))
            .then(r => r.ok ? r.json() : null).then(m => !!(m && m.complete && m.year === CURRENT_YEAR)).catch(() => false);
    }
    return seasonMetaPromise;
}

// A finished season never changes: serve our published copy first and leave Jolpica alone.
async function snapshotFirst(url) {
    const m = url.match(/\/f1\/(\d{4})(?=[./])/);
    if (!m) return false;
    const year = Number(m[1]);
    return year < CURRENT_YEAR || (year === CURRENT_YEAR && await seasonComplete());
}

// The season to show results for: CURRENT_YEAR once it has a race result, last season before that.
let resultsSeasonPromise = null;
function resultsSeason() {
    if (!resultsSeasonPromise) {
        resultsSeasonPromise = cachedJson(`${API_BASE}/${CURRENT_YEAR}/results/1.json?limit=100`)
            .then(d => (d?.MRData?.RaceTable?.Races || []).length ? CURRENT_YEAR : CURRENT_YEAR - 1)
            .catch(() => CURRENT_YEAR - 1);   // no live data and no published copy of this season: it has not started
    }
    return resultsSeasonPromise;
}

// Headings marked data-season show the year the numbers below them belong to.
function labelSeason() {
    const els = document.querySelectorAll('[data-season]');
    if (els.length) resultsSeason().then(y => els.forEach(e => { e.textContent = y; }));
}
document.addEventListener('DOMContentLoaded', labelSeason);

function showStandingsError(container) {
    container.innerHTML = '<p class="standings-error">The standings could not be loaded. Please try again in a few minutes.</p>';
}

// The next Grand Prix in our own calendar file (data/calendar-<year>.json), used when the live schedule is unreachable.
async function nextRaceFromCalendar(year) {
    try {
        const res = await fetch('data/calendar-' + year + '.json');
        if (!res.ok) return null;
        return (await res.json()).races.find(r => new Date(r.raceDate + 'T23:59:00Z') > new Date()) || null;
    } catch (e) { return null; }
}

let apiDownUntil = 0;   // after one hard failure, go straight to the snapshot for 2 minutes

// Cached JSON fetch — jolpica allows ~500 req/hr/IP; cache 5 min per URL in localStorage
async function cachedJson(url, ttlMs = 5 * 60 * 1000) {
    const key = 'f1wow_api_' + url;
    try {
        const hit = JSON.parse(localStorage.getItem(key));
        if (hit && Date.now() - hit.t < ttlMs) return hit.d;
    } catch (e) { /* corrupt entry — refetch */ }
    if (Date.now() < apiDownUntil || await snapshotFirst(url)) {
        const snap = await snapshotJson(url).catch(() => null);
        if (snap) return snap;
    }
    try {
        // Jolpica allows ~4 requests/second; a refused request (429, often surfacing as a CORS
        // error) is retried after a short back-off instead of failing the whole page.
        let res, lastErr;
        for (let attempt = 0; attempt < 3; attempt++) {
            if (attempt) await new Promise(r => setTimeout(r, 700 * attempt));
            try {
                res = await fetch(url);
                if (res.ok) break;
                lastErr = new Error('API request failed (' + res.status + '): ' + url);
                if (res.status !== 429 && res.status < 500) break;
            } catch (e) { lastErr = e; res = null; }
        }
        if (!res || !res.ok) throw lastErr || new Error('API request failed: ' + url);
        const data = await res.json();
        try { localStorage.setItem(key, JSON.stringify({ t: Date.now(), d: data })); } catch (e) { /* storage full */ }
        return data;
    } catch (err) {
        // API down or rate-limited: our published snapshot (updated after every race) first,
        // then an older cached copy; both beat the hardcoded fallback
        apiDownUntil = Date.now() + 2 * 60 * 1000;
        const snap = await snapshotJson(url).catch(() => null);
        if (snap) return snap;
        try {
            const stale = JSON.parse(localStorage.getItem(key));
            if (stale && stale.d) return stale.d;
        } catch (e) { /* no usable cache */ }
        throw err;
    }
}

// Team color mapping (2026 teams)
const teamColors = {
    'Red Bull Racing': 'team-redbull',
    'Ferrari': 'team-ferrari',
    'Mercedes': 'team-mercedes',
    'McLaren': 'team-mclaren',
    'Aston Martin': 'team-astonmartin',
    'Alpine': 'team-alpine',
    'Williams': 'team-williams',
    'RB': 'team-alphatauri',
    'Racing Bulls': 'team-alphatauri',
    'AlphaTauri': 'team-alphatauri',
    'Alfa Romeo': 'team-alfaromeo',
    'Kick Sauber': 'team-alfaromeo',
    'Sauber': 'team-alfaromeo',
    'Audi': 'team-alfaromeo',
    'Haas F1 Team': 'team-haas',
    'Haas': 'team-haas',
    'Cadillac': 'team-haas'
};

// Team logo CSS classes
const teamLogos = {
    'Red Bull Racing': 'logo-rbr',
    'Ferrari': 'logo-fer',
    'Mercedes': 'logo-mer',
    'McLaren': 'logo-mcl',
    'Aston Martin': 'logo-ast',
    'Alpine': 'logo-alp',
    'Williams': 'logo-wil',
    'RB': 'logo-rbt',
    'Racing Bulls': 'logo-rbt',
    'AlphaTauri': 'logo-rbt',
    'Sauber': 'logo-sau',
    'Audi': 'logo-aud',
    'Haas F1 Team': 'logo-haas',
    'Haas': 'logo-haas',
    'Cadillac': 'logo-cad',
    // names as the live results feed spells them
    'Red Bull': 'logo-rbr',
    'RB F1 Team': 'logo-rbt',
    'Alpine F1 Team': 'logo-alp',
    'Cadillac F1 Team': 'logo-cad'
};

// Team short names for display
const teamShortNames = {
    'Red Bull Racing': 'RBR',
    'Ferrari': 'FER',
    'Mercedes': 'MER',
    'McLaren': 'MCL',
    'Aston Martin': 'AST',
    'Alpine': 'ALP',
    'Williams': 'WIL',
    'RB': 'RBT',
    'Racing Bulls': 'RBT',
    'AlphaTauri': 'RBT',
    'Sauber': 'STK',
    'Audi': 'AUD',
    'Haas F1 Team': 'HAA',
    'Haas': 'HAA',
    'Cadillac': 'CAD'
};

// 2026 Grid Helper
async function fetchDriverStandings() {
    const container = document.getElementById('driverStandings');
    if (!container) return;
    try {
        const data = await cachedJson(`${API_BASE}/${await resultsSeason()}/driverstandings.json`);

        const standings = data?.MRData?.StandingsTable?.StandingsLists?.[0]?.DriverStandings;
        if (!standings) {
            throw new Error('Invalid data structure');
        }

        displayDriverStandings(standings);
    } catch (error) {
        console.error('Error fetching driver standings:', error);
        showStandingsError(container);
    }
}

// " \u00b7 3 wins" for the standings rows (wins come from the same standings response, so they can never be stale)
function winsText(w) {
    const n = parseInt(w, 10);
    return n > 0 ? ' \u00b7 ' + n + (n === 1 ? ' win' : ' wins') : '';
}

// Display driver standings
function displayDriverStandings(standings) {
    const container = document.getElementById('driverStandings');
    if (!container) return;

    const html = standings.map(driver => {
        const teamName = driver.Constructors?.[0]?.name || 'Unknown';
        const logoClass = teamLogos[teamName] || '';
        const shortName = teamShortNames[teamName] || teamName.substring(0, 3).toUpperCase();

        return `
            <a class="standing-item" href="driver-${encodeURIComponent(driver.Driver.driverId)}.html">
                <div class="standing-position">${driver.position}</div>
                <div class="team-logo ${logoClass}">${shortName}</div>
                <div class="standing-info">
                    <div>
                        <div class="standing-name">${sanitizeHTML(driver.Driver.givenName + ' ' + driver.Driver.familyName)}</div>
                        <div style="font-size: 0.75rem; color: var(--f1-light-gray);">${sanitizeHTML(teamName)}${winsText(driver.wins)}</div>
                    </div>
                </div>
                <div class="standing-points">${driver.points} pts</div>
                <svg class="standing-chevron" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M9 18l6-6-6-6"/></svg>
            </a>
        `;
    }).join('');
    container.innerHTML = html;
}

// Fetch constructor standings
async function fetchConstructorStandings() {
    const container = document.getElementById('constructorStandings');
    if (!container) return;
    try {
        const data = await cachedJson(`${API_BASE}/${await resultsSeason()}/constructorstandings.json`);

        const standings = data?.MRData?.StandingsTable?.StandingsLists?.[0]?.ConstructorStandings;
        if (!standings) {
            throw new Error('Invalid data structure');
        }

        displayConstructorStandings(standings);
    } catch (error) {
        console.error('Error fetching constructor standings:', error);
        showStandingsError(container);
    }
}

// Display constructor standings
function displayConstructorStandings(standings) {
    const container = document.getElementById('constructorStandings');
    if (!container) return;

    const html = standings.map(team => {
        const logoClass = teamLogos[team.Constructor.name] || '';
        const shortName = teamShortNames[team.Constructor.name] || team.Constructor.name.substring(0, 3).toUpperCase();

        return `
            <a class="standing-item" href="team-${encodeURIComponent(team.Constructor.constructorId)}.html">
                <div class="standing-position">${team.position}</div>
                <div class="team-logo ${logoClass}">${shortName}</div>
                <div class="standing-info">
                    <div>
                        <div class="standing-name">${sanitizeHTML(team.Constructor.name)}</div>
                        ${winsText(team.wins) ? `<div style="font-size: 0.75rem; color: var(--f1-light-gray);">${winsText(team.wins).replace(' \u00b7 ', '')}</div>` : ''}
                    </div>
                </div>
                <div class="standing-points">${team.points} pts</div>
                <svg class="standing-chevron" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M9 18l6-6-6-6"/></svg>
            </a>
        `;
    }).join('');
    container.innerHTML = html;
}

// ============================================
// UX IMPROVEMENTS
// ============================================

// Back to Top Button
function initBackToTop() {
    const backToTop = document.getElementById('backToTop');
    if (!backToTop) return;

    // Show/hide button based on scroll position (passive + rAF-throttled = smooth scroll)
    let btTicking = false;
    window.addEventListener('scroll', () => {
        if (btTicking) return;
        btTicking = true;
        requestAnimationFrame(() => {
            backToTop.classList.toggle('visible', window.pageYOffset > 300);
            btTicking = false;
        });
    }, { passive: true });

    // Smooth scroll to top on click
    backToTop.addEventListener('click', () => {
        window.scrollTo({
            top: 0,
            behavior: 'smooth'
        });
    });
}

// Search functionality
function initSearch() {
    const searchInput = document.getElementById('searchInput');
    const searchClear = document.getElementById('searchClear');
    const searchTags = document.querySelectorAll('.search-tag');
    const searchResults = document.getElementById('searchResults');
    const articlesGrid = document.getElementById('articlesGrid');
    const searchToggle = document.getElementById('searchToggle');
    const searchFilters = document.getElementById('searchFilters');

    // Search toggle button
    if (searchToggle && searchFilters) {
        searchToggle.addEventListener('click', () => {
            searchFilters.classList.toggle('expanded');
            searchToggle.classList.toggle('active');
        });
    }

    // Store article data for search
    if (!articlesGrid) return;

    const articles = Array.from(articlesGrid.querySelectorAll('.article-preview-card')).map(card => ({
        card,
        title: card.querySelector('.article-preview-title')?.textContent.toLowerCase() || '',
        excerpt: card.querySelector('.article-preview-excerpt')?.textContent.toLowerCase() || '',
        category: card.querySelector('.preview-category')?.textContent.toLowerCase() || '',
        driver: card.querySelector('.preview-driver')?.textContent.toLowerCase() || '',
        event: card.querySelector('.preview-event')?.textContent.toLowerCase() || '',
        tags: card.querySelector('.preview-driver')?.textContent.toLowerCase() || ''
    }));

    let currentFilter = 'all';

    // Search input handler
    searchInput.addEventListener('input', (e) => {
        const query = e.target.value.toLowerCase().trim();
        searchClear.style.display = query ? 'block' : 'none';

        if (query === '') {
            showAllArticles();
            searchResults.innerHTML = '';
            return;
        }

        filterArticles(query, currentFilter);
    });

    // Clear button handler
    searchClear.addEventListener('click', () => {
        searchInput.value = '';
        searchClear.style.display = 'none';
        showAllArticles();
        searchResults.innerHTML = '';
    });

    // Tag filter handlers
    searchTags.forEach(tag => {
        tag.addEventListener('click', () => {
            searchTags.forEach(t => t.classList.remove('active'));
            tag.classList.add('active');
            currentFilter = tag.dataset.filter;

            const query = searchInput.value.toLowerCase().trim();
            if (query === '') {
                filterByTag(currentFilter);
            } else {
                filterArticles(query, currentFilter);
            }
        });
    });

    function showAllArticles() {
        articles.forEach(article => {
            article.card.style.display = 'flex';
        });
    }

    function filterByTag(filter) {
        if (filter === 'all') {
            showAllArticles();
        } else {
            articles.forEach(article => {
                const matches = article.category.includes(filter) ||
                    article.driver.includes(filter) ||
                    article.event.includes(filter) ||
                    article.tags.includes(filter);
                article.card.style.display = matches ? 'flex' : 'none';
            });
        }

        // Update results count
        const visibleCount = Array.from(articlesGrid.querySelectorAll('.article-preview-card'))
            .filter(card => card.style.display !== 'none').length;
        updateResultsCount(visibleCount, articles.length);
    }

    function filterArticles(query, filter) {
        let matchCount = 0;

        articles.forEach(article => {
            const searchableText = `${article.title} ${article.excerpt} ${article.category} ${article.driver} ${article.event} ${article.tags}`;
            const matchesQuery = searchableText.includes(query);
            const matchesFilter = filter === 'all' ||
                article.category.includes(filter) ||
                article.driver.includes(filter) ||
                article.event.includes(filter);

            if (matchesQuery && matchesFilter) {
                article.card.style.display = 'flex';
                matchCount++;
            } else {
                article.card.style.display = 'none';
            }
        });

        updateResultsCount(matchCount, articles.length);
    }

    function updateResultsCount(visible, total) {
        if (searchInput.value.trim() !== '' || currentFilter !== 'all') {
            searchResults.innerHTML = `
                <p style="color: var(--f1-light-gray); font-size: 0.9rem; text-align: center;">
                    Found ${visible} of ${total} articles
                </p>
            `;
        } else {
            searchResults.innerHTML = '';
        }
    }
}

// Countdown Timer for Next Race - fetches from live API
function startCountdown() {
    if (!document.getElementById('countdown')) return;

    let nextRaceName = null;
    let nextRaceDate = null;
    let seasonOver = false;

    async function fetchNextRace() {
        try {
            const data = await cachedJson(`${API_BASE}/${CURRENT_YEAR}.json`);
            const races = data?.MRData?.RaceTable?.Races || [];
            const now = new Date();
            const next = races.find(r => new Date(r.date + 'T' + (r.time || '14:00:00Z')) > now);
            if (next) {
                nextRaceName = next.raceName;
                nextRaceDate = new Date(next.date + 'T' + (next.time || '14:00:00Z'));
            } else if (races.length) {
                seasonOver = true;
            }
        } catch (e) {
            // Live schedule unreachable: use our own calendar file (dates only)
            const next = await nextRaceFromCalendar(CURRENT_YEAR);
            if (next) {
                nextRaceName = next.name + ' Grand Prix';
                nextRaceDate = new Date(next.raceDate + 'T12:00:00Z');
            } else {
                seasonOver = true;
            }
        }
    }

    // Off-season: count the days to next season's opener (data/calendar-2027.json, built by
    // scripts/gen-calendar-2027.py). Session times aren't published yet, so only days are shown.
    async function showSeasonOver() {
        const strip = document.querySelector('.race-strip');
        const label = strip && strip.querySelector('.race-strip-label');
        const raceNameEl = document.querySelector('.next-race-name');
        const countdownEl = document.getElementById('countdown');
        const link = strip && strip.querySelector('.race-strip-link');
        const next = await nextRaceFromCalendar(CURRENT_YEAR + 1);
        if (link) { link.href = 'calendar.html'; link.innerHTML = (CURRENT_YEAR + 1) + ' calendar &rarr;'; }
        if (!next) {
            if (label) label.textContent = 'Off-season';
            if (raceNameEl) raceNameEl.textContent = CURRENT_YEAR + ' season complete';
            if (countdownEl) countdownEl.style.display = 'none';
            return;
        }
        if (label) label.textContent = next.round === 1 ? 'Season opener' : 'Next race';
        if (raceNameEl) raceNameEl.textContent = next.name + ' GP ' + next.raceDate.slice(0, 4) + ' · ' + next.dates;
        const days = Math.max(0, Math.ceil((new Date(next.raceDate + 'T00:00:00Z') - Date.now()) / 86400000));
        const d = document.getElementById('days');
        if (d) d.textContent = String(days);
        ['hours', 'minutes', 'seconds'].forEach(id => { const el = document.getElementById(id); if (el && el.parentElement) el.parentElement.style.display = 'none'; });
    }

    function updateCountdown() {
        const raceNameEl = document.querySelector('.next-race-name');
        const countdownEl = document.getElementById('countdown');
        if (!nextRaceDate) return;

        if (raceNameEl) raceNameEl.textContent = nextRaceName;

        const distance = nextRaceDate.getTime() - Date.now();
        if (distance < 0) {
            if (countdownEl) countdownEl.innerHTML = '<div class="hero-badge">🏁 Race Weekend Underway!</div>';
            return;
        }

        const days = Math.floor(distance / 86400000);
        const hours = Math.floor((distance % 86400000) / 3600000);
        const minutes = Math.floor((distance % 3600000) / 60000);
        const seconds = Math.floor((distance % 60000) / 1000);

        const d = document.getElementById('days');
        const h = document.getElementById('hours');
        const mi = document.getElementById('minutes');
        const s = document.getElementById('seconds');
        if (!d || !h || !mi || !s) return;

        d.textContent = String(days).padStart(2, '0');
        h.textContent = String(hours).padStart(2, '0');
        mi.textContent = String(minutes).padStart(2, '0');
        s.textContent = String(seconds).padStart(2, '0');
    }

    fetchNextRace().then(() => {
        if (!nextRaceDate && seasonOver) { showSeasonOver(); return; }
        updateCountdown();
        setInterval(updateCountdown, 1000);
    });
}

// Category Tabs Filter
function initCategoryTabs() {
    const categoryTabs = document.querySelectorAll('.category-tab');
    const articlesGrid = document.getElementById('articlesGrid');
    const articlesCount = document.getElementById('articlesCount');

    if (!articlesGrid || categoryTabs.length === 0) return;

    // Get all article cards
    const articles = Array.from(articlesGrid.querySelectorAll('.article-preview-card'));

    // Set initial count
    if (articlesCount) {
        articlesCount.textContent = articles.length;
    }

    categoryTabs.forEach(tab => {
        tab.addEventListener('click', () => {
            const category = tab.dataset.category;

            // Update active tab and ARIA attributes
            categoryTabs.forEach(t => {
                t.classList.remove('active');
                t.setAttribute('aria-selected', 'false');
            });
            tab.classList.add('active');
            tab.setAttribute('aria-selected', 'true');

            // Filter articles
            let visibleCount = 0;

            articles.forEach(article => {
                if (category === 'all') {
                    article.style.display = 'flex';
                    visibleCount++;
                } else {
                    const categoryEl = article.querySelector('.preview-category');
                    const articleCategory = categoryEl?.textContent.toLowerCase() || '';

                    if (articleCategory.includes(category)) {
                        article.style.display = 'flex';
                        visibleCount++;
                    } else {
                        article.style.display = 'none';
                    }
                }
            });

            // Update count
            if (articlesCount) {
                articlesCount.textContent = visibleCount;
            }
        });
    });
}

// Initialize everything
document.addEventListener('DOMContentLoaded', () => {
    fetchDriverStandings();
    fetchConstructorStandings();
    startCountdown();
    initSearch();
    initBackToTop();
    initCategoryTabs();
    initSubscribeForms();
    updateSubscriberCount();
    initReadingProgress();
});

// Reading Progress Bar - F1 Telemetry Style
function initReadingProgress() {
    const progressBar = document.getElementById('readingProgress');
    if (!progressBar) return;

    let ticking = false;

    window.addEventListener('scroll', () => {
        if (!ticking) {
            window.requestAnimationFrame(() => {
                const scrollTop = window.scrollY;
                const docHeight = document.documentElement.scrollHeight - window.innerHeight;
                const progress = (scrollTop / docHeight) * 100;
                progressBar.style.width = progress + '%';
                ticking = false;
            });
            ticking = true;
        }
    }, { passive: true });
}

// ============================================
// ARTICLE SHARE FUNCTION
// ============================================

// Copy article link to clipboard
function handleSubscribe(event) {
    event.preventDefault();
    const form = event.target;
    const emailInput = document.getElementById('subscribeEmail');
    const email = emailInput.value.trim();
    const btn = form.querySelector('.subscribe-btn');
    const btnText = btn.querySelector('.btn-text');
    const originalText = btnText.textContent;

    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    if (!emailRegex.test(email)) {
        showNotification('Please enter a valid email address', 'error');
        return;
    }

    btnText.textContent = 'Subscribing...';
    btn.disabled = true;

    fetch('https://formspree.io/f/mzdwqjwq', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', 'Accept': 'application/json' },
        body: JSON.stringify({ email })
    }).then(res => {
        if (res.ok) {
            btnText.textContent = 'Subscribed! ✓';
            btn.style.background = '#22c55e';
            emailInput.value = '';
            showNotification('Successfully subscribed! 🏁 You\'ll receive F1 news updates.');
        } else {
            throw new Error('fail');
        }
    }).catch(() => {
        showNotification('Something went wrong. Please try again.', 'error');
        btn.disabled = false;
    }).finally(() => {
        setTimeout(() => {
            btnText.textContent = originalText;
            btn.style.background = '';
            btn.disabled = false;
        }, 3000);
    });
}

// Notify all subscribers about new article
// Opens pre-filled email client with all subscribers BCC'd
function notifySubscribers(articleTitle, articleUrl) {
    const subscribers = JSON.parse(localStorage.getItem('f1wow_subscribers') || '[]');

    if (subscribers.length === 0) {
        showNotification('No subscribers yet! 📧', 'info');
        return;
    }

    // Get all subscriber emails
    const emailList = subscribers.map(s => s.email).join(', ');

    // Create email body
    const subject = encodeURIComponent(`🏁 New Article: ${articleTitle}`);
    const body = encodeURIComponent(
        `Hi F1wow Fans!\n\nWe just published a new article:\n\n${articleTitle}\n\nRead here: ${articleUrl}\n\n---\nThis is an automated notification from F1wow News.\nTo unsubscribe, reply to this email.`
    );

    // Open email client with all subscribers BCC'd
    // This uses mailto: protocol which works without any backend
    window.location.href = `mailto:?bcc=${emailList}&subject=${subject}&body=${body}`;
}

// Get subscriber count
function getSubscriberCount() {
    const subscribers = JSON.parse(localStorage.getItem('f1wow_subscribers') || '[]');
    return subscribers.length;
}

// Export subscribers (for backup/management)
function exportSubscribers() {
    const subscribers = JSON.parse(localStorage.getItem('f1wow_subscribers') || '[]');

    if (subscribers.length === 0) {
        showNotification('No subscribers to export', 'info');
        return;
    }

    // Create CSV content
    const csv = 'Email,Date\n' + subscribers.map(s => `${s.email},${s.date}`).join('\n');

    // Download file
    const blob = new Blob([csv], { type: 'text/csv' });
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `f1wow-subscribers-${new Date().toISOString().split('T')[0]}.csv`;
    a.click();
    window.URL.revokeObjectURL(url);

    showNotification(`Exported ${subscribers.length} subscribers!`, 'success');
}

// Initialize forms
function initSubscribeForms() {
    const forms = document.querySelectorAll('.subscribe-form');
    forms.forEach(form => {
        form.setAttribute('method', 'POST');
        const emailInput = form.querySelector('input[type="email"]');
        if (emailInput && !emailInput.getAttribute('name')) {
            emailInput.setAttribute('name', 'email');
        }
    });
}


// Show notification message
function showNotification(message, type = 'success') {
    // Remove existing notification if any
    const existing = document.querySelector('.subscribe-notification');
    if (existing) existing.remove();

    const notification = document.createElement('div');
    notification.className = `subscribe-notification ${type}`;
    notification.innerHTML = `
        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M20 6L9 17l-5-5"/>
        </svg>
        ${message}
    `;
    document.body.appendChild(notification);

    // Auto remove after 4 seconds
    setTimeout(() => {
        notification.classList.add('hiding');
        setTimeout(() => notification.remove(), 300);
    }, 4000);
}

// Update subscriber count in nav
function updateSubscriberCount() {
    const subscribers = JSON.parse(localStorage.getItem('f1wow_subscribers') || '[]');
    const countEl = document.getElementById('subscriberCount');
    const totalCountEl = document.getElementById('totalSubscribers');
    if (countEl) countEl.textContent = subscribers.length;
    if (totalCountEl) totalCountEl.textContent = subscribers.length;
}

// Open admin panel
function openAdminPanel(event) {
    if (event) event.stopPropagation();
    const panel = document.getElementById('adminPanel');
    panel.classList.add('show');
    updateSubscriberCount();
}

// Close admin panel
function closeAdminPanel() {
    const panel = document.getElementById('adminPanel');
    panel.classList.remove('show');
}

// Notify all subscribers (opens email client)
function notifyAllSubscribers() {
    const subscribers = JSON.parse(localStorage.getItem('f1wow_subscribers') || '[]');
    if (subscribers.length === 0) {
        showNotification('No subscribers to notify! 📧', 'info');
        return;
    }
    const title = document.getElementById('notifyArticleTitle')?.value || 'New F1wow Article Published!';
    const url = document.getElementById('notifyArticleUrl')?.value || window.location.href;
    notifySubscribers(title, url);
}

// Send custom notification with form values
function sendCustomNotification() {
    const title = document.getElementById('notifyArticleTitle').value;
    const url = document.getElementById('notifyArticleUrl').value;
    if (!title || !url) {
        showNotification('Please enter article title and URL', 'error');
        return;
    }
    notifySubscribers(title, url);
    closeAdminPanel();
}

// Clear all subscribers
function clearSubscribers() {
    if (confirm('Are you sure you want to clear all subscribers? This cannot be undone.')) {
        localStorage.removeItem('f1wow_subscribers');
        updateSubscriberCount();
        showNotification('All subscribers cleared', 'success');
        closeAdminPanel();
    }
}

// Close admin panel when clicking outside
document.addEventListener('click', (e) => {
    const panel = document.getElementById('adminPanel');
    if (panel && panel.classList.contains('show') && !panel.contains(e.target) && !e.target.closest('.subscriber-count')) {
        closeAdminPanel();
    }
});

// ============================================
// INSTAGRAM EMBED FUNCTION
// ============================================

// Load Instagram's embed script
function loadInstagramEmbedScript() {
    return new Promise((resolve) => {
        // If script already loaded, just process embeds
        if (window.instgrm) {
            window.instgrm.Embeds.process();
            resolve();
            return;
        }

        // Check if script element exists
        if (document.getElementById('instagram-embed-script')) {
            // Script exists but might not be loaded yet, wait for it
            const checkInterval = setInterval(() => {
                if (window.instgrm) {
                    clearInterval(checkInterval);
                    window.instgrm.Embeds.process();
                    resolve();
                }
            }, 100);
            return;
        }

        // Create and load the script
        const script = document.createElement('script');
        script.id = 'instagram-embed-script';
        script.async = true;
        script.src = 'https://www.instagram.com/embed.js';
        script.onload = () => {
            if (window.instgrm) {
                window.instgrm.Embeds.process();
            }
            resolve();
        };
        document.body.appendChild(script);
    });
}

// Process Instagram embeds using the official embed format
async function loadInstagramEmbed() {
    // Only run on article pages (not index, calendar, etc.)
    const articleFile = window.location.pathname.split('/').pop();
    const excludedPages = ['index.html', 'calendar.html', 'championship.html', 'news.html', '', 'index.php'];


    if (!articleFile || excludedPages.includes(articleFile)) {
        return;
    }

    try {
        const response = await fetch('data.json');
        if (!response.ok) {
            return;
        }
        const data = await response.json();

        // Check if this article matches the latestPost
        if (data.latestPost && data.latestPost.articleLink === articleFile) {
            const embedContainer = document.getElementById('instagramEmbed');
            if (!embedContainer) return;

            const sourceLink = data.latestPost.sourceLink;

            // Extract the post ID from Instagram URL
            // URL format: https://www.instagram.com/USERNAME/p/POST_ID/
            const postIdMatch = sourceLink.match(/\/p\/([a-zA-Z0-9_-]+)/);
            if (!postIdMatch) {
                return;
            }
            const postId = postIdMatch[1];

            // Clear existing content and create Instagram embed blockquote
            embedContainer.innerHTML = `
                <blockquote class="instagram-media" data-instgrm-captioned data-instgrm-permalink="${sourceLink}" data-instgrm-version="14" style=" background:#FFF; border:0; border-radius:3px; box-shadow:0 0 1px 0 rgba(0,0,0,0.5),0 1px 10px 0 rgba(0,0,0,0.15); margin: 1px; max-width:658px; min-width:326px; padding:0; width:99.375%; width:-webkit-calc(100% - 2px); width:calc(100% - 2px);">
                    <div style="padding:16px;">
                        <a href="${sourceLink}" style=" background:#FFFFFF; line-height:0; padding:0 0; text-align:center; text-decoration:none; width:100%;" target="_blank">
                            <div style=" display: flex; flex-direction: row; align-items: center;">
                                <div style="background-color: #F4F4F4; border-radius: 50%; flex-grow: 0; height: 40px; margin-right: 14px; width: 40px;"></div>
                                <div style="display: flex; flex-direction: column; flex-grow: 1; justify-content: center;">
                                    <div style=" background-color: #F4F4F4; border-radius: 4px; flex-grow: 0; height: 14px; margin-bottom: 6px; width: 100px;"></div>
                                    <div style=" background-color: #F4F4F4; border-radius: 4px; flex-grow: 0; height: 14px; width: 60px;"></div>
                                </div>
                            </div>
                            <div style="padding: 19% 0;"></div>
                            <div style="display:block; height:50px; margin:0 auto 12px; width:50px;"><svg width="50px" height="50px" viewBox="0 0 60 60" version="1.1" xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink"><g stroke="none" stroke-width="1" fill="none" fill-rule="evenodd"><g transform="translate(-511.000000, -20.000000)" fill="#000000"><g><path d="M456.87788,74.2613329 C454.479557,74.2613329 452.529207,72.3109829 452.529207,69.9126602 C452.529207,67.5143376 454.479557,65.5639876 456.87788,65.5639876 C459.276202,65.5639876 461.226552,67.5143376 461.226552,69.9126602 C461.226552,72.3109829 459.276202,74.2613329 456.87788,74.2613329 M475.993138,67.8185281 C476.321347,68.9514673 476.540775,70.4259956 476.603031,72.3974664 L476.610938,74.2667377 L476.610938,81.2333426 L476.603031,83.1026139 C476.540775,85.0740847 476.321347,86.548613 475.993138,87.6815522 C475.697984,88.6939318 475.254886,89.4497679 474.477422,90.2272323 C473.699958,91.0046967 472.944121,91.4477943 471.931742,91.7429488 C470.798803,92.0711582 469.324274,92.2905863 467.352804,92.3528422 L465.483532,92.3607491 L458.516928,92.3607491 L456.647656,92.3528422 C454.676186,92.2905863 453.201657,92.0711582 452.068718,91.7429488 C451.056339,91.4477943 450.300502,91.0046967 449.523038,90.2272323 C448.745574,89.4497679 448.302476,88.6939318 448.007322,87.6815522 C447.679112,86.548613 447.459684,85.0740847 447.397428,83.1026139 L447.389522,81.2333426 L447.389522,74.2667377 L447.397428,72.3974664 C447.459684,70.4259956 447.679112,68.9514673 448.007322,67.8185281 C448.302476,66.8061485 448.745574,66.0503124 449.523038,65.272848 C450.300502,64.4953836 451.056339,64.052286 452.068718,63.7571315 C453.201657,63.4289221 454.676186,63.209494 456.647656,63.1472381 L458.516928,63.1393312 L465.483532,63.1393312 L467.352804,63.1472381 C469.324274,63.209494 470.798803,63.4289221 471.931742,63.7571315 C472.944121,64.052286 473.699958,64.4953836 474.477422,65.272848 C475.254886,66.0503124 475.697984,66.8061485 475.993138,67.8185281 M452.068718,59.0465248 C448.064332,59.0465248 447.374563,59.0287029 445.985551,59.0697309 C443.339915,59.1491676 441.558537,59.5745665 440.007548,60.4801524 C438.530603,61.3443717 437.345533,62.5294418 436.481314,64.0063865 C435.575728,65.5573758 435.150329,67.3387536 435.070892,69.9843897 C435.029864,71.3734015 435.047686,72.0631711 435.047686,76.0675565 L435.047686,79.4325238 C435.047686,83.4369091 435.029864,84.1266788 435.070892,85.5156906 C435.150329,88.1613266 435.575728,89.9427044 436.481314,91.4936938 C437.345533,92.9706384 438.530603,94.1557086 440.007548,95.0199279 C441.558537,95.9255137 443.339915,96.3509127 445.985551,96.4303494 C447.374563,96.4713773 448.064332,96.4535555 452.068718,96.4535555 L471.931742,96.4535555 C475.936127,96.4535555 476.625897,96.4713773 478.014909,96.4303494 C480.660545,96.3509127 482.441923,95.9255137 483.992912,95.0199279 C485.469857,94.1557086 486.654927,92.9706384 487.519146,91.4936938 C488.424732,89.9427044 488.850131,88.1613266 488.929568,85.5156906 C488.970596,84.1266788 488.952774,83.4369091 488.952774,79.4325238 L488.952774,76.0675565 C488.952774,72.0631711 488.970596,71.3734015 488.929568,69.9843897 C488.850131,67.3387536 488.424732,65.5573758 487.519146,64.0063865 C486.654927,62.5294418 485.469857,61.3443717 483.992912,60.4801524 C482.441923,59.5745665 480.660545,59.1491676 478.014909,59.0697309 C476.625897,59.0287029 475.936127,59.0465248 471.931742,59.0465248 L452.068718,59.0465248 M452.068718,55.0465248 L471.931742,55.0465248 C476.094893,55.0465248 476.847936,55.0664032 478.226141,55.1069455 C481.448453,55.2009901 483.743471,55.8028866 485.78275,56.9446256 C487.777201,58.0608267 489.399449,59.683075 490.51565,61.677526 C491.657389,63.7168049 492.259285,66.0118227 492.35333,69.2341352 C492.393872,70.6123402 492.413751,71.3653827 492.413751,75.528534 L492.413751,79.9715463 C492.413751,84.1346975 492.393872,84.88774 492.35333,86.2659451 C492.259285,89.4882576 491.657389,91.7832753 490.51565,93.8225543 C489.399449,95.8170052 487.777201,97.4392536 485.78275,98.5554547 C483.743471,99.6971937 481.448453,100.29909 478.226141,100.393135 C476.847936,100.433677 476.094893,100.453556 471.931742,100.453556 L452.068718,100.453556 C447.905566,100.453556 447.152524,100.433677 445.774319,100.393135 C442.552006,100.29909 440.256989,99.6971937 438.21771,98.5554547 C436.223259,97.4392536 434.60101,95.8170052 433.484809,93.8225543 C432.34307,91.7832753 431.741174,89.4882576 431.647129,86.2659451 C431.606587,84.88774 431.586709,84.1346975 431.586709,79.9715463 L431.586709,75.528534 C431.586709,71.3653827 431.606587,70.6123402 431.647129,69.2341352 C431.741174,66.0118227 432.34307,63.7168049 433.484809,61.677526 C434.60101,59.683075 436.223259,58.0608267 438.21771,56.9446256 C440.256989,55.8028866 442.552006,55.2009901 445.774319,55.1069455 C447.152524,55.0664032 447.905566,55.0465248 452.068718,55.0465248"></path></g></g></svg></div>
                        </a>
                    </div>
                </blockquote>
            `;

            // Show the container
            embedContainer.style.display = 'block';

            // Load Instagram embed script and process embeds
            await loadInstagramEmbedScript();
        }
    } catch (error) {
    }
}

// Fallback: Direct embed for antonelli-maiden-win.html without needing data.json
function loadDirectInstagramEmbed() {
    const embedContainer = document.getElementById('instagramEmbed');
    if (!embedContainer) return;

    // Check if we're on the antonelli article
    const articleFile = window.location.pathname.split('/').pop();
    if (articleFile !== 'antonelli-maiden-win.html') return;


    const sourceLink = 'https://www.instagram.com/f1wow/p/DV8iHuhjKJH/';

    embedContainer.innerHTML = `
        <blockquote class="instagram-media" data-instgrm-captioned data-instgrm-permalink="${sourceLink}" data-instgrm-version="14" style=" background:#FFF; border:0; border-radius:3px; box-shadow:0 0 1px 0 rgba(0,0,0,0.5),0 1px 10px 0 rgba(0,0,0,0.15); margin: 1px; max-width:658px; min-width:326px; padding:0; width:99.375%; width:-webkit-calc(100% - 2px); width:calc(100% - 2px);">
            <div style="padding:16px;">
                <a href="${sourceLink}" style=" background:#FFFFFF; line-height:0; padding:0 0; text-align:center; text-decoration:none; width:100%;" target="_blank">
                    <div style=" display: flex; flex-direction: row; align-items: center;">
                        <div style="background-color: #F4F4F4; border-radius: 50%; flex-grow: 0; height: 40px; margin-right: 14px; width: 40px;"></div>
                        <div style="display: flex; flex-direction: column; flex-grow: 1; justify-content: center;">
                            <div style=" background-color: #F4F4F4; border-radius: 4px; flex-grow: 0; height: 14px; margin-bottom: 6px; width: 100px;"></div>
                            <div style=" background-color: #F4F4F4; border-radius: 4px; flex-grow: 0; height: 14px; width: 60px;"></div>
                        </div>
                    </div>
                    <div style="padding: 19% 0;"></div>
                    <div style="display:block; height:50px; margin:0 auto 12px; width:50px;"><svg width="50px" height="50px" viewBox="0 0 60 60" version="1.1" xmlns="http://www.w3.org/2000/svg"><g stroke="none" stroke-width="1" fill="none" fill-rule="evenodd"><g transform="translate(-511.000000, -20.000000)" fill="#000000"><g><path d="M12 2.163c3.204 0 3.584.012 4.85.07 3.252.148 4.771 1.691 4.919 4.919.058 1.265.069 1.645.069 4.849 0 3.205-.012 3.584-.069 4.849-.149 3.225-1.664 4.771-4.919 4.919-1.266.058-1.644.07-4.85.07-3.204 0-3.584-.012-4.849-.07-3.26-.149-4.771-1.699-4.919-4.92-.058-1.265-.07-1.644-.07-4.849 0-3.204.013-3.583.07-4.849.149-3.227 1.664-4.771 4.919-4.919 1.266-.057 1.645-.069 4.849-.069zm0-2.163c-3.259 0-3.667.014-4.947.072-4.358.2-6.78 2.618-6.98 6.98-.059 1.281-.073 1.689-.073 4.948 0 3.259.014 3.668.072 4.948.2 4.358 2.618 6.78 6.98 6.98 1.281.058 1.689.072 4.948.072 3.259 0 3.668-.014 4.948-.072 4.354-.2 6.782-2.618 6.979-6.98.059-1.28.073-1.689.073-4.948 0-3.259-.014-3.667-.072-4.947-.196-4.354-2.617-6.78-6.979-6.98-1.281-.059-1.69-.073-4.949-.073z"/></g></g></svg></div>
                </a>
            </div>
        </blockquote>
    `;

    embedContainer.style.display = 'block';
    loadInstagramEmbedScript();
}

// Dynamic Social Sharing
function initSocialShare() {
    // Get article metadata
    const title = document.querySelector('meta[property="og:title"]')?.content ||
                  document.title;
    const url = window.location.href;

    // Update share links with dynamic URLs
    const shareLinks = {
        twitter: document.querySelector('.share-btn.twitter'),
        facebook: document.querySelector('.share-btn.facebook'),
        linkedin: document.querySelector('.share-btn.linkedin'),
        whatsapp: document.querySelector('.share-btn.whatsapp')
    };

    if (shareLinks.twitter) {
        shareLinks.twitter.href = `https://twitter.com/intent/tweet?text=${encodeURIComponent(title)}&url=${encodeURIComponent(url)}`;
    }
    if (shareLinks.facebook) {
        shareLinks.facebook.href = `https://www.facebook.com/sharer/sharer.php?u=${encodeURIComponent(url)}`;
    }
    if (shareLinks.linkedin) {
        shareLinks.linkedin.href = `https://www.linkedin.com/sharing/share-offsite/?url=${encodeURIComponent(url)}`;
    }
    if (shareLinks.whatsapp) {
        shareLinks.whatsapp.href = `https://api.whatsapp.com/send?text=${encodeURIComponent(title + ' ' + url)}`;
    }
}

// Copy Link Function (enhanced)
function copyArticleLink() {
    // Share the clean, extensionless URL (GitHub Pages serves it fine)
    const url = window.location.href.replace(/\.html(?=$|[?#])/, '').split('#')[0];
    navigator.clipboard.writeText(url).then(() => {
        const copyBtn = document.querySelector('.share-btn.copy-link');
        if (copyBtn) {
            const originalText = copyBtn.innerHTML;
            copyBtn.classList.add('copied');
            copyBtn.innerHTML = `
                <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                    <polyline points="20 6 9 17 4 12"/>
                </svg>
                Copied!
            `;
            setTimeout(() => {
                copyBtn.classList.remove('copied');
                copyBtn.innerHTML = originalText;
            }, 2000);
        }
    }).catch(() => {
        // Fallback for older browsers
        const input = document.createElement('input');
        input.value = url;
        document.body.appendChild(input);
        input.select();
        document.execCommand('copy');
        document.body.removeChild(input);
    });
}

// Mobile Menu Toggle
function initMobileMenu() {
    const menuToggle = document.getElementById('mobileMenuToggle');
    const navMenu = document.getElementById('navMenu');

    if (!menuToggle || !navMenu) return;

    menuToggle.addEventListener('click', () => {
        const isOpen = navMenu.classList.toggle('active');
        menuToggle.setAttribute('aria-expanded', isOpen);
    });

    // Close menu when clicking outside
    document.addEventListener('click', (e) => {
        if (!navMenu.contains(e.target) && !menuToggle.contains(e.target)) {
            navMenu.classList.remove('active');
            menuToggle.setAttribute('aria-expanded', 'false');
        }
    });

    // Close menu on window resize if open
    window.addEventListener('resize', () => {
        if (window.innerWidth > 768) {
            navMenu.classList.remove('active');
            menuToggle.setAttribute('aria-expanded', 'false');
        }
    });
}

// Call on page load
document.addEventListener('DOMContentLoaded', async () => {
    initMobileMenu();
    initSocialShare();
    await loadInstagramEmbed();

    // Fallback: If embed container is still hidden, try direct embed
    setTimeout(() => {
        const embedContainer = document.getElementById('instagramEmbed');
        if (embedContainer && embedContainer.style.display === 'none') {
            loadDirectInstagramEmbed();
        }
    }, 1000);
});

// ============================================
// COOKIE CONSENT (Google Consent Mode v2)
// ============================================
function initCookieConsent() {
    const KEY = 'f1wow_consent';
    // Own devices: open any page once with ?notrack=1 to leave them out of Analytics (?notrack=0 undoes it).
    const own = new URLSearchParams(location.search).get('notrack');
    if (own === '1') { localStorage.setItem('f1wow_notrack', '1'); window['ga-disable-G-HWLHEWCYP2'] = true; }
    if (own === '0') localStorage.removeItem('f1wow_notrack');
    const grantAll = () => {
        if (typeof gtag === 'function') {
            // The banner asks about analytics only, so ad consent stays denied.
            gtag('consent', 'update', { 'analytics_storage': 'granted' });
        }
    };
    const stored = localStorage.getItem(KEY);
    if (stored === 'granted') { grantAll(); return; }
    if (stored === 'denied') return;

    const banner = document.createElement('div');
    banner.className = 'cookie-banner';
    banner.setAttribute('role', 'dialog');
    banner.setAttribute('aria-label', 'Cookie consent');
    banner.innerHTML = `
        <p>We use analytics cookies to see how the site is used and improve it. See our <a href="privacy-policy.html">Privacy Policy</a>.</p>
        <div class="cookie-banner-actions">
            <button class="cookie-btn accept" id="cookieAccept">Accept</button>
            <button class="cookie-btn decline" id="cookieDecline">Essential only</button>
        </div>`;
    document.body.appendChild(banner);
    document.getElementById('cookieAccept').addEventListener('click', () => {
        localStorage.setItem(KEY, 'granted');
        grantAll();
        // The visit was sent before this click, without consent, so Analytics drops it. Send it again so the
        // visitor and their source (utm) count. If Google's tag is not loaded yet, its own first hit will count.
        if (window.google_tag_manager && window.google_tag_manager['G-HWLHEWCYP2']) gtag('event', 'page_view');
        banner.remove();
    });
    document.getElementById('cookieDecline').addEventListener('click', () => {
        localStorage.setItem(KEY, 'denied');
        banner.remove();
    });
}

document.addEventListener('DOMContentLoaded', initCookieConsent);

// ============================================
// GA4 CUSTOM EVENTS (fires only after cookie consent grants analytics)
// ============================================
function initAnalyticsEvents() {
    if (typeof gtag !== 'function') return;
    const track = (name, params) => { try { gtag('event', name, params || {}); } catch (e) {} };

    // Scroll depth: 25/50/75/90, once each
    const marks = [25, 50, 75, 90];
    const fired = new Set();
    let sdTicking = false;
    const onScrollDepth = () => {
        if (sdTicking) return;
        sdTicking = true;
        requestAnimationFrame(() => {
            const h = document.documentElement;
            const pct = Math.round((h.scrollTop + window.innerHeight) / h.scrollHeight * 100);
            marks.forEach(m => {
                if (pct >= m && !fired.has(m)) { fired.add(m); track('scroll_depth', { percent: m }); }
            });
            if (fired.size === marks.length) window.removeEventListener('scroll', onScrollDepth);
            sdTicking = false;
        });
    };
    window.addEventListener('scroll', onScrollDepth, { passive: true });

    // Clicks: shares, related stories, trending
    document.addEventListener('click', (e) => {
        const share = e.target.closest('.share-btn');
        if (share) track('share_click', { network: share.className.replace(/share-btn|\s/g, '') || 'copy' });
        const rel = e.target.closest('.related-card');
        if (rel) track('related_click', { target: rel.getAttribute('href') });
        const trend = e.target.closest('.trending-item');
        if (trend) track('trending_click', { target: trend.getAttribute('href') });
    });

    // Newsletter submits
    document.querySelectorAll('form').forEach(form => {
        form.addEventListener('submit', () => {
            if (form.querySelector('input[type="email"]')) track('newsletter_submit', { page: location.pathname });
        });
    });

    // Search usage (first keystroke per page view)
    const search = document.getElementById('searchInput');
    if (search) {
        let used = false;
        search.addEventListener('input', () => {
            if (!used) { used = true; track('search_used', {}); }
        });
    }
}

document.addEventListener('DOMContentLoaded', initAnalyticsEvents);


// ============================================
// LIVE PROFILE SEASON LOG (driver-*.html / team-*.html)
// Auto-detects the entity from the URL and replaces the static
// season-log table with freshly fetched, always-current data.
// results.json paginates at the result-entry level (not race level),
// so a single race's classified drivers can be split across two
// "race" objects sharing the same round number - must merge by round
// before aggregating, or teams get double-counted per-round rows.
// ============================================
async function fetchMergedSeasonResults() {
    const year = await resultsSeason();
    const LIMIT = 100;
    // The first page tells us how many pages exist; merging by round (below)
    // stitches together races that are split across page boundaries.
    const first = await cachedJson(`${API_BASE}/${year}/results.json?limit=${LIMIT}&offset=0`);
    const total = parseInt(first.MRData.total);
    const races = [...(first.MRData.RaceTable?.Races || [])];

    // One page at a time: firing every page in parallel trips Jolpica's per-second limit,
    // and one refused page used to throw the whole season back to the stale fallback.
    for (let offset = LIMIT; offset < total; offset += LIMIT) {
        const data = await cachedJson(`${API_BASE}/${year}/results.json?limit=${LIMIT}&offset=${offset}`);
        races.push(...(data.MRData.RaceTable?.Races || []));
    }

    const merged = new Map();
    races.forEach(r => {
        if (!merged.has(r.round)) {
            merged.set(r.round, { ...r, Results: [...r.Results] });
        } else {
            merged.get(r.round).Results.push(...r.Results);
        }
    });
    return Array.from(merged.values()).sort((a, b) => parseInt(a.round) - parseInt(b.round));
}

// Every sprint result of the season, paged like the race results (Jolpica caps limit at 100;
// 2026 has 132 sprint entries, so a single limit=200 request silently dropped the last sprints).
// Returns the usual MRData shape so callers can keep reading .MRData.RaceTable.Races.
async function fetchSeasonSprints() {
    const year = await resultsSeason();
    const LIMIT = 100, races = [];
    let total = Infinity;
    for (let offset = 0; offset < total; offset += LIMIT) {
        const data = await cachedJson(`${API_BASE}/${year}/sprint.json?limit=${LIMIT}&offset=${offset}`);
        total = parseInt(data.MRData.total);
        races.push(...(data.MRData.RaceTable?.Races || []));
    }
    const merged = new Map();
    races.forEach(r => {
        if (!merged.has(r.round)) merged.set(r.round, { ...r, SprintResults: [...r.SprintResults] });
        else merged.get(r.round).SprintResults.push(...r.SprintResults);
    });
    const list = Array.from(merged.values()).sort((a, b) => parseInt(a.round) - parseInt(b.round));
    return { MRData: { total: String(total), RaceTable: { season: String(year), Races: list } } };
}

async function initProfileSeasonLog() {
    const path = window.location.pathname;
    const driverMatch = path.match(/driver-([a-z0-9_]+)\.html/i);
    const teamMatch = path.match(/team-([a-z0-9_]+)\.html/i);
    if (!driverMatch && !teamMatch) return;
    const tbody = document.querySelector('.season-log-scroll tbody');
    if (!tbody) return;

    try {
        const races = await fetchMergedSeasonResults();
        let rows = '';

        // Injects the Wins / Podiums / Best / DNFs chip strip above the table.
        const injectLogChips = (items) => {
            const scroll = document.querySelector('.season-log-scroll');
            if (!scroll) return;
            const prev = scroll.previousElementSibling;
            if (prev && prev.classList.contains('log-chips')) prev.remove();
            const div = document.createElement('div');
            div.className = 'log-chips';
            div.innerHTML = items.map(it => `<div class="log-chip"><b>${it.n}</b><span>${it.label}</span></div>`).join('');
            scroll.parentNode.insertBefore(div, scroll);
        };
        // Copies the per-entity team colour from the hero onto the table card
        // so the accent rail / chip stripe matches the driver's/team's livery.
        const applyProfileLogAccent = () => {
            const hero = document.querySelector('.profile-hero');
            const scroll = document.querySelector('.season-log-scroll');
            if (hero && scroll) {
                const c = getComputedStyle(hero).getPropertyValue('--team').trim();
                if (c) scroll.style.setProperty('--team-accent', c);
            }
        };

        // A finish = classified AND running at the flag. Jolpica gives classified retirements a
        // position too (status "Retired"), so the status decides, not the position.
        const isFinish = x => /^\d+$/.test(x.positionText) && /^(Finished|Lapped|\+\d+ Laps?)$/.test(x.status);
        const notStarted = x => /Did not start|Withdrew/.test(x.status);
        const cellText = x => {
            if (isFinish(x)) return 'P' + x.positionText;
            if (notStarted(x)) return '<abbr title="Did not start">DNS</abbr>';
            if (x.status === 'Disqualified') return '<abbr title="Disqualified">DSQ</abbr>';
            return `<abbr title="${sanitizeHTML(x.status)}">DNF</abbr>` + (/^\d+$/.test(x.positionText) ? ` (P${x.positionText})` : '');
        };
        // Grand Prix + sprint points, so each row adds up to the official total
        const sprintPts = {};
        try {
            const sd = await fetchSeasonSprints();
            (sd?.MRData?.RaceTable?.Races || []).forEach(r => r.SprintResults.forEach(x => {
                sprintPts[r.round + '|' + x.Driver.driverId] = parseFloat(x.points);
            }));
        } catch (e) { /* no sprint data: GP points only */ }
        const fmtPts = n => String(Math.round(n * 10) / 10);

        if (driverMatch) {
            const driverId = driverMatch[1];
            let dnfs = 0, wins = 0, podiums = 0, best = null;
            races.forEach(r => {
                const label = r.Circuit?.Location?.locality || r.raceName.replace(' Grand Prix', '');
                const res = r.Results.find(x => x.Driver.driverId === driverId);
                if (!res) return;
                const fin = isFinish(res);
                const pos = parseInt(res.positionText, 10);
                let cls = 'standings-row';
                if (!fin) { cls += ' is-dnf'; if (!notStarted(res)) dnfs++; }
                else if (pos === 1) cls += ' is-win';
                else if (pos <= 3) cls += ' is-podium';
                else if (pos <= 10) cls += ' is-points';
                if (fin) { wins += pos === 1; podiums += pos <= 3; best = best === null ? pos : Math.min(best, pos); }
                const pts = parseFloat(res.points) + (sprintPts[r.round + '|' + driverId] || 0);
                rows += `<tr class="${cls}"><td>${r.round}</td><td>${sanitizeHTML(label)}</td><td>${cellText(res)}</td><td>${fmtPts(pts)}</td></tr>`;
            });
            injectLogChips([
                { n: wins, label: 'Wins' },
                { n: podiums, label: 'Podiums' },
                { n: best ? 'P' + best : '—', label: 'Best' },
                { n: dnfs, label: 'DNFs' }
            ]);
        } else if (teamMatch) {
            const teamId = teamMatch[1];
            let tWins = 0, tPodiums = 0, tBest = null, tDnf = 0;
            races.forEach(r => {
                const label = r.Circuit?.Location?.locality || r.raceName.replace(' Grand Prix', '');
                const cars = r.Results.filter(x => x.Constructor.constructorId === teamId);
                if (!cars.length) return;
                const pts = cars.reduce((sum, x) => sum + parseFloat(x.points) + (sprintPts[r.round + '|' + x.Driver.driverId] || 0), 0);
                const finishes = cars.filter(isFinish).map(x => parseInt(x.positionText, 10));
                tDnf += cars.filter(x => !isFinish(x) && !notStarted(x)).length;
                tWins += finishes.filter(p => p === 1).length;
                tPodiums += finishes.filter(p => p <= 3).length;
                const best = finishes.length ? Math.min(...finishes) : null;
                let cls = 'standings-row';
                if (best === null) cls += ' is-dnf';
                else if (best === 1) cls += ' is-win';
                else if (best <= 3) cls += ' is-podium';
                else if (best <= 10) cls += ' is-points';
                if (best !== null && (tBest === null || best < tBest)) tBest = best;
                const bestCell = best !== null ? 'P' + best : (cars.every(notStarted) ? 'DNS' : 'DNF');
                rows += `<tr class="${cls}"><td>${r.round}</td><td>${sanitizeHTML(label)}</td><td>${bestCell}</td><td>${fmtPts(pts)}</td></tr>`;
            });
            injectLogChips([
                { n: tWins, label: 'Wins' },
                { n: tPodiums, label: 'Podiums' },
                { n: tBest ? 'P' + tBest : '—', label: 'Best' },
                { n: tDnf, label: 'Retirements' }
            ]);
        }

        if (rows) {
            tbody.innerHTML = rows;
            const year = await resultsSeason();
            document.querySelectorAll('[data-log-season]').forEach(e => {
                if (e.textContent === String(year)) return;
                e.textContent = year;   // new season, page not rebuilt yet: last season's bar chart must not sit under this heading
                document.querySelectorAll('.log-bars').forEach(f => { f.hidden = true; });
            });
        }
        applyProfileLogAccent();
    } catch (e) {
        // static baked-in table (from last publish) remains as a fallback
    }
}

document.addEventListener('DOMContentLoaded', initProfileSeasonLog);

// Drivers/Teams lists and team line-ups are baked at publish time; refresh points,
// positions and order from the live standings so they never show last summer's numbers.
async function initLiveRosters() {
    const driverCards = [...document.querySelectorAll('a.roster-card[href^="driver-"], a.lineup-card[href^="driver-"]')];
    const teamCards = [...document.querySelectorAll('a.roster-card[href^="team-"]')];
    const idOf = (a, prefix) => decodeURIComponent(a.getAttribute('href').slice(prefix.length).replace(/\.html$/, ''));
    const setPts = (card, pts) => {
        const r = card.querySelector('.roster-pts');
        if (r && r.firstChild) r.firstChild.nodeValue = pts;
        const l = card.querySelector('.lineup-pts');
        if (l) l.textContent = pts + ' pts';
    };
    const apply = (cards, prefix, table, key) => {
        const byId = new Map(table.map(row => [row[key], row]));
        cards.forEach(card => {
            const row = byId.get(idOf(card, prefix));
            if (!row) return;
            setPts(card, row.points);
            const pos = card.querySelector('.roster-pos');
            if (pos) pos.textContent = row.position;
            card.dataset.pos = row.position;
        });
        const grid = cards[0] && cards[0].closest('.roster-grid');
        if (grid) {
            [...grid.querySelectorAll('a.roster-card')]
                .sort((a, b) => (parseInt(a.dataset.pos) || 99) - (parseInt(b.dataset.pos) || 99))
                .forEach(c => grid.appendChild(c));
        }
    };
    try {
        if (driverCards.length) {
            const d = await cachedJson(`${API_BASE}/${await resultsSeason()}/driverstandings.json`);
            const rows = (d?.MRData?.StandingsTable?.StandingsLists?.[0]?.DriverStandings || [])
                .map(x => ({ id: x.Driver.driverId, position: x.position, points: x.points }));
            apply(driverCards, 'driver-', rows, 'id');
        }
        if (teamCards.length) {
            const t = await cachedJson(`${API_BASE}/${await resultsSeason()}/constructorstandings.json`);
            const rows = (t?.MRData?.StandingsTable?.StandingsLists?.[0]?.ConstructorStandings || [])
                .map(x => ({ id: x.Constructor.constructorId, position: x.position, points: x.points }));
            apply(teamCards, 'team-', rows, 'id');
        }
    } catch (e) {
        // baked numbers from the last publish remain
    }
}
document.addEventListener('DOMContentLoaded', initLiveRosters);
