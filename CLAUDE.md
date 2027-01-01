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
- **Chart B:** event window, entry month = 0, months -24 to +23.

| Country | Formal decision | Euro entry |
|---|---|---|
| GR | 2000-06-19 | 2001-01-01 |
| SI | 2006-07-11 | 2007-01-01 |
| CY, MT | 2007-07-10 | 2008-01-01 |
| SK | 2008-07-08 | 2009-01-01 |
| LV | 2013-07-09 | 2014-01-01 |
| LT | 2014-07-23 (re-verify against EUR-Lex or another official source) | 2015-01-01 |
| HR | 2022-07-12 | 2023-01-01 |
| BG | 2025-07-08 | 2026-01-01 (post-entry window runs to the latest month) |

EE excluded: no comparable 10-year government bond series.

**Comparison groups**
1. Median of the nine Chart A countries.
2. Median of non-adopters PL, CZ, HU. For GR only, use DK, SE, GB instead.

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
- `outputs/tables/`: committed summary tables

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
