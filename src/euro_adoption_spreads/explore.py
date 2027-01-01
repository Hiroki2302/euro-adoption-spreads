"""Exploratory full-range charts of spreads vs Bund.

Run with:  uv run python -m euro_adoption_spreads.explore
Reads data/raw/irs_10y.csv (written by check_data) and reference/milestones.csv.
Writes PNGs to outputs/figures/exploratory/.
"""

from __future__ import annotations

import argparse
from pathlib import Path

from euro_adoption_spreads import config, ecb, plots, quality, spreads
from euro_adoption_spreads import milestones as ms


def run(raw_csv: Path, milestone_csv: Path, out_dir: Path) -> list[Path]:
    irs = ecb.parse_csv(raw_csv.read_text(encoding="utf-8"))
    irs = irs[irs["FREQ"] == "M"]
    yields = spreads.country_yields(irs)
    spr = spreads.spreads_bp(yields)
    table = ms.load(milestone_csv)

    founders_median = spreads.group_median(spr, config.CHART_A_COUNTRIES)
    paths = [
        plots.plot_founders(
            spr, config.CHART_A_COUNTRIES, founders_median, out_dir / "founding_members.png"
        ),
        plots.plot_event_time(spr, config.ADOPTION_EVENTS, out_dir / "joiners_event_time.png"),
    ]
    for event in config.ADOPTION_EVENTS:
        groups = {
            label: spreads.group_median(spr, members)
            for label, members in spreads.comparison_groups(event.country).items()
        }
        paths.append(
            plots.plot_joiner(
                event.country,
                spr,
                groups,
                ms.for_country(table, event.country),
                out_dir / f"joiner_{event.country}.png",
                stale=quality.stale_runs(yields[event.country]),
            )
        )
    return paths


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw-csv", type=Path, default=Path("data/raw/irs_10y.csv"))
    parser.add_argument("--milestones", type=Path, default=Path("reference/milestones.csv"))
    parser.add_argument("--out-dir", type=Path, default=Path("outputs/figures/exploratory"))
    args = parser.parse_args()
    for path in run(args.raw_csv, args.milestones, args.out_dir):
        print(path)


if __name__ == "__main__":
    main()
