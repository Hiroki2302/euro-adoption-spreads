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
    stale: list[dict] | None = None,
) -> Path:
    """Spread of one later joiner vs Bund over its full range, with comparison medians.

    `stale` lists runs of unchanged yield values for the country; they are shaded.
    """
    fig, ax = plt.subplots(figsize=(12, 6), dpi=150)
    fig.patch.set_facecolor(SURFACE)
    _style(ax)
    for run in stale or []:
        ax.axvspan(
            pd.Period(run["start"], "M").to_timestamp(),
            (pd.Period(run["end"], "M") + 1).to_timestamp(),
            color=GRID,
            alpha=0.9,
            linewidth=0,
            zorder=0,
        )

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
        NOTE
        + "\n* Milestone date not yet verified against an official source. "
        + "Gray bands: the country's yield is unchanged for 3+ consecutive months "
        + "(possibly no market price; see reference/data_quality_notes.csv).",
        fontsize=7,
        color=TEXT_SECONDARY,
        va="bottom",
    )
    fig.subplots_adjust(left=0.07, right=0.98, top=0.92, bottom=0.22)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, facecolor=SURFACE)
    plt.close(fig)
    return out_path


def event_time(series: pd.Series, entry: pd.Timestamp) -> pd.Series:
    """Re-index a monthly series by months relative to the entry month (entry = 0)."""
    entry_month = pd.Period(entry, freq="M")
    s = series.loc[series.first_valid_index() :]
    offsets = [(p - entry_month).n for p in s.index]
    return pd.Series(s.to_numpy(), index=offsets, name=series.name)


ZOOM_TOP_BP = 700


def plot_event_time(spreads: pd.DataFrame, events, out_path: Path) -> Path:
    """All later joiners on one chart, x = months relative to euro entry (0).

    Top panel: full scale. Bottom panel: the same lines with the y-axis cut at
    ZOOM_TOP_BP so that smaller spreads stay readable. Nine series exceed the eight
    categorical slots, so the ninth reuses slot 1 with a dashed line (composite
    encoding) and every line is also named at its end.
    """
    fig, (top, bottom) = plt.subplots(
        2, 1, figsize=(12, 9), dpi=150, sharex=True, gridspec_kw={"height_ratios": [1, 1.6]}
    )
    fig.patch.set_facecolor(SURFACE)
    lo, hi = 0, 0
    for i, event in enumerate(events):
        s = event_time(spreads[event.country], pd.Timestamp(event.entry))
        lo, hi = min(lo, s.index.min()), max(hi, s.index.max())
        color = SERIES[i % len(SERIES)]
        dash = "--" if i >= len(SERIES) else "-"
        label = f"{event.country} (entry {event.entry:%Y-%m})"
        for ax in (top, bottom):
            ax.plot(s.index, s.to_numpy(), color=color, linestyle=dash, linewidth=1.5, label=label)
        last = s.dropna()
        y_end = last.iloc[-1]
        if y_end <= ZOOM_TOP_BP:
            bottom.annotate(
                event.country,
                xy=(last.index[-1], y_end),
                xytext=(4, 0),
                textcoords="offset points",
                fontsize=8,
                color=TEXT_PRIMARY,
                va="center",
            )
    for ax in (top, bottom):
        _style(ax)
        ax.axvline(0, color=TEXT_PRIMARY, linewidth=1.0)
        ax.set_xlim(lo, hi + 12)
    top.annotate(
        "Euro entry (month 0)",
        xy=(0, 1.0),
        xycoords=("data", "axes fraction"),
        xytext=(4, -4),
        textcoords="offset points",
        fontsize=8,
        color=TEXT_SECONDARY,
        va="top",
    )
    y_min = min(spreads[e.country].min() for e in events)
    bottom.set_ylim(min(-50, y_min - 25), ZOOM_TOP_BP)
    top.set_ylabel("Spread vs Bund (bp)\nfull scale", color=TEXT_PRIMARY, fontsize=10)
    bottom.set_ylabel(
        f"Spread vs Bund (bp)\ny-axis cut at {ZOOM_TOP_BP} bp", color=TEXT_PRIMARY, fontsize=10
    )
    bottom.set_xlabel("Months relative to euro entry (entry month = 0)", color=TEXT_PRIMARY)
    top.set_title(
        "Later joiners: 10-year spread vs Bund by months relative to euro entry, full data range",
        color=TEXT_PRIMARY,
        fontsize=12,
        loc="left",
    )
    bottom.legend(loc="upper left", bbox_to_anchor=(0.0, -0.14), ncol=5, frameon=False, fontsize=9)
    fig.text(
        0.01,
        0.01,
        NOTE + "\nBottom panel shows the same lines as the top panel with the y-axis cut at "
        f"{ZOOM_TOP_BP} bp; values above it are off-scale there, not removed.",
        fontsize=7,
        color=TEXT_SECONDARY,
        va="bottom",
    )
    fig.subplots_adjust(left=0.08, right=0.97, top=0.94, bottom=0.2, hspace=0.08)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, facecolor=SURFACE)
    plt.close(fig)
    return out_path


MILESTONE_STYLE = {
    "erm2_entry": ("--", "ERM II"),
    "convergence_report": (":", "Report"),
    "council_decision": ("-", "Decision"),
}


def plot_event_window_grid(
    panels: list[dict], window: tuple[int, int], out_path: Path, caption: str
) -> Path:
    """Chart B: one panel per later joiner, months relative to entry on x.

    Each panel dict has: country, title, masked, original, groups (label -> Series),
    offsets (milestone -> int | None). Series are indexed by event month.
    """
    fig, axes = plt.subplots(3, 3, figsize=(13, 10), dpi=150, sharex=True)
    fig.patch.set_facecolor(SURFACE)
    handles = {}
    for ax, p in zip(axes.flat, panels, strict=True):
        _style(ax)
        ax.plot(p["original"].index, p["original"].to_numpy(), color="#bdbdbd", linewidth=1.0)
        for slot, (label, s) in enumerate(p["groups"].items(), start=1):
            (h,) = ax.plot(s.index, s.to_numpy(), color=SERIES[slot], linewidth=1.2)
            handles[label] = h
        (h,) = ax.plot(p["masked"].index, p["masked"].to_numpy(), color=SERIES[0], linewidth=2.0)
        handles["Country spread (stale months removed)"] = h
        for name, off in p["offsets"].items():
            if off is not None:
                style, _ = MILESTONE_STYLE[name]
                ax.axvline(off, color=TEXT_SECONDARY, linewidth=0.9, linestyle=style)
        ax.axvline(0, color=TEXT_PRIMARY, linewidth=1.2)
        ax.set_xlim(*window)
        ax.set_title(p["title"], color=TEXT_PRIMARY, fontsize=9, loc="left")
    gray = plt.Line2D([], [], color="#bdbdbd", linewidth=1.0)
    handles["Original values (incl. stale months)"] = gray
    for style, label in MILESTONE_STYLE.values():
        handles[label] = plt.Line2D([], [], color=TEXT_SECONDARY, linewidth=0.9, linestyle=style)
    handles["Euro entry"] = plt.Line2D([], [], color=TEXT_PRIMARY, linewidth=1.2)
    fig.legend(
        handles.values(),
        handles.keys(),
        loc="lower center",
        ncol=4,
        frameon=False,
        fontsize=8,
        bbox_to_anchor=(0.5, 0.06),
    )
    fig.suptitle(
        "Chart B: 10-year spread vs Bund (bp), months relative to euro entry "
        f"({window[0]} to +{window[1]}); each panel has its own y-scale",
        color=TEXT_PRIMARY,
        fontsize=11,
        x=0.01,
        ha="left",
    )
    fig.text(0.01, 0.005, caption, fontsize=7, color=TEXT_SECONDARY, va="bottom")
    fig.subplots_adjust(left=0.06, right=0.98, top=0.93, bottom=0.17, hspace=0.35, wspace=0.18)
    for ax in axes[-1]:
        ax.set_xlabel("Months relative to entry", color=TEXT_SECONDARY, fontsize=8)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, facecolor=SURFACE)
    plt.close(fig)
    return out_path


def plot_h3_scatter(table: pd.DataFrame, rho: float, n: int, out_path: Path) -> Path:
    """H3: pre-entry FX volatility vs total narrowing (included countries only)."""
    fig, ax = plt.subplots(figsize=(9, 6), dpi=150)
    fig.patch.set_facecolor(SURFACE)
    _style(ax)
    ax.grid(axis="x", color=GRID, linewidth=0.8)
    shown = table.dropna(subset=["narrowing_total"])
    for _, r in shown.iterrows():
        fixed = bool(r["near_fixed"])
        ax.scatter(
            r["fx_vol_annualised_pct"],
            r["narrowing_total"],
            s=70,
            facecolor=SURFACE if fixed else SERIES[0],
            edgecolor=SERIES[0],
            linewidth=2,
            zorder=3,
        )
        ax.annotate(
            r["country"],
            (r["fx_vol_annualised_pct"], r["narrowing_total"]),
            xytext=(6, 4),
            textcoords="offset points",
            fontsize=9,
            color=TEXT_PRIMARY,
        )
    ax.set_xlabel(
        "FX volatility vs euro, 24 months before entry (annualised %, daily log changes)",
        color=TEXT_PRIMARY,
        fontsize=10,
    )
    ax.set_ylabel(
        "Narrowing of spread vs Bund, month -60 to entry (bp)", color=TEXT_PRIMARY, fontsize=10
    )
    ax.set_title(
        "H3: FX volatility before entry vs spread narrowing",
        color=TEXT_PRIMARY,
        fontsize=12,
        loc="left",
    )
    excluded = ", ".join(table.loc[table["narrowing_total"].isna(), "country"]) or "none"
    fig.text(
        0.01,
        0.01,
        f"Hollow marker: near-fixed currency (volatility below 1% a year; data-based flag). "
        f"Spearman rank correlation (reference only, no test): {rho:.2f}, n = {n}.\n"
        f"Not shown (missing anchors after removing stale months): {excluded}. "
        "Sources: ECB EXR (daily), ECB IRS (monthly).",
        fontsize=7,
        color=TEXT_SECONDARY,
        va="bottom",
    )
    fig.subplots_adjust(left=0.1, right=0.97, top=0.92, bottom=0.18)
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
