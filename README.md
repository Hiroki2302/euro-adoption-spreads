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

## Reproduce

```
uv sync
uv run python -m euro_adoption_spreads.check_data
uv run python -m euro_adoption_spreads.explore
uv run python -m euro_adoption_spreads.analyze
uv run python -m euro_adoption_spreads.report_figures
uv run pytest
```

Raw downloads go to `data/raw/` and are not committed. Education only, not investment advice.
