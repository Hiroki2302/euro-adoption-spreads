"""Run the descriptive analysis (Issue #9).

Run with:  uv run python -m euro_adoption_spreads.analyze
Reads data/raw/irs_10y.csv and data/raw/exr_daily.csv (written by check_data) and
reference/milestones.csv. Writes tables to outputs/tables/ and charts to
outputs/figures/analysis/.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd

from euro_adoption_spreads import analysis, config, ecb, plots, spreads
from euro_adoption_spreads import milestones as ms

CAPTION = (
    "Source: ECB IRS (monthly convergence yields). Spread = country minus German 10-year yield. "
    "Months inside runs of 3+ identical yield values are removed as 'no market price' "
    "(gray line = original values).\nGroup medians use the same rule and need every member. "
    "Before entry, yields may refer to bonds in national currency. Panel titles give the "
    "reading rule of CLAUDE.md (share of narrowing before the Council decision)."
)


def _title(country: str, row: pd.Series) -> str:
    if not row["included"]:
        return f"{country}: excluded (missing anchor after removing stale months)"
    share = row["share_before_decision"]
    share_txt = "n/a" if pd.isna(share) else f"{share:.0%}"
    return f"{country}: narrowing {row['narrowing_total']:.0f} bp, before decision {share_txt}"


def run(raw_dir: Path, milestone_csv: Path, tables_dir: Path, fig_dir: Path) -> dict:
    irs = ecb.parse_csv((raw_dir / "irs_10y.csv").read_text(encoding="utf-8"))
    irs = irs[irs["FREQ"] == "M"]
    exr = ecb.parse_csv((raw_dir / "exr_daily.csv").read_text(encoding="utf-8"))
    table = ms.load(milestone_csv)

    yields = spreads.country_yields(irs)
    spr_masked = spreads.spreads_bp(analysis.mask_stale(yields))
    spr_orig = spreads.spreads_bp(yields)

    phases = pd.DataFrame(
        analysis.phase_rows(spr_masked, table, "masked")
        + analysis.phase_rows(spr_orig, table, "unmasked")
    )
    fx = analysis.fx_volatility(exr)
    h3, rho, n = analysis.h3_table(fx, phases)

    tables_dir.mkdir(parents=True, exist_ok=True)
    phases.to_csv(tables_dir / "phase_changes.csv", index=False)
    h3.to_csv(tables_dir / "h3_fx_volatility.csv", index=False)

    main = phases[(phases["measure"] == "spread_vs_bund") & (phases["data"] == "masked")]
    main = main.set_index("country")
    panels = []
    for event in config.ADOPTION_EVENTS:
        c = event.country
        groups = spreads.comparison_groups(c)
        founders_label = "Founding members (9)"
        control_label = "DK, SE, GB" if c == "GR" else "PL, CZ, HU"
        panels.append(
            {
                "country": c,
                "title": _title(c, main.loc[c]),
                "masked": analysis.to_event_time(spr_masked[c], event.entry),
                "original": analysis.to_event_time(spr_orig[c], event.entry),
                "groups": {
                    "Founding members (9) median": analysis.to_event_time(
                        spreads.group_median(spr_masked, groups[founders_label]), event.entry
                    ),
                    "Non-adopter median (PL, CZ, HU; for GR: DK, SE, GB)": (
                        analysis.to_event_time(
                            spreads.group_median(spr_masked, groups[control_label]), event.entry
                        )
                    ),
                },
                "offsets": analysis.milestone_offsets(table, c, event.entry),
            }
        )
    paths = [
        plots.plot_event_window_grid(
            panels, analysis.WINDOW, fig_dir / "chart_b_event_window.png", CAPTION
        ),
        plots.plot_h3_scatter(h3, rho, n, fig_dir / "h3_fx_volatility.png"),
    ]
    summary = {"spearman_rho_reference_only": rho, "n": n, "figures": [p.as_posix() for p in paths]}
    (tables_dir / "analysis_summary.json").write_text(
        json.dumps(summary, indent=2), encoding="utf-8"
    )
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw-dir", type=Path, default=Path("data/raw"))
    parser.add_argument("--milestones", type=Path, default=Path("reference/milestones.csv"))
    parser.add_argument("--tables-dir", type=Path, default=Path("outputs/tables"))
    parser.add_argument("--fig-dir", type=Path, default=Path("outputs/figures/analysis"))
    args = parser.parse_args()
    print(json.dumps(run(args.raw_dir, args.milestones, args.tables_dir, args.fig_dir), indent=2))


if __name__ == "__main__":
    main()
