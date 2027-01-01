"""Figures and tables for the research report (report/report_en.md).

Run with:  uv run python -m euro_adoption_spreads.report_figures
Needs data/raw/irs_10y.csv (check_data), reference/milestones.csv and
outputs/tables/phase_changes.csv (analyze). Writes outputs/figures/report/ and two
tables in outputs/tables/. Descriptive only: nothing here is a test.
"""

from __future__ import annotations

import argparse
import textwrap
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.dates as mdates  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.colors import ListedColormap  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402

from euro_adoption_spreads import analysis, config, ecb, quality, spreads  # noqa: E402
from euro_adoption_spreads import milestones as ms  # noqa: E402
from euro_adoption_spreads.plots import (  # noqa: E402
    GRID,
    SERIES,
    SURFACE,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
    _style,
)

JOINERS = tuple(e.country for e in config.ADOPTION_EVENTS)
ENTRY = {e.country: e.entry for e in config.ADOPTION_EVENTS}
SOURCE = "Source: ECB IRS (monthly 10-year convergence yields)."
ROLE = {
    **{c: "Founding member" for c in config.CHART_A_COUNTRIES},
    config.BASE_COUNTRY: "Benchmark (founding member)",
    **{c: "Later joiner" for c in JOINERS},
    **{c: "Non-adopter comparator" for c in config.NON_ADOPTER_COMPARATORS},
    **{c: "Non-adopter comparator (extra)" for c in config.EXTRA_NON_ADOPTERS},
    **{c: "Comparator for GR" for c in config.GR_COMPARATORS},
}
CURRENCY = {e.country: e.legacy_currency for e in config.ADOPTION_EVENTS}
MILESTONE_COLS = (
    "eu_accession",
    "erm_entry",
    "erm2_entry",
    "convergence_report",
    "council_decision",
    "euro_entry",
)


def _save(fig: plt.Figure, path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, facecolor=SURFACE)
    plt.close(fig)
    return path


def _caption(fig: plt.Figure, text: str) -> None:
    width = int(fig.get_figwidth() * 17)
    wrapped = "\n".join(textwrap.fill(part, width) for part in text.split("\n"))
    fig.text(0.01, 0.01, wrapped, fontsize=7, color=TEXT_SECONDARY, va="bottom")


def _x(index: pd.PeriodIndex) -> pd.DatetimeIndex:
    return index.to_timestamp()


# ---------------------------------------------------------------- tables


def country_dates_table(table: pd.DataFrame, countries: list[str]) -> pd.DataFrame:
    """Table 2: role, currency and milestone dates (verified dates only; blank otherwise)."""
    rows = []
    for c in countries:
        sub = table[(table["country"] == c) & (table["status"] == "verified")]
        dates = sub.groupby("milestone")["date"].first()
        rows.append(
            {
                "country": c,
                "role": ROLE.get(c, ""),
                "legacy_currency": CURRENCY.get(c, ""),
                **{m: dates.get(m, "") for m in MILESTONE_COLS},
            }
        )
    return pd.DataFrame(rows)


def descriptive_table(
    yields: pd.DataFrame, spr: pd.DataFrame, countries: list[str]
) -> pd.DataFrame:
    """Table 3: coverage and level statistics of yields (%) and spreads (bp), unmasked."""
    snapshots = ("1999-01", "2007-12", "2012-07", str(yields.index.max()))
    rows = []
    for c in countries:
        y = yields[c].dropna()
        s = spr[c].dropna() if c in spr else pd.Series(dtype=float)
        stale = sum(r["months"] for r in quality.stale_runs(yields[c]))
        row = {
            "country": c,
            "first_month": str(y.index.min()),
            "last_month": str(y.index.max()),
            "months": len(y),
            "stale_months": stale,
            "stale_share_pct": round(100 * stale / len(y), 1),
            "yield_mean_pct": round(y.mean(), 2),
            "yield_min_pct": round(y.min(), 2),
            "yield_max_pct": round(y.max(), 2),
        }
        if c != config.BASE_COUNTRY:
            row |= {
                "spread_mean_bp": round(s.mean(), 0),
                "spread_min_bp": round(s.min(), 0),
                "spread_max_bp": round(s.max(), 0),
            }
            for p in snapshots:
                v = spr[c].get(pd.Period(p, "M"), np.nan)
                row[f"spread_{p}_bp"] = round(v, 0) if pd.notna(v) else np.nan
        rows.append(row)
    return pd.DataFrame(rows)


# ---------------------------------------------------------------- figures


def fig_yield_history(yields: pd.DataFrame, path: Path) -> Path:
    """Intro: German yield, founding-member median and each later joiner, full range."""
    fig, ax = plt.subplots(figsize=(12, 6), dpi=150)
    fig.patch.set_facecolor(SURFACE)
    _style(ax)
    for i, c in enumerate(JOINERS):
        (h,) = ax.plot(_x(yields.index), yields[c], color="#c8c8c8", linewidth=0.9)
        if i == 0:
            h.set_label("Later joiners (one line each)")
    founders = spreads.group_median(yields, config.CHART_A_COUNTRIES)
    ax.plot(
        _x(yields.index), founders, color=SERIES[1], linewidth=2, label="Founding-member median"
    )
    ax.plot(
        _x(yields.index), yields[config.BASE_COUNTRY], color=SERIES[0], linewidth=2, label="Germany"
    )
    ax.axvline(pd.Timestamp("1999-01-01"), color=TEXT_PRIMARY, linewidth=1)
    ax.text(
        pd.Timestamp("1999-06-01"),
        ax.get_ylim()[1] * 0.95,
        "Euro launched (1999)",
        fontsize=8,
        color=TEXT_SECONDARY,
    )
    ax.set_ylabel("10-year government bond yield (%)", color=TEXT_PRIMARY)
    ax.set_title(
        "Long-term yields converged in the 1990s, diverged in 2010-12 and drew closer again",
        color=TEXT_PRIMARY,
        loc="left",
        fontsize=12,
    )
    ax.legend(frameon=False, fontsize=9, loc="upper right")
    _caption(
        fig,
        SOURCE + " Original values (no month removed). Gray lines: GR, SI, CY, MT, SK, LV, LT, HR, "
        "BG. Flat gray segments are runs of unchanged values (Section 2.3). "
        "Median only for months where all nine founding members have a value.",
    )
    fig.subplots_adjust(left=0.07, right=0.98, top=0.92, bottom=0.12)
    return _save(fig, path)


def fig_dumbbell(phases: pd.DataFrame, path: Path) -> Path:
    """Intro: spread at month -60 and at entry for each later joiner (original values)."""
    d = phases[(phases["measure"] == "spread_vs_bund") & (phases["data"] == "unmasked")]
    d = d.set_index("country").loc[list(JOINERS)].iloc[::-1]
    fig, ax = plt.subplots(figsize=(10, 6), dpi=150)
    fig.patch.set_facecolor(SURFACE)
    ax.set_facecolor(SURFACE)
    ax.grid(axis="x", color=GRID, linewidth=0.8)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    y = np.arange(len(d))
    for yi, (_, r) in zip(y, d.iterrows(), strict=True):
        ax.plot([r["s_start"], r["s_entry"]], [yi, yi], color="#bdbdbd", linewidth=2, zorder=1)
    ax.scatter(d["s_start"], y, s=70, color=SERIES[1], zorder=3, label="5 years before entry (-60)")
    ax.scatter(d["s_entry"], y, s=70, color=SERIES[0], zorder=3, label="At euro entry (0)")
    for yi, (_, r) in zip(y, d.iterrows(), strict=True):
        x = max(r["s_start"], r["s_entry"])
        ax.annotate(
            f"{r['s_start'] - r['s_entry']:+.0f} bp",
            (x, yi),
            xytext=(8, -3),
            textcoords="offset points",
            fontsize=8,
            color=TEXT_SECONDARY,
        )
    ax.set_yticks(y, [f"{c} ({ENTRY[c].year})" for c in d.index])
    ax.axvline(0, color=TEXT_SECONDARY, linewidth=0.8)
    ax.set_xlabel("Spread vs Bund (bp); label = narrowing (start minus entry)", color=TEXT_PRIMARY)
    ax.set_title(
        "How much did spreads narrow before euro entry?",
        color=TEXT_PRIMARY,
        loc="left",
        fontsize=12,
    )
    ax.legend(frameon=False, fontsize=9, loc="lower right")
    _caption(
        fig,
        SOURCE + " Each value is the mean of the months within +/-2 months of the anchor month. "
        "Original values, including months where the yield is unchanged (see Section 2.3).",
    )
    fig.subplots_adjust(left=0.12, right=0.95, top=0.92, bottom=0.14)
    return _save(fig, path)


MARKERS = {
    "eu_accession": ("s", SERIES[2], "EU accession"),
    "erm_entry": ("D", SERIES[6], "ERM entry (pre-1999)"),
    "erm2_entry": ("^", SERIES[3], "ERM II entry"),
    "convergence_report": ("v", SERIES[4], "Convergence report"),
    "council_decision": ("o", SERIES[1], "Council decision"),
    "euro_entry": ("*", SERIES[0], "Euro entry"),
}


def fig_timeline(table: pd.DataFrame, path: Path) -> Path:
    """Section 2.1: milestones of each later joiner on a calendar axis."""
    fig, ax = plt.subplots(figsize=(12, 5.5), dpi=150)
    fig.patch.set_facecolor(SURFACE)
    ax.set_facecolor(SURFACE)
    ax.grid(axis="x", color=GRID, linewidth=0.8)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    order = list(JOINERS)[::-1]
    for yi, c in enumerate(order):
        sub = table[(table["country"] == c) & (table["date"] != "")]
        dates = pd.to_datetime(sub["date"].str.slice(0, 10), format="mixed")
        ax.plot([dates.min(), dates.max()], [yi, yi], color="#d0d0d0", linewidth=2, zorder=1)
        for _, r in sub.iterrows():
            if r["milestone"] not in MARKERS:
                continue
            m, col, _ = MARKERS[r["milestone"]]
            ax.scatter(
                pd.to_datetime(r["date"][:10]),
                yi,
                marker=m,
                s=140 if m == "*" else 55,
                color=col,
                edgecolor=SURFACE,
                linewidth=0.8,
                zorder=3,
            )
    ax.set_yticks(range(len(order)), order)
    ax.set_xlim(pd.Timestamp("1997-01-01"), pd.Timestamp("2027-01-01"))
    gr = order.index("GR")
    ax.annotate(
        "EU accession 1 Jan 1981",
        (pd.Timestamp("1997-01-01"), gr),
        xytext=(4, 7),
        textcoords="offset points",
        fontsize=8,
        color=TEXT_SECONDARY,
    )
    ax.xaxis.set_major_locator(mdates.YearLocator(2))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    handles = [
        plt.Line2D([], [], marker=m, linestyle="", color=col, markersize=9 if m == "*" else 7)
        for m, col, _ in MARKERS.values()
    ]
    ax.legend(
        handles,
        [lab for *_, lab in MARKERS.values()],
        frameon=False,
        fontsize=8,
        ncol=6,
        loc="upper center",
        bbox_to_anchor=(0.5, -0.08),
    )
    ax.set_title(
        "Road to the euro: from EU accession to euro entry, later joiners",
        color=TEXT_PRIMARY,
        loc="left",
        fontsize=12,
    )
    _caption(
        fig,
        "Source: reference/milestones.csv (EU country pages, ECB and EMI convergence reports, "
        "Council decisions on EUR-Lex). Only dated milestones are shown; the GR convergence "
        "report date is not verified. The convergence report comes 1-2 months before the Council "
        "decision, so its marker is partly hidden. SK's ERM II revaluation (2007) is not shown.",
    )
    fig.subplots_adjust(left=0.05, right=0.98, top=0.92, bottom=0.2)
    return _save(fig, path)


def fig_yield_levels(yields: pd.DataFrame, path: Path) -> Path:
    """Section 2.4: each later joiner's yield next to the German yield, full range."""
    fig, axes = plt.subplots(3, 3, figsize=(13, 9), dpi=150, sharex=True)
    fig.patch.set_facecolor(SURFACE)
    x = _x(yields.index)
    for ax, c in zip(axes.flat, JOINERS, strict=True):
        _style(ax)
        ax.plot(x, yields[config.BASE_COUNTRY], color=SERIES[1], linewidth=1.2)
        ax.plot(x, yields[c], color=SERIES[0], linewidth=1.6)
        ax.axvline(pd.Timestamp(ENTRY[c]), color=TEXT_PRIMARY, linewidth=1)
        ax.set_title(
            f"{c} (euro entry {ENTRY[c].year})", color=TEXT_PRIMARY, fontsize=9, loc="left"
        )
        ax.xaxis.set_major_locator(mdates.YearLocator(8))
        ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    fig.legend(
        [plt.Line2D([], [], color=SERIES[0], linewidth=1.6), plt.Line2D([], [], color=SERIES[1])],
        ["Country 10-year yield", "German 10-year yield"],
        frameon=False,
        ncol=2,
        loc="lower center",
        bbox_to_anchor=(0.5, 0.04),
        fontsize=9,
    )
    fig.suptitle(
        "10-year yields (%) of later joiners and Germany; vertical line = euro entry; own y-scales",
        color=TEXT_PRIMARY,
        x=0.01,
        ha="left",
        fontsize=11,
    )
    _caption(
        fig, SOURCE + " Original values. Before entry, yields may refer to national-currency bonds."
    )
    fig.subplots_adjust(left=0.05, right=0.98, top=0.93, bottom=0.12, hspace=0.3)
    return _save(fig, path)


def fig_quality_map(yields: pd.DataFrame, countries: list[str], path: Path) -> Path:
    """Section 2.3: for each country and month, value / unchanged-value run / no value."""
    idx = pd.period_range("1993-01", yields.index.max(), freq="M")
    grid = np.zeros((len(countries), len(idx)))
    for i, c in enumerate(countries):
        s = yields[c].reindex(idx)
        row = np.where(s.notna(), 1, 0).astype(float)
        for r in quality.stale_runs(s):
            a = idx.get_loc(pd.Period(r["start"], "M"))
            b = idx.get_loc(pd.Period(r["end"], "M"))
            row[a : b + 1] = 2
        grid[i] = row
    fig, ax = plt.subplots(figsize=(12, 7.5), dpi=150)
    fig.patch.set_facecolor(SURFACE)
    cmap = ListedColormap(["#ffffff", "#cfe2f7", SERIES[1]])
    ax.imshow(grid, aspect="auto", cmap=cmap, vmin=0, vmax=2, interpolation="nearest")
    ax.set_yticks(range(len(countries)), countries, fontsize=8)
    years = [i for i, p in enumerate(idx) if p.month == 1 and p.year % 4 == 1]
    ax.set_xticks(years, [str(idx[i].year) for i in years], fontsize=8)
    for i in range(len(countries) + 1):
        ax.axhline(i - 0.5, color=GRID, linewidth=0.6)
    for side in ax.spines.values():
        side.set_color(GRID)
    ax.legend(
        [
            Patch(facecolor="#cfe2f7"),
            Patch(facecolor=SERIES[1]),
            Patch(facecolor="#ffffff", edgecolor=GRID),
        ],
        ["Value changes from month to month", "Value unchanged for 3+ months", "No value"],
        frameon=False,
        fontsize=8,
        ncol=3,
        loc="upper center",
        bbox_to_anchor=(0.5, -0.05),
    )
    ax.set_title(
        "Where the yield data are thin: runs of unchanged monthly values (1993 to latest month)",
        color=TEXT_PRIMARY,
        loc="left",
        fontsize=12,
    )
    _caption(
        fig,
        SOURCE + " Rows: Germany, founding members, later joiners, comparators. "
        "Orange months are treated as 'no market price' in the main analysis.",
    )
    fig.subplots_adjust(left=0.06, right=0.98, top=0.93, bottom=0.13)
    return _save(fig, path)


def _included(phases: pd.DataFrame, data: str = "masked") -> pd.DataFrame:
    d = phases[(phases["measure"] == "spread_vs_bund") & (phases["data"] == data)]
    return d[d["included"]].set_index("country")


def fig_progress(spr_masked: pd.DataFrame, phases: pd.DataFrame, path: Path) -> Path:
    """Section 4.2: share of the total narrowing reached in each month (0% at -60, 100% at 0)."""
    inc = _included(phases)
    inc = inc[inc["narrowing_total"] > 0]
    fig, axes = plt.subplots(2, 3, figsize=(13, 7), dpi=150, sharex=True, sharey=True)
    fig.patch.set_facecolor(SURFACE)
    lo, hi = -100, 200
    for ax, c in zip(axes.flat, inc.index, strict=False):
        _style(ax)
        r = inc.loc[c]
        s = analysis.to_event_time(spr_masked[c], ENTRY[c])
        prog = 100 * (r["s_start"] - s) / r["narrowing_total"]
        ax.axhspan(0, 100, color="#f3f3f3", zorder=0)
        ax.axhline(100, color=TEXT_SECONDARY, linewidth=0.8, linestyle="--")
        ax.plot(prog.index, prog.clip(lo, hi).to_numpy(), color=SERIES[0], linewidth=1.8)
        dec = r["offset_council_decision"]
        ax.axvline(dec, color=SERIES[1], linewidth=1.4)
        ax.axvline(0, color=TEXT_PRIMARY, linewidth=1.2)
        ax.set_ylim(lo, hi)
        ax.set_xlim(*analysis.WINDOW)
        ax.set_title(
            f"{c}: total {r['narrowing_total']:.0f} bp; at decision "
            f"{100 * r['share_before_decision']:.0f}%",
            color=TEXT_PRIMARY,
            fontsize=9,
            loc="left",
        )
    for ax in axes.flat[len(inc) :]:
        ax.set_visible(False)
    for ax in axes[-1]:
        ax.set_xlabel("Months relative to euro entry", color=TEXT_SECONDARY, fontsize=8)
    fig.legend(
        [
            plt.Line2D([], [], color=SERIES[0], linewidth=1.8),
            plt.Line2D([], [], color=SERIES[1], linewidth=1.4),
            plt.Line2D([], [], color=TEXT_PRIMARY, linewidth=1.2),
        ],
        ["Share of total narrowing reached (%)", "Council decision", "Euro entry"],
        frameon=False,
        ncol=3,
        loc="lower center",
        bbox_to_anchor=(0.5, 0.05),
        fontsize=9,
    )
    fig.suptitle(
        "By the Council decision, most countries had already reached the narrowing seen at entry",
        color=TEXT_PRIMARY,
        x=0.01,
        ha="left",
        fontsize=12,
    )
    _caption(
        fig,
        SOURCE + " Share = (S(-60) - S(t)) / (S(-60) - S(0)), with S(-60) and S(0) the anchor "
        "means (+/-2 months). Stale months removed. Values are clipped to -100%..200%. "
        "HR's total is only 30 bp, so its monthly share swings widely.",
    )
    fig.subplots_adjust(left=0.06, right=0.98, top=0.9, bottom=0.17, hspace=0.3)
    return _save(fig, path)


def fig_phase_bars(phases: pd.DataFrame, path: Path) -> Path:
    """Section 4.2: narrowing before the decision vs between decision and entry."""
    inc = _included(phases).iloc[::-1]
    fig, ax = plt.subplots(figsize=(10, 5.5), dpi=150)
    fig.patch.set_facecolor(SURFACE)
    ax.set_facecolor(SURFACE)
    ax.grid(axis="x", color=GRID, linewidth=0.8)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    y = np.arange(len(inc))
    h = 0.38
    ax.barh(
        y + h / 2,
        inc["narrowing_before_decision"],
        height=h,
        color=SERIES[0],
        label="Start (-60) to Council decision",
    )
    ax.barh(
        y - h / 2,
        inc["narrowing_decision_to_entry"],
        height=h,
        color=SERIES[1],
        label="Council decision to entry",
    )
    for yi, (_, r) in zip(y, inc.iterrows(), strict=True):
        for off, v in (
            (h / 2, r["narrowing_before_decision"]),
            (-h / 2, r["narrowing_decision_to_entry"]),
        ):
            ax.annotate(
                f"{v:+.0f}",
                (v, yi + off),
                xytext=(4 if v >= 0 else -4, 0),
                textcoords="offset points",
                ha="left" if v >= 0 else "right",
                va="center",
                fontsize=8,
                color=TEXT_PRIMARY,
            )
    ax.axvline(0, color=TEXT_SECONDARY, linewidth=0.8)
    ax.set_yticks(y, inc.index)
    ax.set_xlabel("Narrowing of spread vs Bund (bp); negative = widening", color=TEXT_PRIMARY)
    ax.set_title(
        "Almost all narrowing happened before the Council decision",
        color=TEXT_PRIMARY,
        loc="left",
        fontsize=12,
    )
    ax.legend(frameon=False, fontsize=9, loc="lower right")
    _caption(
        fig,
        SOURCE + " Anchor means (+/-2 months); stale months removed. CY and BG are excluded "
        "(anchors missing after removing stale months).",
    )
    fig.subplots_adjust(left=0.08, right=0.95, top=0.92, bottom=0.18)
    return _save(fig, path)


MEASURE_LABEL = {
    "spread_vs_bund": "Spread vs Bund",
    "minus_founders_median": "Minus founding-member median",
    "non_adopters": "Minus non-adopter median",
}


def fig_robustness(phases: pd.DataFrame, path: Path) -> Path:
    """Section 4.3: share before decision by measure and data version."""
    d = phases.copy()
    d["m"] = d["measure"].where(d["measure"].isin(MEASURE_LABEL), "non_adopters")
    countries = list(JOINERS)[::-1]
    fig, ax = plt.subplots(figsize=(10, 6.5), dpi=150)
    fig.patch.set_facecolor(SURFACE)
    ax.set_facecolor(SURFACE)
    ax.grid(axis="x", color=GRID, linewidth=0.8)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.axvspan(-1, 50, color="#f5f5f5", zorder=0)
    ax.axvline(50, color=TEXT_SECONDARY, linewidth=1, linestyle="--")
    offsets = {"spread_vs_bund": 0.22, "minus_founders_median": 0.0, "non_adopters": -0.22}
    clip = 250
    for slot, (m, label) in enumerate(MEASURE_LABEL.items()):
        for data, filled in (("masked", True), ("unmasked", False)):
            sub = d[(d["m"] == m) & (d["data"] == data)].set_index("country")
            ys, xs = [], []
            for yi, c in enumerate(countries):
                v = sub.loc[c, "share_before_decision"] if c in sub.index else np.nan
                if pd.notna(v):
                    ys.append(yi + offsets[m] + (0.0 if filled else 0.07))
                    xs.append(min(100 * v, clip))
            ax.scatter(
                xs,
                ys,
                s=45,
                marker="o",
                facecolor=SERIES[slot] if filled else SURFACE,
                edgecolor=SERIES[slot],
                linewidth=1.5,
                zorder=3,
                label=f"{label} ({'stale months removed' if filled else 'original values'})",
            )
    ax.set_yticks(range(len(countries)), countries)
    ax.set_xlim(-25, clip + 10)
    ax.set_xlabel(
        "Share of total narrowing that happened before the Council decision (%)",
        color=TEXT_PRIMARY,
    )
    ax.set_ylim(-0.6, len(countries) + 0.1)
    ax.text(
        50,
        len(countries) - 0.35,
        "leans H1  |  leans H2",
        ha="center",
        fontsize=8,
        color=TEXT_SECONDARY,
    )
    ax.set_title(
        "The reading leans H2 for most countries and measures",
        color=TEXT_PRIMARY,
        loc="left",
        fontsize=12,
    )
    ax.legend(frameon=False, fontsize=7.5, loc="upper center", bbox_to_anchor=(0.5, -0.1), ncol=2)
    _caption(
        fig,
        SOURCE + " A share is shown only where total narrowing is positive and the country passes "
        f"the inclusion rule. Values above {clip}% are drawn at {clip}%. "
        "Non-adopter median: PL, CZ, HU (DK, SE, GB for GR). BG has no share in any version "
        "(excluded, or no narrowing with original values).",
    )
    fig.subplots_adjust(left=0.07, right=0.97, top=0.93, bottom=0.27)
    return _save(fig, path)


def fig_post_entry(phases: pd.DataFrame, path: Path) -> Path:
    """Section 4.4: change in the spread over the 24 months after entry."""
    d = phases[(phases["measure"] == "spread_vs_bund") & (phases["data"] == "masked")]
    d = d.set_index("country").loc[list(JOINERS)]
    d = d[d["change_entry_to_post24"].notna()].iloc[::-1]
    fig, ax = plt.subplots(figsize=(9, 5), dpi=150)
    fig.patch.set_facecolor(SURFACE)
    ax.set_facecolor(SURFACE)
    ax.grid(axis="x", color=GRID, linewidth=0.8)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    v = d["change_entry_to_post24"]
    ax.barh(range(len(d)), v, color=[SERIES[1] if x > 0 else SERIES[0] for x in v], height=0.6)
    for yi, x in enumerate(v):
        ax.annotate(
            f"{x:+.0f}",
            (x, yi),
            xytext=(4 if x >= 0 else -4, 0),
            textcoords="offset points",
            ha="left" if x >= 0 else "right",
            va="center",
            fontsize=8,
        )
    ax.axvline(0, color=TEXT_SECONDARY, linewidth=0.8)
    pad = 0.15 * v.abs().max()
    ax.set_xlim(min(v.min(), 0) - pad, max(v.max(), 0) + pad)
    ax.set_yticks(range(len(d)), [f"{c} ({ENTRY[c].year + 2})" for c in d.index])
    ax.set_xlabel(
        "Change in spread vs Bund, entry to +24 months (bp); positive = wider", color=TEXT_PRIMARY
    )
    ax.set_title(
        "After entry: spreads widened in SI and MT and narrowed in the other countries shown",
        color=TEXT_PRIMARY,
        loc="left",
        fontsize=12,
    )
    missing = [c for c in JOINERS if c not in d.index]
    _caption(
        fig,
        SOURCE
        + " Label = year of month +24. Orange = widening, blue = narrowing. Stale months removed; "
        f"not shown (anchor missing): {', '.join(missing)}.",
    )
    fig.subplots_adjust(left=0.12, right=0.95, top=0.9, bottom=0.2)
    return _save(fig, path)


# ---------------------------------------------------------------- pipeline


def run(raw_csv: Path, milestone_csv: Path, tables_dir: Path, fig_dir: Path) -> list[Path]:
    irs = ecb.parse_csv(raw_csv.read_text(encoding="utf-8"))
    irs = irs[irs["FREQ"] == "M"]
    yields = spreads.country_yields(irs)
    spr = spreads.spreads_bp(yields)
    spr_masked = spreads.spreads_bp(analysis.mask_stale(yields))
    table = ms.load(milestone_csv)
    phases = pd.read_csv(tables_dir / "phase_changes.csv")

    countries = (
        [config.BASE_COUNTRY]
        + list(config.CHART_A_COUNTRIES)
        + list(JOINERS)
        + list(config.NON_ADOPTER_COMPARATORS)
        + list(config.EXTRA_NON_ADOPTERS)
        + list(config.GR_COMPARATORS)
    )
    country_dates_table(table, countries).to_csv(
        tables_dir / "report_country_dates.csv", index=False
    )
    descriptive_table(yields, spr, countries).to_csv(
        tables_dir / "report_descriptive_stats.csv", index=False
    )
    return [
        fig_yield_history(yields, fig_dir / "yield_history.png"),
        fig_dumbbell(phases, fig_dir / "narrowing_dumbbell.png"),
        fig_timeline(table, fig_dir / "timeline.png"),
        fig_yield_levels(yields, fig_dir / "yield_levels.png"),
        fig_quality_map(yields, countries, fig_dir / "quality_map.png"),
        fig_progress(spr_masked, phases, fig_dir / "progress.png"),
        fig_phase_bars(phases, fig_dir / "phase_bars.png"),
        fig_robustness(phases, fig_dir / "robustness.png"),
        fig_post_entry(phases, fig_dir / "post_entry.png"),
    ]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw", type=Path, default=Path("data/raw/irs_10y.csv"))
    parser.add_argument("--milestones", type=Path, default=Path("reference/milestones.csv"))
    parser.add_argument("--tables-dir", type=Path, default=Path("outputs/tables"))
    parser.add_argument("--fig-dir", type=Path, default=Path("outputs/figures/report"))
    args = parser.parse_args()
    for p in run(args.raw, args.milestones, args.tables_dir, args.fig_dir):
        print(p.as_posix())


if __name__ == "__main__":
    main()
