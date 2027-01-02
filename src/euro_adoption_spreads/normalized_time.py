"""Exploratory charts of spreads on a normalised time axis.

The month of an anchor milestone (Council decision, or ERM II entry) is 0 and the
euro-entry month is 100, so every joiner's run-up is drawn on the same 0-100 scale
whatever its length in months. Each anchor gets two charts: the original monthly
spreads and a centred moving average.

Run with:  uv run python -m euro_adoption_spreads.normalized_time
Reads data/raw/irs_10y.csv and reference/milestones.csv (verified dates only).
Writes PNGs to outputs/figures/exploratory/normalized/.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

from euro_adoption_spreads import config, ecb, quality, spreads  # noqa: E402
from euro_adoption_spreads import milestones as ms  # noqa: E402
from euro_adoption_spreads.plots import (  # noqa: E402
    GRID,
    SERIES,
    SURFACE,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
)

ANCHORS = {"council_decision": "Council decision", "erm2_entry": "ERM II entry"}
SHORT = {"council_decision": "Decision", "erm2_entry": "ERM II"}
# Decision to entry is only about six months, so a longer average would blur the very
# phase the chart is about. Three months, centred, with no partial windows.
MA_MONTHS = 3
X_RANGE = (-100, 200)
RAW_GREY = "#b3b3b3"
PHASE_FILL = "#e8eefa"
STALE_FILL = "#d9d9d9"


def full_months(series: pd.Series) -> pd.Series:
    """Series on a gap-free monthly index (missing months become NaN, nothing is filled)."""
    s = series.sort_index()
    s = s.loc[s.first_valid_index() : s.last_valid_index()]
    return s.reindex(pd.period_range(s.index.min(), s.index.max(), freq="M"))


def to_normalized(series: pd.Series, anchor: pd.Period, entry: pd.Period) -> pd.Series:
    """Re-index a monthly series so that the anchor month is 0 and the entry month is 100."""
    span = (entry - anchor).n
    if span <= 0:
        raise ValueError(f"anchor {anchor} is not before entry {entry}")
    x = [100 * (p - anchor).n / span for p in series.index]
    return pd.Series(series.to_numpy(), index=pd.Index(x, name="pct_of_run_up"))


def centred_ma(series: pd.Series, months: int = MA_MONTHS) -> pd.Series:
    """Centred moving average on a gap-free monthly series; any gap in the window gives NaN."""
    return series.rolling(months, center=True, min_periods=months).mean()


def anchor_month(table: pd.DataFrame, country: str, milestone: str) -> pd.Period | None:
    """Month of a verified milestone, or None if it is missing or not verified."""
    rows = table[
        (table["country"] == country)
        & (table["milestone"] == milestone)
        & (table["status"] == "verified")
    ]
    return None if rows.empty else rows["period"].iloc[0]


def _panel(ax, country, spr, yld, anchor, entry, milestone, smooth) -> None:
    s = full_months(spr)
    x = to_normalized(s, anchor, entry)
    half = 50 / (entry - anchor).n  # half a month in axis units, so a run covers whole months
    for run in quality.stale_runs(yld):
        lo, hi = (
            100 * (pd.Period(run[k], "M") - anchor).n / (entry - anchor).n for k in ("start", "end")
        )
        ax.axvspan(lo - half, hi + half, color=STALE_FILL, zorder=0, linewidth=0)
    ax.axvspan(0, 100, color=PHASE_FILL, zorder=0, linewidth=0)
    for edge in (0, 100):
        ax.axvline(edge, color=TEXT_SECONDARY, linewidth=0.9, zorder=1)
    ax.axhline(0, color=TEXT_SECONDARY, linewidth=0.8, zorder=1)
    if smooth:
        ax.plot(x.index, x.to_numpy(), color=RAW_GREY, linewidth=1.0, zorder=2)
        ma = to_normalized(centred_ma(s), anchor, entry)
        ax.plot(ma.index, ma.to_numpy(), color=SERIES[0], linewidth=2.0, zorder=3)
    else:
        ax.plot(
            x.index,
            x.to_numpy(),
            color=SERIES[0],
            linewidth=1.5,
            marker="o",
            markersize=3,
            zorder=3,
        )
    shown = x[(x.index >= X_RANGE[0]) & (x.index <= X_RANGE[1])].dropna()
    if not shown.empty:
        pad = max(10.0, 0.08 * (shown.max() - min(shown.min(), 0)))
        ax.set_ylim(min(shown.min(), 0) - pad, shown.max() + pad)
    ax.set_xlim(*X_RANGE)
    ax.set_xticks([-100, -50, 0, 50, 100, 150, 200])
    span = (entry - anchor).n
    ax.set_title(
        f"{country}   {SHORT[milestone]} {anchor} → entry {entry} ({span} months)",
        loc="left",
        fontsize=9.5,
        color=TEXT_PRIMARY,
    )
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(TEXT_SECONDARY)
    ax.tick_params(colors=TEXT_SECONDARY, labelsize=8)


def plot_normalized(
    spr: pd.DataFrame,
    yields: pd.DataFrame,
    table: pd.DataFrame,
    milestone: str,
    smooth: bool,
    out_path: Path,
) -> Path:
    """3x3 small multiples, one panel per joiner, each with its own y-scale."""
    fig, axes = plt.subplots(3, 3, figsize=(14, 10.5), dpi=150, sharex=True)
    fig.patch.set_facecolor(SURFACE)
    skipped = []
    for ax, event in zip(axes.flat, config.ADOPTION_EVENTS, strict=True):
        c = event.country
        anchor = anchor_month(table, c, milestone)
        entry = anchor_month(table, c, "euro_entry")
        if anchor is None or entry is None:
            skipped.append(c)
            ax.set_axis_off()
            continue
        _panel(ax, c, spr[c], yields[c], anchor, entry, milestone, smooth)
    for ax in axes[:, 0]:
        ax.set_ylabel("Spread vs Bund (bp)", fontsize=9, color=TEXT_PRIMARY)
    for ax in axes[-1, :]:
        ax.set_xlabel(
            f"% of the run-up ({ANCHORS[milestone]} = 0, euro entry = 100)",
            fontsize=9,
            color=TEXT_PRIMARY,
        )
    kind = (
        f"{MA_MONTHS}-month centred moving average (blue) over the original values (grey)"
        if smooth
        else "original monthly values"
    )
    fig.suptitle(
        f"Later joiners: 10-year spread vs Bund on a normalised time axis, {kind}",
        x=0.01,
        ha="left",
        fontsize=12.5,
        color=TEXT_PRIMARY,
    )
    note = (
        "Source: ECB, long-term interest rates for convergence purposes (IRS, monthly); "
        "milestone dates from reference/milestones.csv (verified only). Unmasked data.\n"
        "x = 100 x (month - anchor month) / (entry month - anchor month); the month that "
        "contains the milestone date is the anchor, so a monthly average can include days "
        "before the event.\nBlue band: anchor to entry. Grey bands: runs of 3+ identical "
        "monthly yields (likely no market price). Each panel has its own y-scale. "
        f"Shown from {X_RANGE[0]} to {X_RANGE[1]}."
    )
    if smooth:
        note += (
            f" Moving average needs all {MA_MONTHS} months (month before, the month, "
            "month after); gaps are not filled."
        )
    if skipped:
        note += f" No verified date: {', '.join(skipped)}."
    fig.text(0.01, 0.01, note, fontsize=7.5, color=TEXT_SECONDARY, va="bottom")
    fig.subplots_adjust(left=0.06, right=0.985, top=0.93, bottom=0.12, hspace=0.32, wspace=0.2)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, facecolor=SURFACE)
    plt.close(fig)
    return out_path


def run(raw_csv: Path, milestone_csv: Path, out_dir: Path) -> list[Path]:
    irs = ecb.parse_csv(raw_csv.read_text(encoding="utf-8"))
    irs = irs[irs["FREQ"] == "M"]
    yields = spreads.country_yields(irs)
    spr = spreads.spreads_bp(yields)
    table = ms.load(milestone_csv)
    paths = []
    for milestone, tag in (("council_decision", "decision"), ("erm2_entry", "erm2")):
        paths.append(
            plot_normalized(
                spr, yields, table, milestone, False, out_dir / f"normalized_{tag}_raw.png"
            )
        )
        paths.append(
            plot_normalized(
                spr, yields, table, milestone, True, out_dir / f"normalized_{tag}_ma{MA_MONTHS}.png"
            )
        )
    return paths


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw-csv", type=Path, default=Path("data/raw/irs_10y.csv"))
    parser.add_argument("--milestones", type=Path, default=Path("reference/milestones.csv"))
    parser.add_argument(
        "--out-dir", type=Path, default=Path("outputs/figures/exploratory/normalized")
    )
    args = parser.parse_args()
    for path in run(args.raw_csv, args.milestones, args.out_dir):
        print(path)


if __name__ == "__main__":
    main()
