# CLAUDE.md

## Research question

When countries adopt the euro, **when** and **by how much** do their 10-year government
bond spreads over the German Bund narrow?

## Hypotheses

- **H1 (author's prior, pre-registered — never rewrite):** spreads narrow gradually between
  the formal adoption decision and euro entry.
- **H2 (rival):** most of the narrowing happens before the formal decision.
- **H3:** countries with higher pre-entry exchange-rate volatility against the euro
  (measured standard deviation) see larger narrowing.

## Planned charts (not built yet)

- **Chart A:** 10-year spreads vs Germany for AT, BE, ES, FI, FR, IE, IT, NL, PT,
  from 1999-01 to the latest month. Supplementary panel from 1995.
  LU excluded (proxied by private-sector bonds until May 2010).
- **Chart B:** event window, entry month = 0, months -24 to +23 (provisional; see Data policy).

| Country | Formal decision | Euro entry |
|---|---|---|
| GR | 2000-06-19 | 2001-01-01 |
| SI | 2006-07-11 | 2007-01-01 |
| CY, MT | 2007-07-10 | 2008-01-01 |
| SK | 2008-07-08 | 2009-01-01 |
| LV | 2013-07-09 | 2014-01-01 |
| LT | 2014-07-23 (verified: Council Decision 2014/509/EU, OJ L 228) | 2015-01-01 |
| HR | 2022-07-12 | 2023-01-01 |
| BG | 2025-07-08 | 2026-01-01 (post-entry window runs to the latest month) |

EE excluded: no comparable 10-year government bond series.

**Comparison groups**
1. Median of the nine Chart A countries.
2. Median of non-adopters PL, CZ, HU. For GR only, use DK, SE, GB instead.

Exploratory charts also show alternative groups, to see whether a reading depends on the
choice of comparator: PL, CZ, HU plus RO; and the median of later joiners that entered
earlier. A group median is shown only for months where every member has a value.

**Approach:** descriptive and chart-based. Formal tests are not the goal at this stage.

## Data policy (decided in Issue #5)

- Collect and keep the **full history** of every series; do not cut data to a window.
- Chart the full range first. Analysis windows are chosen later and may be narrowed.
- Milestones (EU accession, ERM II entry, convergence report, Council decision, euro entry)
  live in `reference/milestones.csv`, each with a status: `verified` (official source
  quoted), `project_spec` (from this spec, not yet checked) or `unverified` (no date).
  Never add a date that has not been checked; leave it empty and mark it `unverified`.

## Reading rules for the descriptive analysis (Issue #9)

Written on 2027-01-01, **before** any number in the analysis was computed. The author and
Claude had already seen the exploratory full-range charts (Issue #5), so these rules are
not blind to the data; they are fixed here so they are not tuned to the results.

1. **Masking.** Every month inside a run of 3+ identical monthly yield values is treated as
   missing ("no market price") for every country, including Germany and the comparison
   countries. Original values are kept for an appendix comparison. Nothing is filled.
2. **Window.** Main window: months -60 to +24 relative to the euro-entry month (0).
   Full-range charts stay as the appendix.
3. **Anchors.** The spread at an anchor month is the mean of the non-missing months within
   +/-2 months of it; if none, the anchor is missing. Anchors: -60 (start), ERM II entry
   (only if inside the window), convergence report, Council decision, 0 (entry), +24.
4. **Inclusion.** A country enters the H1/H2 comparison only if the start, Council
   decision and entry anchors all exist after masking. Window coverage (share of
   non-missing months) is reported, not used as a cut-off.
5. **H1/H2 reading.** Total narrowing N = S(start) - S(entry); narrowing before the
   decision B = S(start) - S(decision); share = B / N. If N <= 0: "no narrowing".
   If share > 0.5: "more before the decision" (leans H2); otherwise "more between the
   decision and entry" (leans H1). Shares can fall outside 0-1 when spreads move in
   opposite directions across phases; they are reported as they are.
6. **Measures.** Main: spread vs Bund. Robustness: spread minus the founding-member
   median, and minus the non-adopter median (PL, CZ, HU; DK, SE, GB for GR); and all of
   these with unmasked data.
7. **H3.** FX volatility = annualised standard deviation (x sqrt(252)) of daily log changes
   of the national currency per euro over the 24 months before entry. Plotted against N
   for included countries. Currencies with near-zero volatility (below 1% annualised) are
   marked as near-fixed (a data-based flag, not a claim about the legal regime). A
   Spearman rank correlation is shown as a reference value only; no test.

## Data quality (found in Issue #7)

- Some convergence yields stay **unchanged for months** (e.g. LT 0.16% from 2020-07 to
  2022-10, BG 3.93% from 2024-02). While the Bund moves, this produces artificial spread
  moves, including negative spreads. `outputs/tables/stale_runs.csv` lists every run of
  3+ identical months; charts shade them. Official explanations, where found, are in
  `reference/data_quality_notes.csv` (e.g. ECB: BG benchmark bond not traded since
  10 January 2024). Eurostat data are identical, so they are no cross-check.
- Treat stale periods as "no market price observed" candidates; do not drop or fill them
  without a decision by the author.

## Data

- Primary: ECB Data API, dataset `IRS` (long-term interest rates, monthly).
  Germany: `IRS.M.DE.L.L40.CI.0000.EUR.N.Z`. Other keys must be found via the API, never guessed.
- Fallback: Eurostat `irt_lt_mcby_m`.
- FX for H3: ECB `EXR` (daily).
- Series may be split at entry (national currency vs EUR). Report splice month, overlap and
  level jumps; never splice silently.
- Raw downloads go to `data/raw/` (git-ignored) with retrieval date and URL. Never fill gaps.
- If data is unavailable or differs from this spec, stop and report. Do not fill in by guessing.

## Layout

- `src/euro_adoption_spreads/`: package code
- `tests/`: pytest tests (must run without network access)
- `reference/`: hand-maintained reference tables (milestones), committed
- `outputs/tables/`: committed summary tables
- `outputs/figures/exploratory/`: committed exploratory charts

Pipeline: `uv run python -m euro_adoption_spreads.check_data` (download + tables), then
`uv run python -m euro_adoption_spreads.explore` (exploratory charts), then
`uv run python -m euro_adoption_spreads.analyze` (Issue #9 tables and charts), then
`uv run python -m euro_adoption_spreads.report_figures` (report figures and tables).
Extra exploratory charts (3-month centred moving averages, not used in the report):
`uv run python -m euro_adoption_spreads.normalized_time` (decision or ERM II entry = 0,
euro entry = 100) and `uv run python -m euro_adoption_spreads.smoothed` (event time and
per-country grids with ERM II and Council decision marked).
The research report is in `report/report_en.md` and `report/report_ja.md`.

## Commands

```
uv sync
uv run ruff format .
uv run ruff check .
uv run pytest
```

`[tool.uv] python-preference = "only-system"` must stay in `pyproject.toml`
(Windows Smart App Control; do not disable that feature).

## Working agreement

- Explanations and logs for the author: Japanese. Code, comments, README, issues, commits, PRs: English.
- Before running any Git or GitHub command, give a one-line explanation in Japanese.
- Only the initial commit went directly to `main`; all later work uses a branch and a PR.
- Stop before merging: show the PR URL and a summary, and merge only after the author says "OK".
  Then delete the branch and update local `main`.
- Forbidden: force push, `reset --hard`, deleting the repository, changing its visibility.
- Stage files by name; never `git add .`.
- Never commit API keys or raw data.
