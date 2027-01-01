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
| `generate-sitemap.js` | Rebuilds `sitemap.xml`. |
| `article_kit.py`, `finale_charts.py` | Toolkit for writing an article (see `.claude/skills/f1wow-article/SKILL.md`). |
| `gen-abu-dhabi-race-2026.py`, `gen-finale-stakes.py`, `gen-hadjar-pole.py` | Worked examples of the article kit; copy one to start a new article. |
| `fix-seo-meta.py` | Correct titles, descriptions and dates of existing articles in place. |
| `build-api-snapshot.py` | Static mirror of the Jolpica endpoints in `data/api/`; the site falls back to it when Jolpica is down. |
| `build-compare-data.py`, `verify-compare-data.py` | Head-to-head data and its independent check. Career reference numbers live in `data/career-reference.json`. |
| `build-profile-stats.py`, `build-season-logs.py` | Driver and team profile tiles and season tables, built from the verified data. |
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
1. In race week of round 1, set `CURRENT_YEAR` in `script.js` to the new year and bump `script.js?v=` in every HTML file.
   Until that season has a race result, standings, graph, calculator and profiles keep showing last season's final numbers, labelled with that year.
2. Test before and after: serve the folder on port 8010 and run `node scripts/test-season-rollover.js` (2026 as now, 2027 before and after round 1, API down).
3. Still tied to 2026 and to be moved before round 1: the Python builders (`YEAR`, `data/compare-2026.json`), page titles and descriptions, the calendar page and the homepage season block.
