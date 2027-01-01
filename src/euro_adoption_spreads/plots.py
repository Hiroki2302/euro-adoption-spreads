"""Static exploratory charts (PNG). Full data range; windows are chosen later."""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.dates as mdates  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

from euro_adoption_spreads import milestones as ms  # noqa: E402

# Reference palette (dataviz skill, light mode). Categorical slots in fixed order.
SERIES = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]
TEXT_PRIMARY = "#191919"
TEXT_SECONDARY = "#666666"
GRID = "#e6e6e6"
SURFACE = "#ffffff"

NOTE = (
    "Source: ECB, long-term interest rates for convergence purposes (IRS, monthly). "
    "Spread = country 10-year yield minus German 10-year yield.\n"
    "Before euro entry, yields refer to bonds that may be denominated in national currency. "
    "Gaps are left as gaps; nothing is filled or spliced. "
    "Group medians are shown only for months where every member has a value."
)


def _style(ax: plt.Axes) -> None:
    ax.set_facecolor(SURFACE)
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    ax.axhline(0, color=TEXT_SECONDARY, linewidth=0.8)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(TEXT_SECONDARY)
    ax.tick_params(colors=TEXT_SECONDARY, labelsize=9)


def _x(index: pd.PeriodIndex) -> pd.DatetimeIndex:
    return index.to_timestamp()


def _milestone_lines(ax: plt.Axes, rows: pd.DataFrame) -> None:
    """Vertical line per milestone, labels staggered along the top.

    Call after the x-limits are set: labels in the right fifth of the plot are drawn to
    the left of their line so they stay inside the figure.
    """
    left, right = ax.get_xlim()
    for i, (_, row) in enumerate(rows.iterrows()):
        when = pd.Timestamp(row["date"] if row["precision"] == "day" else row["date"] + "-01")
        style = "-" if row["milestone"] in ("council_decision", "euro_entry") else "--"
        ax.axvline(when, color=TEXT_SECONDARY, linewidth=0.9, linestyle=style, zorder=1)
        label = ms.LABELS[row["milestone"]]
        if row["status"] != "verified":
            label += " *"
        near_right = (mdates.date2num(when) - left) / (right - left) > 0.8
        ax.annotate(
            label,
            xy=(when, 1.0),
            xycoords=("data", "axes fraction"),
            xytext=(-3 if near_right else 3, -4 - 11 * (i % 4)),
            textcoords="offset points",
            fontsize=8,
            color=TEXT_SECONDARY,
            va="top",
            ha="right" if near_right else "left",
            bbox={"facecolor": SURFACE, "edgecolor": "none", "pad": 0.5, "alpha": 0.8},
        )


def plot_joiner(
    country: str,
    spreads: pd.DataFrame,
    groups: dict[str, pd.Series],
    milestones: pd.DataFrame,
    out_path: Path,
) -> Path:
    """Spread of one later joiner vs Bund over its full range, with comparison medians."""
    fig, ax = plt.subplots(figsize=(12, 6), dpi=150)
    fig.patch.set_facecolor(SURFACE)
    _style(ax)

    own = spreads[country].dropna()
    start, end = own.index.min(), spreads.index.max()
    for slot, (label, series) in enumerate(groups.items(), start=1):
        s = series.loc[start:end]
        ax.plot(_x(s.index), s.to_numpy(), color=SERIES[slot], linewidth=1.5, label=label)
    s = spreads[country].loc[start:end]
    ax.plot(_x(s.index), s.to_numpy(), color=SERIES[0], linewidth=2.5, label=country, zorder=5)

    ax.set_xlim(_x(pd.PeriodIndex([start]))[0], _x(pd.PeriodIndex([end]))[0])
    _milestone_lines(ax, milestones)
    ax.set_ylabel("Spread vs Bund (basis points)", color=TEXT_PRIMARY, fontsize=10)
    ax.set_title(
        f"{country}: 10-year spread vs Bund and comparison-group medians, {start} to {end}",
        color=TEXT_PRIMARY,
        fontsize=12,
        loc="left",
    )
    ax.legend(loc="upper right", bbox_to_anchor=(1.0, -0.08), ncol=5, frameon=False, fontsize=9)
    fig.text(
        0.01,
        0.01,
        NOTE + "\n* Milestone date not yet verified against an official source.",
        fontsize=7,
        color=TEXT_SECONDARY,
        va="bottom",
    )
    fig.subplots_adjust(left=0.07, right=0.98, top=0.92, bottom=0.22)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, facecolor=SURFACE)
    plt.close(fig)
    return out_path


def plot_founders(
    spreads: pd.DataFrame, countries: tuple[str, ...], median: pd.Series, out_path: Path
) -> Path:
    """Small multiples: each founding member's spread, with the 9-country median in gray."""
    fig, axes = plt.subplots(3, 3, figsize=(12, 8), dpi=150, sharex=True, sharey=True)
    fig.patch.set_facecolor(SURFACE)
    entry = pd.Timestamp("1999-01-01")
    for ax, country in zip(axes.flat, countries, strict=True):
        _style(ax)
        m = median.dropna()
        ax.plot(_x(m.index), m.to_numpy(), color=TEXT_SECONDARY, linewidth=1.0)
        s = spreads[country]
        s = s.loc[s.first_valid_index() :]
        ax.plot(_x(s.index), s.to_numpy(), color=SERIES[0], linewidth=1.5)
        ax.axvline(entry, color=TEXT_SECONDARY, linewidth=0.9)
        ax.set_title(country, color=TEXT_PRIMARY, fontsize=10, loc="left")
        ax.xaxis.set_major_locator(mdates.YearLocator(base=8))
        ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    fig.suptitle(
        "Founding members: 10-year spread vs Bund (basis points), full range. "
        "Gray = 9-country median; vertical line = euro start (1999-01)",
        color=TEXT_PRIMARY,
        fontsize=11,
        x=0.01,
        ha="left",
    )
    fig.text(0.01, 0.01, NOTE, fontsize=7, color=TEXT_SECONDARY, va="bottom")
    fig.subplots_adjust(left=0.06, right=0.98, top=0.9, bottom=0.12, hspace=0.3)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, facecolor=SURFACE)
    plt.close(fig)
    return out_path
