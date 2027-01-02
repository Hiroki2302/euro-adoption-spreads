# euro-adoption-spreads

**Question:** When euro adoption happens, when and by how much do each country's 10-year government bond spreads over the German Bund narrow?

**Report:** [English](report/report_en.md) · [日本語](report/report_ja.md)

## Main findings

Descriptive comparison of the nine later euro joiners (GR, SI, CY, MT, SK, LV, LT, HR, BG),
months -60 to +24 around euro entry, ECB monthly convergence yields. No formal tests.

1. In the five countries whose spread narrowed clearly (GR, SI, MT, LV, LT), 85 % to 108 % of
   the narrowing from month -60 to entry had happened by the Council decision, about six months
   before entry. This leans towards H2 (most narrowing before the decision), not the author's
   prior H1.
2. The narrowing ranges from 837 bp (GR) to 81 bp (MT); HR narrowed by 30 bp and SK widened by
   54 bp.
3. LT, CY and BG have long runs of unchanged monthly yields (54.7 %, 40.2 % and 28.2 % of their
   months); with these months removed, CY and BG cannot be assessed.
4. H3 (FX volatility before entry): rank correlation -0.13 (7 countries, reference only); four of
   the seven currencies were near-fixed.

![Spread over the Bund five years before entry and at entry](outputs/figures/report/narrowing_dumbbell.png)

## Discussion

- **Early convergence is partly built into the rules.** The Treaty's convergence criteria
  (Protocol No 13, Art. 3-4) ask for 2+ years in ERM II without severe tensions and, over the
  year before the examination, a long-term rate within 2 pp of the three best performers in
  price stability. A country that gets a Council decision has already converged.
- **Slovakia's widening reflects the 2008 shock.** Its window ends in January 2009, when spreads
  of euro members such as Slovenia, Austria and Belgium had also widened against the Bund.
  Relative to the founding-member median, Slovakia narrowed by 34 bp, and every readable case
  leans towards "before the decision".
- **Entry does not lock in convergence.** Several later joiners widened again after entry,
  together with the founding members (global financial crisis, euro debt crisis).

## Approach

- Data: ECB Data Portal, IRS (monthly 10-year convergence yields) and EXR (daily exchange
  rates); milestone dates from Council decisions and ECB/EMI convergence reports
  (`reference/milestones.csv`, each with its status).
- Reading rules were written down before any number was computed (`CLAUDE.md`): runs of 3+
  identical monthly yields are masked, anchors are +/-2-month means, and the share of the
  narrowing before the Council decision splits H1 from H2.
- Robustness: spreads relative to the founding-member and non-adopter medians, and with
  unmasked data.

## Limitations

Nine cases, seven readable after masking, and no formal test. Global shocks (2008, the euro
debt crisis, the 2022 rate rise) overlap the windows. Most currencies were near-fixed before
entry, so the FX-volatility comparison says little.

## How AI was used

The project was built with Claude Code (Anthropic). Claude Code wrote the data pipeline, tests
and charts, checked dates and texts in official sources, drafted the report and the LinkedIn
post, and ran Git (branches, commits, pull requests). The author set the question and
hypotheses, fixed the reading rules in advance, reviewed every chart and claim, and approved
every merge. Usage for the whole project was about 51M tokens, or about USD 20 at API list
prices.

## Reproduce

```
uv sync
uv run python -m euro_adoption_spreads.check_data
uv run python -m euro_adoption_spreads.explore
uv run python -m euro_adoption_spreads.analyze
uv run python -m euro_adoption_spreads.report_figures
uv run pytest
```

Extra exploratory charts (3-month moving averages): `euro_adoption_spreads.normalized_time`
and `euro_adoption_spreads.smoothed`.

Raw downloads go to `data/raw/` and are not committed.

**Disclaimer:** education only, not investment advice.
