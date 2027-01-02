"""Exploratory charts of the later joiners' spreads with a centred moving average.

Smoothed versions of the Issue #5 charts: the event-time chart (entry month = 0) and the
nine per-country charts gathered into one 3x3 figure, plus the event-time chart split
into SI, CY, SK and the other six joiners.

Run with:  uv run python -m euro_adoption_spreads.smoothed
Reads data/raw/irs_10y.csv and reference/milestones.csv.
Writes PNGs to outputs/figures/exploratory/smoothed/.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

from euro_adoption_spreads import config, ecb, quality, spreads  # noqa: E402
from euro_adoption_spreads import milestones as ms  # noqa: E402
from euro_adoption_spreads.normalized_time import MA_MONTHS  # noqa: E402
from euro_adoption_spreads.plots import (  # noqa: E402
    GRID,
    SERIES,
    SURFACE,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
    event_time,
)

SPLIT = ("SI", "CY", "SK")
BAND_ERM2 = "#fdf1d6"  # ERM II entry to Council decision
BAND_DECISION = "#d6e2f7"  # Council decision to euro entry
STALE_HATCH = "#9e9e9e"
ZOOM_TOP_BP = 700
# Colour follows the country in every chart here (slot order = ADOPTION_EVENTS order);
# the ninth joiner reuses slot 1 with a dashed line.
_ORDER = [e.country for e in config.ADOPTION_EVENTS]
COUNTRY_STYLE = {
    c: (SERIES[i % len(SERIES)], "--" if i >= len(SERIES) else "-") for i, c in enumerate(_ORDER)
}
GROUP_COLORS = {"founders": SERIES[1], "non": SERIES[2], "non_ro": SERIES[3], "earlier": SERIES[4]}
GROUP_LABELS = {
    "founders": "Founding-member median (9)",
    "non": "Non-adopter median (PL, CZ, HU; for GR: DK, SE, GB)",
    "non_ro": "PL, CZ, HU, RO median",
    "earlier": "Median of joiners that entered earlier",
}
MILESTONE_LINES = {
    "erm2_entry": ("--", "ERM II entry", 1.1),
    "convergence_report": (":", "Convergence report", 0.9),
    "council_decision": ("-.", "Council decision", 1.1),
    "euro_entry": ("-", "Euro entry", 1.6),
}
OFFSET_MILESTONES = ("erm2_entry", "council_decision")

NOTE = (
    "Source: ECB, long-term interest rates for convergence purposes (IRS, monthly). "
    "Spread = country 10-year yield minus German 10-year yield, unmasked.\n"
    f"Lines are {MA_MONTHS}-month centred moving averages of each country's spread (month "
    "before, the month, month after); a month is drawn only if all three exist, so gaps "
    "stay gaps.\nGroup medians are medians of the smoothed member spreads, shown only for "
    "months where every member has a value."
)


def smooth(spr: pd.DataFrame, months: int = MA_MONTHS) -> pd.DataFrame:
    """Centred moving average of every column on a gap-free monthly index."""
    idx = pd.period_range(spr.index.min(), spr.index.max(), freq="M")
    return spr.reindex(idx).rolling(months, center=True, min_periods=months).mean()


def _group_key(label: str) -> str:
    if label.startswith("Founding"):
        return "founders"
    if label.startswith("Earlier"):
        return "earlier"
    return "non_ro" if "RO" in label else "non"


def _style(ax) -> None:
    ax.set_facecolor(SURFACE)
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    ax.axhline(0, color=TEXT_SECONDARY, linewidth=0.8)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(TEXT_SECONDARY)
    ax.tick_params(colors=TEXT_SECONDARY, labelsize=8)


def milestone_offsets(table: pd.DataFrame) -> dict[str, dict[str, int]]:
    """Months from euro entry of each joiner's verified ERM II entry and Council decision."""
    out: dict[str, dict[str, int]] = {}
    for c in _ORDER:
        rows = table[(table["country"] == c) & (table["status"] == "verified")]
        periods = dict(zip(rows["milestone"], rows["period"], strict=True))
        entry = periods["euro_entry"]
        out[c] = {m: (periods[m] - entry).n for m in OFFSET_MILESTONES if m in periods}
    return out


def _overlay(ax, spr_ma, countries, offsets, label_ends: bool, y_top=None) -> tuple:
    """Joiners on one axis (x = months from entry) with their ERM II and decision marks.

    ERM II entry: dashed vertical line in the country's colour and a triangle on its line.
    Council decision: dash-dot grey line (the decisions fall 6-7 months before entry)
    and a circle on each line. Euro entry: solid black line at 0.
    """
    lo, hi = 0, 0
    events = {e.country: e for e in config.ADOPTION_EVENTS}
    decisions = set()
    by_date = sorted((offsets[c]["erm2_entry"], c) for c in countries if "erm2_entry" in offsets[c])
    rank = {c: i for i, (_, c) in enumerate(by_date)}
    for c in countries:
        s = event_time(spr_ma[c], pd.Timestamp(events[c].entry))
        lo, hi = min(lo, s.index.min()), max(hi, s.index.max())
        color, dash = COUNTRY_STYLE[c]
        ax.plot(
            s.index,
            s.to_numpy(),
            color=color,
            linestyle=dash,
            linewidth=1.6,
            label=f"{c} (entry {events[c].entry:%Y-%m})",
            zorder=3,
        )
        marks = offsets.get(c, {})
        if "erm2_entry" in marks:
            ax.axvline(
                marks["erm2_entry"], color=color, linestyle="--", linewidth=1.0, alpha=0.8, zorder=1
            )
            # Name the line at the top, staggered so that close ERM II dates stay legible.
            ax.annotate(
                c,
                xy=(marks["erm2_entry"], 1.0),
                xycoords=("data", "axes fraction"),
                xytext=(2, -4 - 10 * (rank[c] % 4)),
                textcoords="offset points",
                fontsize=7.5,
                color=color,
                va="top",
                ha="left",
                fontweight="bold",
            )
        for m, marker in (("erm2_entry", "^"), ("council_decision", "o")):
            if m in marks and pd.notna(s.get(marks[m])):
                ax.plot(
                    marks[m],
                    s[marks[m]],
                    marker=marker,
                    markersize=7,
                    color=color,
                    markeredgecolor=SURFACE,
                    markeredgewidth=1.0,
                    linestyle="none",
                    zorder=6,
                    clip_on=True,
                )
        if "council_decision" in marks:
            decisions.add(marks["council_decision"])
        last = s.dropna()
        if label_ends and (y_top is None or last.iloc[-1] <= y_top):
            ax.annotate(
                c,
                xy=(last.index[-1], last.iloc[-1]),
                xytext=(4, 0),
                textcoords="offset points",
                fontsize=8,
                color=TEXT_PRIMARY,
                va="center",
            )
    for d in sorted(decisions):
        ax.axvline(d, color=TEXT_SECONDARY, linestyle="-.", linewidth=1.0, zorder=2)
    _style(ax)
    ax.axvline(0, color=TEXT_PRIMARY, linewidth=1.2, zorder=2)
    return lo, hi


def _mark_handles() -> list:
    return [
        Line2D(
            [],
            [],
            color=TEXT_SECONDARY,
            linestyle="--",
            marker="^",
            markersize=7,
            label="ERM II entry (line and triangle in the country's colour)",
        ),
        Line2D(
            [],
            [],
            color=TEXT_SECONDARY,
            linestyle="-.",
            marker="o",
            markersize=6,
            label="Council decision (months -7 to -6; circle on each line)",
        ),
        Line2D([], [], color=TEXT_PRIMARY, linewidth=1.2, label="Euro entry (month 0)"),
    ]


def plot_event_time_ma(spr_ma: pd.DataFrame, offsets: dict, out_path: Path) -> Path:
    """All nine joiners, x = months from entry; full scale on top, y cut below."""
    fig, (top, bottom) = plt.subplots(
        2, 1, figsize=(12, 9.6), dpi=150, sharex=True, gridspec_kw={"height_ratios": [1, 1.6]}
    )
    fig.patch.set_facecolor(SURFACE)
    lo, hi = _overlay(top, spr_ma, _ORDER, offsets, label_ends=False)
    _overlay(bottom, spr_ma, _ORDER, offsets, label_ends=True, y_top=ZOOM_TOP_BP)
    for ax in (top, bottom):
        ax.set_xlim(lo, hi + 12)
    bottom.set_ylim(min(-50, spr_ma[_ORDER].min().min() - 25), ZOOM_TOP_BP)
    top.set_ylabel("Spread vs Bund (bp)\nfull scale", color=TEXT_PRIMARY, fontsize=10)
    bottom.set_ylabel(
        f"Spread vs Bund (bp)\ny-axis cut at {ZOOM_TOP_BP} bp", color=TEXT_PRIMARY, fontsize=10
    )
    bottom.set_xlabel("Months relative to euro entry (entry month = 0)", color=TEXT_PRIMARY)
    top.set_title(
        f"Later joiners: 10-year spread vs Bund by months from euro entry, "
        f"{MA_MONTHS}-month centred moving average",
        color=TEXT_PRIMARY,
        fontsize=12,
        loc="left",
    )
    handles, _ = bottom.get_legend_handles_labels()
    bottom.legend(
        handles=handles + _mark_handles(),
        loc="upper left",
        bbox_to_anchor=(0.0, -0.14),
        ncol=4,
        frameon=False,
        fontsize=9,
    )
    fig.text(
        0.01,
        0.01,
        NOTE + f"\nBottom panel: same lines, y-axis cut at {ZOOM_TOP_BP} bp "
        "(values above it are off-scale, not removed).",
        fontsize=7,
        color=TEXT_SECONDARY,
        va="bottom",
    )
    fig.subplots_adjust(left=0.08, right=0.97, top=0.94, bottom=0.23, hspace=0.08)
    return _save(fig, out_path)


def plot_event_time_split(spr_ma: pd.DataFrame, offsets: dict, out_path: Path) -> Path:
    """Top: SI, CY, SK. Bottom: the other six joiners. Same x-axis, own y-scales."""
    others = [c for c in _ORDER if c not in SPLIT]
    fig, (top, bottom) = plt.subplots(2, 1, figsize=(12, 10), dpi=150, sharex=True)
    fig.patch.set_facecolor(SURFACE)
    lo1, hi1 = _overlay(top, spr_ma, SPLIT, offsets, label_ends=True)
    lo2, hi2 = _overlay(bottom, spr_ma, others, offsets, label_ends=True)
    for ax in (top, bottom):
        ax.set_xlim(min(lo1, lo2), max(hi1, hi2) + 12)
        ax.set_ylabel("Spread vs Bund (bp)", color=TEXT_PRIMARY, fontsize=10)
        ax.legend(loc="upper right", ncol=3 if ax is bottom else 1, frameon=False, fontsize=9)
    fig.legend(
        handles=_mark_handles(),
        loc="lower left",
        bbox_to_anchor=(0.01, 0.06),
        ncol=3,
        frameon=False,
        fontsize=9,
    )
    top.set_title(f"{', '.join(SPLIT)}", loc="left", fontsize=11, color=TEXT_PRIMARY)
    bottom.set_title(", ".join(others), loc="left", fontsize=11, color=TEXT_PRIMARY)
    bottom.set_xlabel("Months relative to euro entry (entry month = 0)", color=TEXT_PRIMARY)
    fig.suptitle(
        f"Later joiners in two groups: 10-year spread vs Bund by months from euro "
        f"entry, {MA_MONTHS}-month centred moving average",
        x=0.01,
        ha="left",
        fontsize=12,
        color=TEXT_PRIMARY,
    )
    fig.text(
        0.01,
        0.01,
        NOTE + "\nEach panel has its own y-scale; colours match the nine-country chart.",
        fontsize=7,
        color=TEXT_SECONDARY,
        va="bottom",
    )
    fig.subplots_adjust(left=0.08, right=0.97, top=0.92, bottom=0.15, hspace=0.18)
    return _save(fig, out_path)


def _joiner_panel(ax, c: str, spr_ma: pd.DataFrame, yld: pd.Series, rows: pd.DataFrame):
    own = spr_ma[c].dropna()
    start, end = own.index.min(), spr_ma.index.max()
    when = {
        r["milestone"]: r["period"].to_timestamp()
        for _, r in rows.iterrows()
        if r["status"] == "verified" and r["period"] is not None
    }
    if {"erm2_entry", "council_decision", "euro_entry"} <= when.keys():
        ax.axvspan(
            when["erm2_entry"], when["council_decision"], color=BAND_ERM2, linewidth=0, zorder=0
        )
        ax.axvspan(
            when["council_decision"], when["euro_entry"], color=BAND_DECISION, linewidth=0, zorder=0
        )
    # Stale runs hatched on top of the phase bands, so both stay visible.
    for run in quality.stale_runs(yld):
        ax.axvspan(
            pd.Period(run["start"], "M").to_timestamp(),
            (pd.Period(run["end"], "M") + 1).to_timestamp(),
            facecolor="none",
            edgecolor=STALE_HATCH,
            hatch="////",
            linewidth=0,
            zorder=0.5,
        )
    for label, members in spreads.comparison_groups(c).items():
        g = spreads.group_median(spr_ma, members).loc[start:end]
        ax.plot(
            g.index.to_timestamp(),
            g.to_numpy(),
            color=GROUP_COLORS[_group_key(label)],
            linewidth=1.1,
        )
    s = spr_ma[c].loc[start:end]
    ax.plot(s.index.to_timestamp(), s.to_numpy(), color=SERIES[0], linewidth=2.0, zorder=5)
    for _, row in rows.iterrows():
        if row["milestone"] not in MILESTONE_LINES or row["status"] != "verified":
            continue
        when = row["period"].to_timestamp()
        style, _, width = MILESTONE_LINES[row["milestone"]]
        ax.axvline(when, color=TEXT_SECONDARY, linestyle=style, linewidth=width, zorder=1)
    ax.set_xlim(start.to_timestamp(), end.to_timestamp())
    _style(ax)
    ax.set_title(f"{c}   {start} to {end}", loc="left", fontsize=10, color=TEXT_PRIMARY)


def plot_joiner_grid(
    spr_ma: pd.DataFrame, yields: pd.DataFrame, table: pd.DataFrame, out_path: Path
) -> Path:
    """The nine per-country charts in one 3x3 figure, each with its own axes."""
    fig, axes = plt.subplots(3, 3, figsize=(15, 11), dpi=150)
    fig.patch.set_facecolor(SURFACE)
    for ax, c in zip(axes.flat, _ORDER, strict=True):
        _joiner_panel(ax, c, spr_ma, yields[c], ms.for_country(table, c))
    for ax in axes[:, 0]:
        ax.set_ylabel("Spread vs Bund (bp)", fontsize=9, color=TEXT_PRIMARY)
    handles = [Line2D([], [], color=SERIES[0], linewidth=2.0, label="The joiner")]
    handles += [
        Line2D([], [], color=GROUP_COLORS[k], linewidth=1.1, label=v)
        for k, v in GROUP_LABELS.items()
    ]
    handles += [
        Line2D(
            [],
            [],
            color=TEXT_SECONDARY,
            linestyle=st,
            label=lab,
            linewidth=w,
        )
        for st, lab, w in MILESTONE_LINES.values()
    ]
    handles.append(plt.Rectangle((0, 0), 1, 1, color=BAND_ERM2, label="ERM II entry to decision"))
    handles.append(plt.Rectangle((0, 0), 1, 1, color=BAND_DECISION, label="Decision to euro entry"))
    handles.append(
        plt.Rectangle(
            (0, 0),
            1,
            1,
            facecolor="none",
            edgecolor=STALE_HATCH,
            hatch="////",
            linewidth=0,
            label="Yield unchanged 3+ months",
        )
    )
    fig.legend(
        handles=handles,
        loc="lower left",
        bbox_to_anchor=(0.01, 0.055),
        ncol=4,
        frameon=False,
        fontsize=8.5,
    )
    fig.suptitle(
        f"Later joiners: 10-year spread vs Bund and comparison-group medians, "
        f"{MA_MONTHS}-month centred moving average, full data range",
        x=0.01,
        ha="left",
        fontsize=12.5,
        color=TEXT_PRIMARY,
    )
    fig.text(
        0.01,
        0.005,
        NOTE + " Milestone lines: verified dates only (month of the date). "
        "Each panel has its own x- and y-scales.",
        fontsize=7,
        color=TEXT_SECONDARY,
        va="bottom",
    )
    fig.subplots_adjust(left=0.05, right=0.99, top=0.94, bottom=0.17, hspace=0.35, wspace=0.18)
    return _save(fig, out_path)


def _save(fig, out_path: Path) -> Path:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, facecolor=SURFACE)
    plt.close(fig)
    return out_path


def run(raw_csv: Path, milestone_csv: Path, out_dir: Path) -> list[Path]:
    irs = ecb.parse_csv(raw_csv.read_text(encoding="utf-8"))
    irs = irs[irs["FREQ"] == "M"]
    yields = spreads.country_yields(irs)
    spr_ma = smooth(spreads.spreads_bp(yields))
    table = ms.load(milestone_csv)
    offsets = milestone_offsets(table)
    tag = f"ma{MA_MONTHS}"
    return [
        plot_event_time_ma(spr_ma, offsets, out_dir / f"joiners_event_time_{tag}.png"),
        plot_event_time_split(spr_ma, offsets, out_dir / f"joiners_event_time_split_{tag}.png"),
        plot_joiner_grid(spr_ma, yields, table, out_dir / f"joiners_grid_{tag}.png"),
    ]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw-csv", type=Path, default=Path("data/raw/irs_10y.csv"))
    parser.add_argument("--milestones", type=Path, default=Path("reference/milestones.csv"))
    parser.add_argument(
        "--out-dir", type=Path, default=Path("outputs/figures/exploratory/smoothed")
    )
    args = parser.parse_args()
    for path in run(args.raw_csv, args.milestones, args.out_dir):
        print(path)


if __name__ == "__main__":
    main()
