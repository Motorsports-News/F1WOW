# scripts/

Build and maintenance tools for the F1wow News site. The site itself is plain static HTML on GitHub Pages;
these scripts generate or check parts of it. Run everything from the repository root.

## Every day

| Command | What it does |
|---|---|
| `npm run publish` | Rebuild the homepage front page, `stories.html`, category pages, `data.json`, share images (OG cards) and `sitemap.xml` after adding an article. |
| `npm run check` | Safety check before every push: broken links/images, cache-bust versions, sitemap, head-to-head stats. |
| `npm run compare-data` | After every race: refresh the API mirror (`data/api/`), head-to-head data, driver career tiles and season logs, then verify the stats. |
| `python server.py` | Local preview on http://localhost:8000 (do not use `http.server`, it caches). |

## Active scripts

| Script | Purpose |
|---|---|
| `build-home.js` | Homepage lead/secondary/latest lists, `stories.html`, category pages, `data.json`. Owns the `<!-- BUILD:* -->` regions. |
| `gen-og-cards.py`, `gen-og-card.py` | Share images (`og-<slug>.jpg`) from each article's headline and lead chart. |
| `gen-lead-visuals.js` | Crops an article's chart into `images/lead/<slug>.jpg` for the homepage lead story. Needs `python server.py` running. |
| `build-feeds.py` | Rebuilds `sitemap.xml` (real change dates, kept in `data/page-dates.json`), `news-sitemap.xml` and `feed.xml`. |
| `article_kit.py`, `finale_charts.py` | Toolkit for writing an article (see `.claude/skills/f1wow-article/SKILL.md`). |
| `gen-abu-dhabi-race-2026.py`, `gen-finale-stakes.py`, `gen-hadjar-pole.py` | Worked examples of the article kit; copy one to start a new article. |
| `fix-seo-meta.py` | Correct titles, descriptions and dates of existing articles in place. |
| `build-api-snapshot.py` | Static mirror of the Jolpica endpoints in `data/api/`; the site falls back to it when Jolpica is down. |
| `build-compare-data.py`, `verify-compare-data.py` | Head-to-head data and its independent check. Career reference numbers live in `data/career-reference.json`. |
| `build-profile-stats.py`, `build-season-logs.py` | Driver and team profile tiles and season tables, built from the verified data. |
| `gen-circuit.py`, `gen-circuit-card.js` | Circuit guide pages (`circuit-<country>.html`) and their link pictures. Words and official numbers: `circuit_pages.py`; map and corner speeds: `circuit_geo.py`; the real pole lap: `build-circuit-data.py` (Bahrain: `build-sakhir-data.py`). `--fetch` refreshes the winners. New page: add the lap data, one entry in `circuit_pages.py`, one in `GUIDE` of `gen-calendar-page.py`. |
| `gen-calendar-2027.py` | The 2027 calendar on `calendar.html` and `data/calendar-2027.json`. |
| `check-site.py` | The pre-push site check (`npm run check`). |
| `apply-hero-car.py` | One-time script that installed the homepage car band; source in `hero/`. |
| `gen-championship-calculator-page.py`, `gen-points-system.py`, `gen-silly-season.py` | Generators for the calculator, points-system and silly-season pages. Pages are now maintained by hand; re-running overwrites them. |
| `verify-championship-api-assumptions.js` | Manual check that the Jolpica API still matches what the calculator expects. |

## Folders

- `hero/` — source of the homepage car drawing and its design variants (generated previews are ignored).
- `archive/articles/` — one-off scripts that produced individual old articles. Kept for reference; not needed to run the site.
- `archive/pages/` — one-time generators for page templates (profiles, legal pages, race hub, watch pages, compare page shell).
- `tests/` — calculator tests.
- `scratch*` (ignored, local only) — screenshots, caches and experiments produced while working.

## Rules of thumb

- Never edit inside `<!-- BUILD:*:START/END -->` markers; the builders own them.
- Any change to `styles.css` or `script.js` means bumping `?v=` in **all** HTML files; `npm run check` flags a mismatch.
- Stats shown on the site must be verified against a second source before publishing (`verify-compare-data.py`).

## New season
Everything follows one number: `CURRENT_YEAR` in `script.js`. The Python builders read it through `season.py`.
1. Any time before: `python scripts/rehearse-season.py 1` and `... 5` (throwaway copy, simulated results, no network). Both must say ALL PASSED.
2. Race week of round 1: set `CURRENT_YEAR`, bump `script.js?v=` in every HTML file, run `python scripts/build-api-snapshot.py` (writes the schedule), `npm run check`, publish.
   Countdown and Race Hub move to the new season. Standings, graph, calculator and profiles keep last season's final numbers, labelled with that year.
3. After round 1: add the official pole sitter to `POLES` in `verify-compare-data.py` (from F1.com, not from our data), then `npm run compare-data`, `npm run publish`, `npm run check`.
   The run stops if a driver has no verified career totals: add them to `REFERENCE` and to `data/career-reference.json` from two sources.
   `TODO ... no card for X` means a new driver needs a profile page.
4. `node scripts/test-season-rollover.js` (folder served on port 8010) checks the pages in a browser.
