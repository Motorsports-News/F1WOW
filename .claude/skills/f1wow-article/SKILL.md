---
name: f1wow-article
description: Research, write, chart, preview and publish an F1wow News article (race report, qualifying, explainer, stat attack, news) on f1wownews.com. Use whenever the user asks for an article, a story about a race/qualifying/driver/team, stats for an event, or says "make it a skill for articles". Covers data research (Jolpica + web), stat computation, the article_kit generator, charts, homepage lead visual, publish, deploy verification, and the owner's standing preferences.
---

# F1wow article skill

**Living document.** After EVERY article, update this file with anything new you learned: a new chart helper, a
trap, a preference the owner stated, a fact source that worked or failed. Add a dated line to the Changelog at the
bottom. If a rule here is contradicted by the owner, the owner wins — update the rule.

Supersedes `.claude/skills/article.md`, `f1wow-article-guide.md`, `f1wow-article-template.md` and the old parts of
`ARTICLE_GUIDE.md` (those still mention emoji icons in H2s and category pills, which are now banned).

## 0. Owner's standing preferences (never re-ask)
- Talks in English/Hinglish; wants concise replies and a **local preview link** to click, every time.
- **Never push without the explicit word "push"** (or equivalent). Show the local URL, describe what changed, wait.
  The permission system blocks pushes that were not approved.
- **No "Sources" block** at the end of articles. Inline attribution in prose is fine ("PlanetF1 estimates…").
- Wants articles **visually attractive**: at least 2 charts/graphics per article. A text-only article is not done.
- Wants every article to appear on the homepage **with a visual** (set `visualSelector` — never ship `"visual": false`
  for a lead story; the owner noticed and asked to fix it).
- Substantial length (600–1,200 words), verified facts, no invented quotes.
- Times for the owner in **IST**. Race weekend session times: Abu Dhabi race 17:00 local = 13:00 UTC = 18:30 IST.

## 1. Research (data first, then colour)
1. **Jolpica API** (`https://api.jolpi.ca/ergast/f1/2026/...`): results, qualifying, standings, schedule. Exact numbers come from here.
   - Rate limit ~4 req/s burst and ~500/hr. Use `time.sleep(0.7)` between calls, retry with back-off, and cache
     to `scripts/scratch-*.json`. A long session of research CAN exhaust the hourly limit (it did on 2026-12-06):
     if calls start failing, slow to 1.5 s and fetch only what is missing.
   - Fresh sessions (qualifying/race) appear in Jolpica a few hours after the session. Until then use web reports,
     label derived numbers as derived, and re-check once Jolpica has them (it confirmed our derived quali times on 2026-12-06).
   - `results.json` paginates at the result-entry level: merge by round before counting.
   - Driver career: `/drivers/{id}/results.json` and `/qualifying.json` (paginate). Missing rounds in a driver's log
     usually mean an absence (e.g. Hadjar's wrist injury, rounds 12–14) — search why before charting.
2. **Web** (WebSearch/WebFetch): session colour, quotes, incidents, context. Google results pages cannot be fetched;
   Formula1.com results pages are empty until published; Autosport live text, GPblog "volledige uitslag", PlanetF1
   results and Ouest-France live work well. nytimes.com is blocked.
3. **Compute history yourself** — never trust a single outlet's record claim. Pattern:
   `scripts/scratch-hadjar-stats.py` (all poles since 1950: grid 1 before 2003, quali P1 from 2003; youngest
   first-time polesitter; starts before first pole; national polesitters; team poles; distinct polesitters per season).
   It caught Ouest-France saying "1983" when the data says 1984.
4. **Championship scenarios**: `scripts/scratch-finale-stakes.py` — adjacent gaps vs max points (25 per driver,
   43 per team with no sprint/fastest lap), tie-break by countback (wins, then 2nds, …). Hand-check every
   "needs X points" sentence; two were wrong on first draft (2026-12-06).
5. Save a research note: `scripts/scratch-<topic>-research.md` (facts + source URLs). Untracked.

6. **Rules / regulation stories: originals only.** Numbers come from the FIA rulebook PDFs (index: https://www.fia.com/regulation/category/110)
   or Formula1.com; media only as a cross-check. Compare the old and the new issue article by article.
   - PDF text extraction loses strikethrough: "3000MJ/h 3150MJ/h" is old then new. Render the page and look before trusting a value.
   - Read the "approved changes for future years" appendices too (2027: C7 and B5). They showed that 290 km is for 2027 only.
   - If a figure is not public (2027 speed fade = FIA-F1-DOC-111), say so in the article. Never draw or guess it.

## 2. Writing rules
- One angle, in the H1 and standfirst. Intro = dateline (`ABU DHABI, December 5 —`) + the whole story in 3 sentences.
- H2s: plain words, **no emoji, no icons**. Category in the hero is plain red text (CSS handles it).
- Numbers carry the story. Data exact; colour verified or attributed; never invent quotes.
- 3–6 internal links in prose (championship.html, race-hub.html, driver-*.html, earlier related articles).
- Explain jargon for newcomers in one clause (e.g. countback, ATR, CFD).
- Open with one concrete number a fan can feel ("11 seconds of battery, now 15"), then explain why.
- Label our own sums "our calculation" and say what they leave out.
- Scope every claim: race, Sprint or qualifying; normal lap or any lap; "up to" for an allowance; this year only or for good.
- No "every change" / "all" unless the list is complete. An aim or an inference is not a fact: write "the aim is", or attribute it.
- Before writing "X needs Y", work the tie-break both ways.

## 3. Build the page — `scripts/article_kit.py`
Write a small generator `scripts/gen-<slug-ish>.py` that uses the kit (see `scripts/scratch-kit-test.py` for a
working example of every component):

```python
import sys; sys.path.insert(0, 'E:/Insta/scripts')
import article_kit as K
a = K.Article('new-slug-2026.html')            # clones the Hadjar article shell (header, footer, share, CSS)
a.meta(title='≤60 chars, search phrase first', h1='Plain-text headline for JSON-LD',
       desc='150–160 chars', date='YYYY-MM-DD', crumb='Breadcrumb name', event='2026 X Grand Prix')
a.accent('#5B8FE0')                            # story colour (team colour lifted for contrast on near-black)
a.css(K.CHART_CSS)                             # if using reach / line_chart / butterfly
a.body(K.hero(...) + K.intro(...) + K.stat_slate(...) + K.career_strip(...)
       + K.section('H2', 'paragraph', K.gap_table(...), K.note('...')) + ... + K.end_content())
a.related([(slug, label, title)] * 4).share('Share sentence').js(K.COUNTDOWN_JS + K.STRIP_JS).write()
K.add_to_manifest({...})                       # articles.json entry (see §4)
```

Components (all static, readable without JS, role=img + aria-label):
| Helper | Use it for |
|---|---|
| `stat_slate(label, big, sub, facts)` | headline number: pole time, winning margin |
| `career_strip(starts, …)` | every race of a career; kinds '', podium, win, absent (dotted), pole |
| `gap_table(rows, caption)` | quali/race order with gap bars in team colours |
| `bar_list(rows, …)` | ranked records: youngest polesitters, waits, national counts (highlight = `is-hi`) |
| `reach(rows, lo, hi, step, add, mark=…)` | championship fights: points now + max reachable |
| `line_chart(series, labels, ymax, ystep, aria, annotate=…)` | season progression of two or more teams/drivers |
| `butterfly(rows)` | two opposing measures per position (prize money vs wind tunnel) |
| `lights_out(utc, label, fallback, grid_line)` + `COUNTDOWN_JS` | countdown to the next session |

**Explainer pattern (owner approved 2027-01-01: "article is good").** Reference: `scripts/gen-rules-2027.py`. Order that worked:
hook number -> labelled car diagram with a season switch -> stacked split bars -> one press-to-run comparison in real time -> line chart of
the rule -> lap strip -> one table with a link to the official document per row -> what stays the same -> what comes next.
- Every interactive shows its full answer without JS and without a click. Motion starts only when the reader presses a button.
- Diagrams are our own SVG, marked "simplified, not to scale". Parts carry numbers that match the cards below.
- Keep facts in `data/<topic>-facts.json` with source URLs, and write `scripts/verify-<topic>.py` that checks the facts against the originals
  AND flags any number with a unit in the finished article that is not on the allowed list.
- `K.section()` wraps only blocks that do not start with `<`: put `<p>` around a paragraph that starts with a tag.
- The shared article CSS recolours `strong`: inside coloured bars set the text colour with `.article-section .x strong`, then check contrast.

Kit guardrails on `write()`: emoji in headings, markdown `**`, missing slug in head → assertion error.
Older one-off generators (`gen-hadjar-pole.py`, `gen-finale-stakes.py` + `finale_charts.py`) remain as references.

## 4. articles.json entry
`slug, title (≤60, SEO), featuredTitle (homepage headline), excerpt (~25–35 words, ends on the hook), date,
category (race | news | technical), label (Qualifying, Race Report, Explainer, Stat Attack…), driver, event,
visualSelector (CSS selector of the chart to crop for the homepage, e.g. '#careerStrip' or 'figure.duel'),
visualAlt (real description of that chart)`. The generator picks lists/tables badly on its own — always set
`visualSelector`. Never set `"visual": false` on a story that will lead the homepage.

## 5. Preview → publish
1. `python server.py` (background; it dies between sessions — check `curl localhost:8000` first). Never `python -m http.server`.
2. `node scripts/gen-lead-visuals.js <slug>.html` (needs the server) → `images/lead/<slug>.jpg`. Check the image.
3. `npm run publish` → homepage lead/secondary/latest, stories.html, category pages, OG cards, sitemap.
4. Screenshot desktop 1366 + mobile 390 (`node scripts/scratch-shot-one.js <page> <out.png> <w> <h> [full]`), look
   at every chart, and run an overflow check (no label outside the viewport on 390). Fix before showing the owner.
4b. `npm run check` (broken links/images, cache-bust versions, sitemap, stats) must print 0 errors.
4c. **Independent fact-check, every article:** a second, read-only agent that gets the page and the primary sources but NOT the generator,
   facts file or verifier. Ask for wrong numbers and for overclaims. On 2027-01-01 all numbers passed and 10 sentences still needed fixing.
   Confirm its key findings in the source yourself, fix, then re-run verifier, publish, check and screenshots.
4d. If the story changes an older article, correct that article in the same batch with a dated "Updated" note (pre-season guide, 2027-01-01).
5. Give the owner: local article URL + homepage URL + a short list of what's in it + anything derived/unverified.
6. On "push": `git add -u` + the new files explicitly (`<slug>.html`, `og-<slug>.jpg`, `images/lead/<slug>.jpg`,
   generator) — never scratch files, PRODUCTION_AUDIT, CLAUDE.md. Commit with the attribution trailer, push,
   then poll the live URL until 200 and confirm the homepage references the new slug.
7. Append a dated entry to `PRODUCTION_AUDIT_2026-07-18.md` (untracked) and update this skill's changelog.

## 6. Traps (hard-won)
- **Every race fact comes from data/api/2026/ (official results), never from memory or a model's recollection.** The 2026-12-18 audit
  of the 38 older articles found invented race details (a wrong pole sitter, whole top-10 tables with drivers who never started, wrong
  teams, a "debut pole" for a second-season driver, "five in a row" that was four, retirements shown as finishes, quotes nobody said).
  Rules: (1) build result/grid/gap/points tables programmatically from data/api, never type them; (2) a direct quote needs a source you
  opened - no source, no quote; (3) check titles/meta for the same claims as the body; (4) "fastest lap" earns no point since 2025;
  (5) after writing, run an independent fact-check pass (a second agent, read-only) before asking the owner to push.
- **NEVER publish a stat that was not checked against a second source** (2026-12-12: owner was embarrassed by wrong
  head-to-head numbers — Kimi "8 poles", "0 DNF"). Rules learnt:
  - Pole = official credit: a fastest qualifier with a grid penalty loses it to the P1 starter (Las Vegas 2026 ->
    Verstappen). Never count sprint poles. Never use "qualifying P1" alone.
  - Retirement = race status, not position: Jolpica gives classified retirements a number (status "Retired").
  - Jolpica history has errors (Sainz Brazil 2015 DNS marked Retired, Norris Mexico 2019 start marked Withdrew,
    withdrawn entries missing). Career totals come from data/career-reference.json (official stats via Wikipedia).
  - After every race `npm run compare-data` runs verify-compare-data.py and stops on any mismatch; also re-check
    round results against OpenF1 session_result (done 2026-12-12: 960 values + 6 sprint weekends, 0 real mismatches).
- **Jolpica can be down for days** (Cloudflare 530 / error 1033 after Abu Dhabi 2026). Then: race data from **OpenF1**
  (`https://api.openf1.org/v1/` — sessions?meeting_key=, session_result, championship_drivers/teams, position, laps,
  stints, race_control; no key needed). Rebuild the site's mirror with
  `WINNER_MS=<race ms> python scripts/build-api-snapshot.py --openf1 <round>:<race session_key>` — it fills the missing
  round from OpenF1 in Jolpica format, recomputes standings and checks driver points against OpenF1. script.js
  `cachedJson()` serves `data/api/` whenever Jolpica fails, so standings/graph/hub/calculator stay current. When Jolpica
  is back, run `npm run compare-data` again (snapshot + head-to-head from official data).
- OpenF1 stint `lap_start` of stint N+1 = the pit lap (matched Sky's laps). Lap chart = position at each lap's end
  (position feed + lap timing); fine for a chart, but attribute exact pass laps to a written report.
- Wide SVG charts on phones: don't shrink 720px charts to 350px (text becomes ~6px). Give the figure
  `overflow-x:auto` and the svg `min-width:620px` under 600px, and say "swipe" in the note.
- `gen-lead-visuals.js` hides `.note` elements: SVG annotation text must use another class (`ann`) or it vanishes
  from the homepage image.
- **Season-complete snapshot mode (2026-12-20):** data/api/meta.json has `year` and `complete` (written by build-api-snapshot.py). When `complete` is true for CURRENT_YEAR, script.js `cachedJson` serves the snapshot first and makes no Jolpica calls (standings page was doing ~8). In 2027 the year no longer matches, so the live API is used again automatically; after each 2027 race rebuild the snapshot.
- **After every race** also refresh the head-to-head tool: `npm run compare-data` (rebuilds data/compare-2026.json + the static teammate table in compare.html; ~170 API calls, cached per run). Jolpica's driver-scoped `qualifying/1` filter is unreliable (returned all of Hadjar's quali results) and `drivers/{id}/driverStandings` returns 400 — count poles from the global `qualifying/1` list and titles from per-season champions.
- SEO head: `<title>` ≤60 chars (before " - F1wow News"), description ≤160, and `article:published_time` = JSON-LD datePublished = visible date. Cloning a shell copied the old article's published_time (Sep 5) into two December articles — article_kit.meta() now sets it and asserts lengths. Fix existing pages with `scripts/fix-seo-meta.py`. Kit smoke test writes `scratch-kit-test.html` in the site root: DELETE it before `npm run publish` or it lands in the sitemap.
- Share card (og-<slug>.jpg) is built by `scripts/gen-og-cards.py` during `npm run publish`: headline (uppercase, Bahnschrift Bold Condensed) on the left, the article's `images/lead/<slug>.jpg` chart on the right. So the lead visual must exist BEFORE `npm run publish`, or the card falls back to text-only. Apps cache previews per URL: to force a fresh preview on an already-shared link, share `<url>?v=2`.
- Any styles.css / script.js change → bump `?v=` in ALL html files (sed), including new untracked pages.
- Python `str.replace('', x)` with an empty search string corrupts the whole file (styles.css became 100 MB on
  2026-12-05). Always assert the slice/search string is non-empty and matches exactly N times before replacing.
- Bash heredocs break on quotes/template literals: write patch scripts with the Write tool, then run them.
- Older article templates carry inline `<style>` that overrides styles.css — site-wide fixes need a `main` prefix
  for specificity (share buttons, 2026-12-06).
- Homepage lead without a visual renders as a narrow text column — always provide one.

## Changelog
- 2027-01-01 - F1 2027 engine rules explainer: originals-only research, PDF strikethrough trap, explainer pattern, facts + verifier files,
  mandatory independent fact-check, scoped wording rules. Owner: keep updating this skill as article style and content improve.
- 2026-12-18 — Season review (scripts/gen-season-review-2026.py): ALL numbers derived from data/api/2026 with asserts against official standings,
  title-clinch round computed (strict lead > points left incl. sprints). New #winStrip CSS tile chart. Trap: an apostrophe in a Python
  single-quoted excerpt broke the generator; the excerpt wrongly said 'one point short of McLaren' (Red Bull finished AHEAD) - re-read every
  excerpt/standfirst against the table. check-site only sees git-tracked files: `git add` new files before `npm run check`.
- 2026-12-08 — Abu Dhabi race report (Verstappen win, Red Bull P3 by 1 pt after Norris penalty) built with Jolpica down:
  OpenF1 + build-api-snapshot.py; new custom charts (lap chart, diverging points-gap bars) in gen-abu-dhabi-race-2026.py.
- 2026-12-06 — Added compare.html (driver head-to-head) + `npm run compare-data` post-race step.
- 2026-12-06 — SEO audit: fixed wrong published_time + over-long titles/descriptions on the two new articles; kit now enforces them.
- 2026-12-06 — Share cards redesigned: condensed headline + article chart (owner: "thumbnail is just write up").
- 2026-12-06 — Skill created from the Hadjar pole article (b8f694e) and the Abu Dhabi finale explainer (dcaeae5, b7e6ea5).
  Added article_kit.py (shell clone + all chart helpers), owner preferences, Jolpica rate-limit notes, share-button fix.
- 2027-01-02 - **Homepage lead picture must be short: at most about 1080x610.** It sits in the same section as the car, so a tall chart pushes the
  car off the first screen (owner noticed). For a long chart, wrap its top part in its own div and point `visualSelector` at that (`#dealsTop` in
  gen-grid-2027.py). After `npm run publish`, open the homepage at 1366x768 and check that the car track is visible without scrolling.
- 2027-01-02 - Contracts: read the whole Formula1.com analysis, not only the announcement (Bearman's reported 2028 was in the analysis). Mark
  "reported" apart from "stated", and say "length not published" only after checking both.
