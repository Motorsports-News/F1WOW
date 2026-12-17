# F1wow News

Independent Formula 1 news and analysis site: race reports, explainers, live standings, a championship
calculator and a driver head-to-head tool. Plain static HTML, CSS and JavaScript on GitHub Pages, no framework.

**Live site:** https://f1wownews.com/ (every push to `main` deploys in 1–2 minutes)

## How the site works

- **Pages are hand-written static HTML.** The file path is the web address (`abu-dhabi-gp-2026-race-report-....html`
  is `f1wownews.com/abu-dhabi-gp-2026-race-report-....html`), so pages stay at the repository root. Do not rename or
  move them: Google, social shares and bookmarks use these addresses.
- **One shared `styles.css` and `script.js`.** Both are linked with a `?v=` cache-bust version; changing either means
  bumping the version in every HTML page (`npm run check` flags a mismatch).
- **Live data** comes from the [Jolpica F1 API](https://api.jolpi.ca). If it is down, `script.js` falls back to a
  static mirror kept in `data/api/`, rebuilt after every race.
- **Share images** (`og-*.jpg`) stay at the root because social apps have cached those addresses.

## Folders

| Path | Contents |
|---|---|
| `*.html` (root) | Pages and articles |
| `styles.css`, `script.js` | Shared styling and behaviour |
| `js/` | Page-specific scripts: head-to-head, championship calculator, homepage tracker, newsletter |
| `data/` | Generated data: head-to-head (`compare-2026.json`), career reference, 2027 calendar, API mirror (`data/api/`) |
| `images/` | Images used by pages, including the homepage lead visuals (`images/lead/`) |
| `api/` | Newsletter serverless function (Vercel, optional) |
| `scripts/` | Build and check tools. See [`scripts/README.md`](scripts/README.md) |
| `docs/` | Design notes and plans |
| `articles.json`, `data.json`, `sitemap.xml` | Article list, generated site data, sitemap (built by `npm run publish`) |

## Everyday commands

```bash
python server.py            # local preview at http://localhost:8000 (no-cache; do not use http.server)
npm run publish             # after adding an article: homepage, archive, share images, sitemap
npm run compare-data        # after every race: API mirror, head-to-head, profile stats, season logs, stats check
npm run check               # before every push: links, images, cache-bust versions, sitemap, stats
```

## Adding an article

1. Start from the article skill: `.claude/skills/f1wow-article/SKILL.md` (research, `scripts/article_kit.py`, preview).
2. Add an entry to `articles.json`, then run `npm run publish`.
3. Preview locally, run `npm run check`, then commit and push to `main`.

Never edit inside `<!-- BUILD:*:START/END -->` markers; the builders own those regions.

## Principles

- Every statistic is verified against a second source before it is published.
- Times shown to readers are in IST where relevant; no emoji in headings, no glow effects, no "live" labels on
  animations that are not live data.
- Design identity: F1 red `#E10600` on near-black, Barlow Condensed and Chakra Petch.

## Credits and licence

All F1-related names and marks belong to their respective owners; this is an unofficial fan site.
Early hero car icon: [game-icons.net](https://game-icons.net) (CC BY 3.0); the current car is an original drawing.

Instagram: [@f1wow](https://instagram.com/f1wow)
