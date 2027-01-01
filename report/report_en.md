# When Do Sovereign Spreads Narrow on the Way to the Euro? Evidence from Nine Later Joiners

**Author:** Hiroki2302 · **Data as of:** 1 January 2027 (monthly data to November 2026) ·
**Version:** January 2027 · [日本語版](report_ja.md)

> Education only, not investment advice. All numbers are reproducible with the commands
> in Appendix A.

---

## Abstract

Joining the euro is expected to lower a country's cost of government borrowing. What is
less clear is *when* the market prices this in. I compare the 10-year government bond
spreads over the German Bund of the nine countries that joined the euro after 1999
(Greece, Slovenia, Cyprus, Malta, Slovakia, Latvia, Lithuania, Croatia and Bulgaria). I use
monthly ECB convergence yields, a common event window from 60 months before to 24 months
after euro entry, and reading rules that were written down before any number was computed.
The analysis is descriptive: there are no formal tests.

**Main findings.** (1) In the five countries whose spread narrowed clearly (GR, SI, MT, LV,
LT), **85 % to 108 %** of the narrowing between month -60 and entry had already happened by
the Council decision, about six months before entry. All five lean towards the rival
hypothesis H2 (most narrowing before the decision), not towards my prior H1 (gradual
narrowing between decision and entry). (2) The size of the narrowing differs widely, from
**837 bp** for Greece to **81 bp** for Malta; Croatia narrowed by only **30 bp**, and
Slovakia's spread **widened by 54 bp**. (3) The reading depends on the comparator for some
countries: against the non-adopter median, Malta leans H1 (46 %) and Croatia narrows by
266 bp. (4) For Lithuania, Cyprus and Bulgaria, long runs of **unchanged monthly yields**
(54.7 %, 40.2 % and 28.2 % of their months) suggest that no market price was observed; once these
months are removed, Cyprus and Bulgaria cannot be assessed. (5) For H3, the rank correlation
between pre-entry exchange-rate volatility and narrowing is **-0.13** (7 countries,
reference only), and four of the seven currencies were near-fixed, so the data say little
about H3. The practical lesson is that, for these countries, the market benefit of euro
adoption should be looked for well before the formal decision, not between decision and
entry.

---

## 1. Introduction

### 1.1 Motivation

For a country that plans to adopt the euro, a lower cost of government borrowing is one of
the expected gains. To measure that gain, one must know when to look. If spreads narrow
only once the decision is final, the gain shows up in the last months before entry. If
markets anticipate the decision, most of the gain has been priced in long before, and a
comparison of "just before" and "just after" entry would miss it.

Figure 1 sets the scene. Long-term yields of the founding members converged on the German
yield in the 1990s, pulled apart again in 2010-12 and drew closer afterwards. The later
joiners (gray lines) entered this picture at very different times: Greece in 2001 and
Bulgaria in 2026.

![Figure 1](../outputs/figures/report/yield_history.png)

*Figure 1. 10-year government bond yields, 1990 to November 2026: Germany, the median of the
nine founding members in this study, and each later joiner. Original values.*

### 1.2 Related literature

Three strands of work are close to this report.

**Convergence of the founding members.** Pagano and von Thadden (2004) document that
sovereign yields in the euro area converged sharply during the run-up to monetary union, and
that the small spreads left afterwards show that the bonds are still not perfect
substitutes. Ehrmann, Fratzscher, Gürkaynak and Swanson (2011) show, with high-frequency data
from 1993 to 2008, that monetary union led to convergence in yield levels, in daily
fluctuations and in the response to macroeconomic news; their control group is the United
Kingdom, Denmark and Sweden.

**What drives spreads inside the euro area.** Codogno, Favero and Missale (2003) find that
spreads reflect both international risk factors and national fiscal vulnerability.
Manganelli and Wolswijk (2009) relate spreads to the level of short-term interest rates,
market liquidity and credit risk.

**Single-country studies of later joiners.** For Croatia, the Croatian National Bank (2022)
uses a synthetic control and estimates that, at the end of September 2022, Croatia's yield
was 60 basis points lower than in a counterfactual without the euro decision. Medvidović,
Alajbeg and Bubaš (2027) compare Croatia's generic 10-year yield with two identified
international bonds around 2022, and find that the result depends on the series and the end
date chosen.

### 1.3 Research question and hypotheses

The studies above either cover the founding members in the 1990s or study one later joiner
at a time. In the literature I reviewed, I found no study that places **all nine later
joiners on one common time axis**, and none that splits the narrowing at the **Council
decision**, the date on which entry becomes legally certain. I also found little attention
to a data problem that this split makes visible: in the official convergence yields of some
later joiners, the monthly value stays unchanged for months (Section 2.3).

Figure 2 shows why a common comparison is worth making. Measured from five years before
entry to entry, the narrowing ranges from 837 bp (GR) to a widening (SK, BG).

![Figure 2](../outputs/figures/report/narrowing_dumbbell.png)

*Figure 2. Spread over the Bund five years before euro entry (month -60) and at entry
(month 0), later joiners, original values. Anchor means over +/-2 months.*

**Research question.** When countries adopt the euro, when and by how much do their 10-year
government bond spreads over the German Bund narrow?

**Hypotheses.**

- **H1 (my prior, written down before the analysis):** spreads narrow gradually between the
  Council decision and euro entry.
- **H2 (rival):** most of the narrowing happens before the Council decision.
- **H3:** countries with a higher exchange-rate volatility against the euro before entry see
  a larger narrowing.

### 1.4 Contribution

1. A common, pre-registered comparison of all nine later joiners, including Bulgaria, which
   joined on 1 January 2026.
2. A split of the narrowing at the Council decision, which is the contrast between H1 and
   H2.
3. A documented data-quality problem in the official convergence yields (unchanged monthly
   values), with a rule applied to every country and a comparison with the original values.

---

## 2. Data

### 2.1 Countries and timing

The study covers 26 countries (Table 1):

- Germany, the benchmark;
- nine founding members (Austria, Belgium, Spain, Finland, France, Ireland, Italy, the
  Netherlands and Portugal);
- the nine later joiners;
- seven countries used only for comparison groups: Poland, the Czech Republic, Hungary and
  Romania as non-adopters, and Denmark, Sweden and the United Kingdom for Greece.

Luxembourg is left out because its long-term rate is based on private-sector bonds until May
2010. Estonia is left out because it has no comparable 10-year government bond series.

| Country | Role | EU accession | ERM entry (pre-1999) | ERM II entry | Convergence report | Council decision | Euro entry |
|---|---|---|---|---|---|---|---|
| DE | Benchmark | 1958-01-01 | 1979-03-13 | – | 1998-03 | 1998-05-03 | 1999-01-01 |
| AT | Founding member | 1995-01-01 | 1995-01-09 | – | 1998-03 | 1998-05-03 | 1999-01-01 |
| BE | Founding member | 1958-01-01 | 1979-03-13 | – | 1998-03 | 1998-05-03 | 1999-01-01 |
| ES | Founding member | 1986-01-01 | 1989-06-19 | – | 1998-03 | 1998-05-03 | 1999-01-01 |
| FI | Founding member | 1995-01-01 | 1996-10-14 | – | 1998-03 | 1998-05-03 | 1999-01-01 |
| FR | Founding member | 1958-01-01 | 1979-03-13 | – | 1998-03 | 1998-05-03 | 1999-01-01 |
| IE | Founding member | 1973-01-01 | 1979-03-13 | – | 1998-03 | 1998-05-03 | 1999-01-01 |
| IT | Founding member | 1958-01-01 | 1996-11-25 | – | 1998-03 | 1998-05-03 | 1999-01-01 |
| NL | Founding member | 1958-01-01 | 1979-03-13 | – | 1998-03 | 1998-05-03 | 1999-01-01 |
| PT | Founding member | 1986-01-01 | 1992-04-06 | – | 1998-03 | 1998-05-03 | 1999-01-01 |
| GR | Later joiner (GRD) | 1981-01-01 | 1998-03-16 | 1999-01-01 | n/a | 2000-06-19 | 2001-01-01 |
| SI | Later joiner (SIT) | 2004-05-01 | – | 2004-06-28 | 2006-05 | 2006-07-11 | 2007-01-01 |
| CY | Later joiner (CYP) | 2004-05-01 | – | 2005-05-02 | 2007-05 | 2007-07-10 | 2008-01-01 |
| MT | Later joiner (MTL) | 2004-05-01 | – | 2005-05-02 | 2007-05 | 2007-07-10 | 2008-01-01 |
| SK | Later joiner (SKK) | 2004-05-01 | – | 2005-11-28 | 2008-05 | 2008-07-08 | 2009-01-01 |
| LV | Later joiner (LVL) | 2004-05-01 | – | 2005-05-02 | 2013-06 | 2013-07-09 | 2014-01-01 |
| LT | Later joiner (LTL) | 2004-05-01 | – | 2004-06-28 | 2014-06 | 2014-07-23 | 2015-01-01 |
| HR | Later joiner (HRK) | 2013-07-01 | – | 2020-07-10 | 2022-06-01 | 2022-07-12 | 2023-01-01 |
| BG | Later joiner (BGN) | 2007-01-01 | – | 2020-07-10 | 2025-06-04 | 2025-07-08 | 2026-01-01 |
| PL | Non-adopter | 2004-05-01 | – | – | – | – | – |
| CZ | Non-adopter | 2004-05-01 | – | – | – | – | – |
| HU | Non-adopter | 2004-05-01 | – | – | – | – | – |
| RO | Non-adopter (extra group) | 2007-01-01 | – | – | – | – | – |
| DK | Comparator for GR | 1973-01-01 | 1979-03-13 | 1999-01-04 | – | – | – |
| SE | Comparator for GR | 1995-01-01 | – | – | – | – | – |
| GB | Comparator for GR | 1973-01-01 | – | – | – | – | – |

*Table 1. Countries, roles and milestone dates. Only dates verified against an official source
are shown; "n/a" = not verified (the publication date of the 2000 convergence report for
Greece). Founding-member EU accession "1958-01-01" is the founding of the EEC. Italy's ERM
date is its re-entry after the 1992 suspension. For the founding members, the convergence
report is the EMI report of March 1998. CZ, HU, PL, RO and SE did not participate in ERM II in
the ECB's 2024 reference period. Source: `outputs/tables/report_country_dates.csv` (from
`reference/milestones.csv`).*

The road to the euro took very different lengths of time (Figure 3). Slovenia joined the
euro less than three years after EU accession. Bulgaria took 19 years. Latvia and Lithuania
spent more than eight and ten years in ERM II. In every case, the Council decision came about six months before entry (seven
for Greece), one to two months after the convergence report.

![Figure 3](../outputs/figures/report/timeline.png)

*Figure 3. Milestones of the nine later joiners on a calendar axis.*

### 2.2 Sources

| Item | Source | Frequency | Notes |
|---|---|---|---|
| 10-year government bond yields | ECB Data Portal, dataset `IRS` (long-term interest rates for convergence purposes), keys `IRS.M.{country}.L.L40.CI.0000.{currency}.N.Z` | Monthly | Germany: `IRS.M.DE.L.L40.CI.0000.EUR.N.Z`. Latest month: November 2026 |
| Cross-check of yields | Eurostat `irt_lt_mcby_m` | Monthly | Values identical to the ECB series, so it is not an independent check |
| Exchange rates (H3) | ECB Data Portal, dataset `EXR`, keys `EXR.D.{currency}.EUR.SP00.A` | Daily | National currency per euro, until the last day before entry |
| Milestone dates | EU country pages; EMI and ECB convergence reports; Council decisions on EUR-Lex; ECB page on foreign exchange operations | – | Stored with source and status in `reference/milestones.csv` |
| Data-quality notes | ECB convergence reports 2024 and 2025; Eurostat metadata for `irt_lt_mcby` | – | Stored in `reference/data_quality_notes.csv` |

*Table 2. Data sources. All data were retrieved on 1 January 2027. Source: this project's
`data/raw/*.meta.json` (URL and retrieval time of each download).*

For Bulgaria, the ECB publishes one series in lev (BGN) and one in euro (EUR). They are
identical in the 276 months in which both exist. I use the euro series, which runs to the latest
month. Greece has one missing month (July 2015, when its market was closed). No gap is
filled.

### 2.3 Data quality: unchanged monthly yields

Some convergence yields stay **exactly the same for many months**. While the German yield
moves, this creates spread movements that are not market prices. Figure 4 maps, for every
country and month, whether the yield changes, is unchanged for three months or more, or is
missing.

![Figure 4](../outputs/figures/report/quality_map.png)

*Figure 4. Months with changing values, with runs of three or more unchanged values, and
with no value, for all 26 countries, 1993 to November 2026.*

The problem is concentrated in three later joiners (Table 3). It is almost absent in
Germany, the founding members and the comparators.

| Country | Months with a value | Months in runs of unchanged values | Share |
|---|---|---|---|
| LT | 311 | 170 | 54.7 % |
| CY | 311 | 125 | 40.2 % |
| BG | 287 | 81 | 28.2 % |
| MT | 311 | 16 | 5.1 % |
| LV | 311 | 15 | 4.8 % |
| SI | 297 | 10 | 3.4 % |
| GR | 409 | 9 | 2.2 % |
| DE | 443 | 3 | 0.7 % |

*Table 3. Months inside runs of three or more identical monthly yields, countries with the
highest shares and Germany. SK and HR have none. Source:
`outputs/tables/report_descriptive_stats.csv` (from `outputs/tables/stale_runs.csv`).*

Official sources explain part of this:

- **Bulgaria.** The ECB's 2024 convergence report states that the benchmark bond "was not
  traded between 20 March and 12 December 2023". The 2025 report states that it "has not been
  traded in the market since 10 January 2024".
- **Primary-market yields.** Eurostat's metadata list periods in which yields come from the
  primary market: Lithuania to October 2007, Cyprus to April 2015, Bulgaria and Romania to
  December 2005, and Slovenia to October 2003.
- **No official explanation found.** I found none for Lithuania after 2016 or for Bulgaria in
  2022.

Figure 5 shows the clearest case. Lithuania's yield stayed at 0.16 % from July 2020 to
October 2022. Over the same period the German yield rose, so the measured spread fell to
-203 bp in October 2022. This does not mean that Lithuania became a safer borrower than
Germany.

![Figure 5](../outputs/figures/exploratory/joiner_LT.png)

*Figure 5. Lithuania: spread over the Bund with comparison-group medians, full range. Gray
bands mark runs of unchanged yield values.*

### 2.4 Descriptive statistics

Before any spread is formed, Figure 6 shows the yields themselves. In most later joiners, the
yield moves towards the German yield in the years before entry. In some, it moves away again
in 2008-12.

![Figure 6](../outputs/figures/report/yield_levels.png)

*Figure 6. 10-year yields of each later joiner and of Germany, full range. The vertical line
marks euro entry.*

| Country | First month | Yield mean (%) | Yield max (%) | Spread mean (bp) | Spread max (bp) | Spread 2007-12 (bp) | Spread 2012-07 (bp) | Spread 2026-11 (bp) |
|---|---|---|---|---|---|---|---|---|
| GR | 1992-10 | 7.85 | 29.24 | 475 | 2739 | 32 | 2458 | 90 |
| SI | 2002-03 | 3.36 | 9.62 | 127 | 547 | 34 | 510 | 59 |
| CY | 2001-01 | 4.18 | 7.71 | 197 | 588 | 39 | 576 | 54 |
| MT | 2001-01 | 3.35 | 6.30 | 114 | 297 | 60 | 291 | 100 |
| SK | 2001-01 | 3.26 | 8.25 | 104 | 352 | 40 | 317 | 84 |
| LV | 2001-01 | 3.90 | 13.76 | 169 | 1061 | 89 | 343 | 85 |
| LT | 2001-01 | 3.63 | 14.50 | 142 | 1148 | 73 | 358 | 107 |
| HR | 2005-12 | 3.89 | 8.64 | 215 | 574 | 123 | 519 | 31 |
| BG | 2003-01 | 3.54 | 7.77 | 154 | 471 | 87 | 363 | 80 |

*Table 4. Later joiners: yields and spreads over the Bund, from the first month to November
2026. Original values. Source: `outputs/tables/report_descriptive_stats.csv`.*

| Country | First month | Yield mean (%) | Spread mean (bp) | Spread max (bp) | Spread 1999-01 (bp) | Spread 2012-07 (bp) | Spread 2026-11 (bp) |
|---|---|---|---|---|---|---|---|
| DE | 1990-01 | 3.49 | – | – | – | – | – |
| AT | 1993-01 | 3.37 | 31 | 149 | 14 | 83 | 26 |
| BE | 1989-06 | 4.08 | 53 | 297 | 20 | 145 | 105 |
| ES | 1991-11 | 4.53 | 131 | 555 | 18 | 555 | 59 |
| FI | 1991-08 | 3.85 | 60 | 582 | 21 | 31 | 40 |
| FR | 1986-01 | 4.38 | 40 | 191 | 8 | 104 | 152 |
| IE | 1993-01 | 4.03 | 97 | 971 | 19 | 488 | 14 |
| IT | 1991-03 | 5.09 | 177 | 695 | 22 | 476 | 120 |
| NL | 1986-04 | 3.92 | 17 | 69 | 11 | 51 | 10 |
| PT | 1993-07 | 4.75 | 175 | 1203 | 20 | 925 | 45 |
| PL | 2001-01 | 4.99 | 278 | 704 | – | 375 | 289 |
| CZ | 2001-01 | 3.29 | 108 | 367 | – | 136 | 195 |
| HU | 2001-01 | 6.01 | 380 | 863 | – | 632 | 215 |
| RO | 2005-04 | 5.95 | 417 | 818 | – | 528 | 313 |
| DK | 1983-05 | 5.02 | 37 | 288 | 34 | -14 | -20 |
| SE | 1987-01 | 4.75 | 72 | 527 | 32 | 9 | -26 |
| GB | 1993-01 | 4.24 | 80 | 189 | 50 | 23 | – |

*Table 5. Germany, founding members and comparators: yields and spreads over the Bund.
Original values. The GB series ends in January 2020. Source:
`outputs/tables/report_descriptive_stats.csv`.*

Figures 7 and 8 give the two views on spreads that the analysis builds on. The founding
members start the euro period with spreads of 8 to 22 bp (Table 5) and widen sharply in
2010-12 (Figure 7). Placed on a common event axis, the later joiners differ greatly both in
level and in timing (Figure 8).

![Figure 7](../outputs/figures/exploratory/founding_members.png)

*Figure 7. Spreads over the Bund of the nine founding members, with their median.*

![Figure 8](../outputs/figures/exploratory/joiners_event_time.png)

*Figure 8. Spreads over the Bund of all later joiners, in months relative to euro entry
(month 0). Full scale (top) and cut at 700 bp (bottom). Original values.*

---

## 3. Definitions and method

The reading rules below were committed to the repository before any number in the analysis
was computed. The exploratory charts of Section 2 had already been seen at that point, so
the rules are not blind to the data. They are fixed so that they cannot be tuned to the
results.

1. **Masking.** Every month inside a run of three or more identical monthly yield values is
   treated as missing ("no market price"), for every country including Germany and the
   comparators. Original values are kept for comparison. Nothing is filled.
2. **Window.** Months -60 to +24 relative to the euro-entry month (month 0).
3. **Anchors.** The spread `S(a)` at an anchor month `a` is the mean of the non-missing months
   within +/-2 months of it; if there are none, the anchor is missing. The anchors are:
   - month -60 (start);
   - ERM II entry, if it falls inside the window;
   - the convergence report;
   - the Council decision;
   - month 0 (entry);
   - month +24.
4. **Inclusion.** A country enters the H1/H2 comparison only if the start, decision and entry
   anchors all exist after masking. Window coverage is reported but not used as a cut-off.
5. **H1/H2 reading.** The measures are:
   - total narrowing `N = S(start) - S(entry)`;
   - narrowing before the decision `B = S(start) - S(decision)`;
   - `share = B / N`.

   The reading is:
   - if `N <= 0`, "no narrowing";
   - if `share > 0.5`, the reading leans H2;
   - otherwise, it leans H1.

   Shares can fall outside 0-100 % when the spread moves in opposite directions in the two
   phases. They are reported as computed.
6. **Measures.** The main measure is the spread over the Bund. The robustness measures are:
   - the spread minus the founding-member median;
   - the spread minus the non-adopter median (PL, CZ, HU; for Greece, DK, SE, GB);
   - all three measures computed with unmasked data.

   A group median is computed only for months in which every member has a value.
7. **H3.** FX volatility is the annualised standard deviation (`× sqrt(252)`) of daily log
   changes of the national currency per euro over the 24 months before entry. Currencies
   below 1 % a year are marked "near-fixed" (a flag based on the data, not a statement about
   the legal regime). A Spearman rank correlation with `N` is shown as a reference value
   only.

Spreads are in basis points (bp; 1 bp = 0.01 percentage point). No statistical test is
performed anywhere in this report.

---

## 4. Results

### 4.1 The event window

**Claim: inside the common window, the later joiners' spreads mostly fall before the
Council decision and then stay flat up to entry.** Figure 9 shows each country from month -60
to +24, with the two comparison medians, and with the original values in gray where months
were removed.

![Figure 9](../outputs/figures/analysis/chart_b_event_window.png)

*Figure 9. Spread over the Bund, months -60 to +24 around euro entry, with the
founding-member and non-adopter medians. Gray: original values, including runs of unchanged
yields.*

Table 6 gives the anchor values. Masking removes many months for Bulgaria (coverage 20 %),
Cyprus (42 %) and Lithuania (62 %). Under the inclusion rule, Cyprus (no entry anchor) and
Bulgaria (no decision or entry anchor) are excluded.

| Country | Coverage (%) | S(-60) | S(ERM II) | S(report) | S(decision) | S(entry) | S(+24) | N | Share before decision | Reading |
|---|---|---|---|---|---|---|---|---|---|---|
| GR | 100.0 | 899.0 | 270.0 | – | 83.6 | 62.0 | 26.0 | 837.0 | 97 % | leans H2 |
| SI | 85.9 | 446.0 | 52.2 | -9.6 | -4.2 | 26.3 | 139.7 | 419.7 | 107 % | leans H2 |
| CY | 42.4 | 94.0 | 215.2 | 53.0 | 23.0 | – | – | – | – | excluded |
| MT | 87.1 | 144.0 | 127.8 | 46.0 | 56.8 | 63.4 | 124.7 | 80.6 | 108 % | leans H2 |
| SK | 100.0 | 105.6 | 17.4 | 45.5 | 59.2 | 159.3 | 119.0 | -53.7 | – | no narrowing |
| LV | 100.0 | 808.0 | – | 172.2 | 164.4 | 168.8 | 60.7 | 639.2 | 101 % | leans H2 |
| LT | 62.4 | 443.5 | – | 171.2 | 165.2 | 116.2 | – | 327.3 | 85 % | leans H2 |
| HR | 100.0 | 171.7 | 140.0 | 179.0 | 172.8 | 142.1 | 76.8 | 29.6 | -4 % | leans H1 |
| BG | 20.0 | 68.4 | – | – | – | – | – | – | – | excluded |

*Table 6. Spread over the Bund (bp) at each anchor, total narrowing N and the H1/H2 reading.
Stale months removed. "–" = anchor outside the window or missing after masking. ERM II
entry lies outside the window for LV, LT and BG. Source: `outputs/tables/phase_changes.csv`
(rows `data = masked`, `measure = spread_vs_bund`).*

### 4.2 H1 versus H2: before or after the decision?

**Claim: wherever the spread narrowed clearly, the narrowing was essentially complete by the
Council decision.** Figure 10 expresses each month as the share of the total narrowing
already reached. For Greece, Slovenia, Malta and Latvia, the line reaches about 100 % before
the decision (orange line) and stays there. Lithuania reaches 85 % by the decision and the
rest by entry.

![Figure 10](../outputs/figures/report/progress.png)

*Figure 10. Share of the total narrowing (month -60 to entry) reached in each month, for the
included countries with positive narrowing.*

Figure 11 splits the narrowing into the two phases that separate H1 from H2:

- **Greece, Slovenia, Malta, Latvia:** 815, 450, 87 and 644 bp before the decision, against
  +22, -30, -7 and -4 bp between the decision and entry. A negative value is a small widening.
- **Lithuania:** 278 bp before and 49 bp after, the largest post-decision narrowing in the
  sample.
- **Croatia:** the opposite pattern (-1 bp before, +31 bp after), but its total narrowing is
  only 30 bp. Its spread at month -60 (January 2018) was already close to its level at entry.
- **Slovakia:** its spread narrowed by 46 bp before the decision and then widened by 100 bp
  up to entry (January 2009, during the global financial crisis).

![Figure 11](../outputs/figures/report/phase_bars.png)

*Figure 11. Narrowing of the spread over the Bund from month -60 to the Council decision and
from the decision to entry (bp). Negative values are widening.*

What it means: on this evidence, my prior H1 is not supported. Five of the six countries
with positive narrowing lean H2, and the one that leans H1 (Croatia) barely narrowed in the
window. This is a descriptive reading of nine cases, not a test.

### 4.3 Robustness: comparators and masking

**Claim: the H2 reading holds for most countries and measures, but not for all.** Table 7 and
Figure 12 repeat the share for the three measures and for the original data.

| Country | vs Bund | minus founding-member median | minus non-adopter median | vs Bund, original values |
|---|---|---|---|---|
| GR | 97 % | 96 % | 96 % | 97 % |
| SI | 107 % | 107 % | 117 % | 107 % |
| CY | excluded | excluded | excluded | 244 % |
| MT | 108 % | 94 % | 46 % | 108 % |
| SK | no narrowing | 219 % | no narrowing | no narrowing |
| LV | 101 % | 103 % | 96 % | 101 % |
| LT | 85 % | 90 % | 96 % | 80 % |
| HR | -4 % | 54 % | 125 % | -4 % |
| BG | excluded | excluded | excluded | no narrowing |

*Table 7. Share of the total narrowing that happened before the Council decision, by measure.
Non-adopter median: PL, CZ, HU (for GR: DK, SE, GB). Shares rounded to whole percent. Source:
`outputs/tables/phase_changes.csv`.*

![Figure 12](../outputs/figures/report/robustness.png)

*Figure 12. Share before the Council decision by country, measure and data version. The
dashed line marks 50 %.*

The exceptions are informative:

- **Malta leans H1 against the non-adopter median (46 %).** Relative to PL, CZ and HU, a larger
  part of its narrowing came between the decision and entry.
- **Croatia's reading depends on the comparator.** Against the Bund it barely narrows (30 bp).
  Against the non-adopter median it narrows by 266 bp, with 125 % before the decision, because
  Polish, Czech and Hungarian spreads widened sharply in 2022 while Croatia's did not. This
  matches the Croatian National Bank's finding that Croatia did better than a synthetic
  counterfactual in 2022.
- **Slovakia narrowed by 34 bp relative to the founding members.** All of it came before the
  decision (219 %). Against the Bund it widened.
- **With original values, Cyprus leans strongly H2 (244 %).** This rests on months that are
  runs of unchanged values, which is why the main analysis excludes it.

### 4.4 After entry

**Claim: entry did not lock in the narrowing everywhere.** In the 24 months after entry, the
spread widened by 113 bp in Slovenia and by 61 bp in Malta, whose month +24 fell in January
2009 and January 2010. It narrowed in Greece (-36 bp), Slovakia (-40 bp), Latvia (-108 bp)
and Croatia (-65 bp) (Figure 13).

![Figure 13](../outputs/figures/report/post_entry.png)

*Figure 13. Change in the spread over the Bund from entry to month +24 (bp). Stale months
removed.*

What it means: after entry, later joiners are exposed to the same shocks as the founding
members. The widening in Slovenia and Malta coincides with the global financial crisis, in
which founding-member spreads also widened (Figure 7).

### 4.5 H3: exchange-rate volatility before entry

**Claim: the data cannot say much about H3.** Among the seven included countries, the
Spearman rank correlation between FX volatility and total narrowing is -0.13 (Figure 14,
Table 8). The sign is opposite to H3, but four of the seven currencies were near-fixed (below
1 % a year): Slovenia, Malta, Latvia and Lithuania. Cyprus and Bulgaria, which are excluded, were
near-fixed too. So the volatility measure hardly varies across countries. The country with by far the highest
volatility, Slovakia (5.36 %), is also the one whose spread widened.

![Figure 14](../outputs/figures/analysis/h3_fx_volatility.png)

*Figure 14. FX volatility against the euro in the 24 months before entry and total
narrowing of the spread over the Bund. Hollow markers: near-fixed currencies.*

| Country | Currency | Daily changes | FX volatility (% a year) | Near-fixed | N (bp) |
|---|---|---|---|---|---|
| GR | GRD | 513 | 1.796 | no | 837.0 |
| SI | SIT | 511 | 0.149 | yes | 419.7 |
| CY | CYP | 509 | 0.292 | yes | excluded |
| MT | MTL | 509 | 0.000 | yes | 80.6 |
| SK | SKK | 510 | 5.357 | no | -53.7 |
| LV | LVL | 510 | 0.691 | yes | 639.2 |
| LT | LTL | 509 | 0.000 | yes | 327.3 |
| HR | HRK | 514 | 1.074 | no | 29.6 |
| BG | BGN | 510 | 0.000 | yes | excluded |

*Table 8. FX volatility in the 24 months before entry and total narrowing N. Source:
`outputs/tables/h3_fx_volatility.csv`.*

---

## 5. Discussion

### 5.1 Interpretation

The main pattern is that markets priced the euro in before the formal decision. By the time
the Council decided, about six months before entry, the outcome was largely expected: the
convergence report had been published a month or two earlier, and the path through ERM II had
usually lasted years. For Greece, Slovenia and Latvia, most of the narrowing happened years
before entry (Figure 10). This fits the view of Pagano and von Thadden (2004) and Ehrmann et
al. (2011) that convergence is a run-up phenomenon rather than an entry-day event.

Three other forces are mixed into these numbers:

- **Global conditions.** Slovakia's widening before entry and Slovenia's and Malta's widening
  after entry coincide with the global financial crisis. The common drivers stressed by
  Codogno et al. (2003) and Manganelli and Wolswijk (2009) move spreads regardless of euro
  adoption.
- **The starting point.** Croatia and Bulgaria started their windows with low spreads, so there
  was little left to narrow.
- **Data quality.** For Lithuania, Cyprus and Bulgaria, much of the measured spread is not a
  market price.

In practice, anyone estimating the borrowing-cost gain from euro adoption should measure it
from well before the Council decision. They should also check whether the official
convergence yield is actually traded.

### 5.2 Limitations

- **No formal test, nine cases.** The readings are descriptive. One country more or less in a
  category changes the picture, and nothing here is "significant".
- **Common shocks are not removed.** The windows overlap different global episodes: the start
  of the euro for Greece, the global financial crisis for Slovenia and Slovakia, the 2022 rise
  in interest rates for Croatia. The comparison medians only partly absorb them. This can push
  the share in either direction.
- **Unchanged monthly yields.** Masking removes months that are probably not market prices. It
  also leaves Cyprus and Bulgaria out of the main comparison and shortens Lithuania's window
  (62 % coverage). Lithuania's share of 85 % rests on fewer months than the other countries'.
- **Anchors are five-month means.** A reading near 50 % would be sensitive to this choice. The
  observed shares are far from 50 % except for Malta against the non-adopter median (46 %) and
  Croatia against the founding members (54 %).
- **Yields before entry may refer to national-currency bonds.** Part of the pre-entry spread is
  then a currency premium, not only a credit premium. This most likely inflates the early
  narrowing for countries with floating currencies.
- **The rules were written after the exploratory charts had been seen.** They were fixed before
  any number was computed, but not blind to the data.
- **The H3 sample has little variation.** Four of the seven included currencies were near-fixed,
  so H3 is effectively not tested.

### 5.3 Future ideas

- Repeat the analysis with daily market yields of euro-denominated bonds for Lithuania, Cyprus
  and Bulgaria, to replace the unchanged monthly values.
- Add a counterfactual comparison, for example a synthetic control of the kind used by the
  Croatian National Bank (2022), for each later joiner.
- Use the same window for credit default swap spreads, which separate credit risk from
  currency risk.

---

## 6. Conclusion

Spreads of the later euro joiners narrowed mainly **before** the Council decision, not between
the decision and entry. In the five countries with a clear narrowing, 85 % to 108 % of it had
happened by the decision. This leans towards H2 and does not support my prior H1. The size of
the narrowing varied from 837 bp to a widening, depending on the starting point and on global
conditions, and for Lithuania, Cyprus and Bulgaria the official monthly yields are often not
market prices. The natural next step is to rebuild the Lithuanian, Cypriot and Bulgarian
series from traded euro-denominated bonds and to add a counterfactual for each country.

---

## References

**Academic and institutional sources**

- Codogno, L., Favero, C. and Missale, A. (2003). Yield spreads on EMU government bonds.
  *Economic Policy*, 18(37), 503-532.
- Croatian National Bank (2022). Box 4: Has the EU Council's decision on Croatia's accession to
  the euro area in early 2023 already had an impact on the cost of borrowing? *Macroeconomic
  Developments and Outlook*, Year VII, No. 13, December 2022.
- Ehrmann, M., Fratzscher, M., Gürkaynak, R. S. and Swanson, E. T. (2011). Convergence and
  anchoring of yield curves in the euro area. *Review of Economics and Statistics*, 93(1),
  350-364.
- Manganelli, S. and Wolswijk, G. (2009). What drives spreads in the euro area government bond
  market? *Economic Policy*, 24(58), 191-240.
- Medvidović, L., Alajbeg, D. and Bubaš, Z. (2027). Croatian sovereign yield convergence around
  euro adoption. *Journal of Risk and Financial Management*, 20(1), 11.
- Pagano, M. and von Thadden, E.-L. (2004). The European bond markets under EMU. *Oxford Review
  of Economic Policy*, 20(4), 531-554.

**Data and official documents** (retrieved on 1 January 2027 unless stated)

- ECB Data Portal: datasets `IRS` (long-term interest rates for convergence purposes, monthly)
  and `EXR` (exchange rates, daily).
- Eurostat: dataset `irt_lt_mcby_m` and its metadata `irt_lt_mcby`.
- European Monetary Institute (1998). *Convergence Report*, March 1998.
- European Central Bank: *Convergence Reports* 2000, 2006, May 2007, May 2008, June 2013, June
  2014, June 2022, June 2024 and June 2025; web page "Foreign exchange operations".
- Council decisions on euro adoption: 98/317/EC, 2000/427/EC, 2006/495/EC, 2007/503/EC,
  2007/504/EC, 2008/608/EC, 2013/387/EU, 2014/509/EU, (EU) 2022/1211 and (EU) 2025/1407
  (EUR-Lex).
- European Union: country pages and the history page "1970-79".

---

## Appendix A. Reproduction

```
uv sync
uv run python -m euro_adoption_spreads.check_data      # download ECB data, tables
uv run python -m euro_adoption_spreads.explore         # exploratory charts (Figures 5, 7, 8, 15-23)
uv run python -m euro_adoption_spreads.analyze         # Tables 6-8, Figures 9 and 14
uv run python -m euro_adoption_spreads.report_figures  # Tables 1, 3-5, Figures 1-4, 6, 10-13
uv run pytest
```

The raw downloads are written to `data/raw/` and are not committed. The reading rules are in
`CLAUDE.md`, the milestone dates in `reference/milestones.csv` and the data-quality notes in
`reference/data_quality_notes.csv`.

## Appendix B. Output files

| File | Content | Used in |
|---|---|---|
| `outputs/tables/report_country_dates.csv` | Roles and verified milestone dates | Table 1 |
| `outputs/tables/report_descriptive_stats.csv` | Coverage, runs of unchanged values, yield and spread statistics | Tables 3-5 |
| `outputs/tables/stale_runs.csv` | Every run of 3+ identical monthly yields | Table 3, Figure 4 |
| `outputs/tables/phase_changes.csv` | Anchors, phase changes and readings for every country, measure and data version | Tables 6-7, Figures 2, 9-13 |
| `outputs/tables/h3_fx_volatility.csv` | FX volatility and total narrowing | Table 8, Figure 14 |
| `outputs/tables/analysis_summary.json` | Spearman rank correlation (reference) and n | Section 4.5 |
| `outputs/tables/data_availability.csv`, `series_coverage.csv`, `series_splits.csv` | Data checks (Issue #2) | Section 2.2 |
| `outputs/figures/report/*.png` | Report figures | Figures 1-4, 6, 10-13 |
| `outputs/figures/analysis/*.png` | Chart B and H3 scatter | Figures 9, 14 |
| `outputs/figures/exploratory/*.png` | Full-range exploratory charts | Figures 5, 7, 8, 15-23 |

## Appendix C. Full-range charts of the later joiners

Each chart shows the spread over the Bund of one later joiner over its full data range, with
the comparison-group medians, the milestones and gray bands for runs of unchanged yields.

![Figure 15](../outputs/figures/exploratory/joiner_GR.png)

*Figure 15. Greece.*

![Figure 16](../outputs/figures/exploratory/joiner_SI.png)

*Figure 16. Slovenia.*

![Figure 17](../outputs/figures/exploratory/joiner_CY.png)

*Figure 17. Cyprus.*

![Figure 18](../outputs/figures/exploratory/joiner_MT.png)

*Figure 18. Malta.*

![Figure 19](../outputs/figures/exploratory/joiner_SK.png)

*Figure 19. Slovakia.*

![Figure 20](../outputs/figures/exploratory/joiner_LV.png)

*Figure 20. Latvia.*

![Figure 21](../outputs/figures/exploratory/joiner_LT.png)

*Figure 21. Lithuania (same chart as Figure 5).*

![Figure 22](../outputs/figures/exploratory/joiner_HR.png)

*Figure 22. Croatia.*

![Figure 23](../outputs/figures/exploratory/joiner_BG.png)

*Figure 23. Bulgaria.*
