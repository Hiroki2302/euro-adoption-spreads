"""Descriptive analysis following the reading rules in CLAUDE.md (Issue #9).

No tests of significance: every output is a number to read next to a chart.
"""

from __future__ import annotations

import math

import numpy as np
import pandas as pd

from euro_adoption_spreads import config, quality, spreads

WINDOW = (-60, 24)
ANCHOR_HALF_WIDTH = 2
NEAR_FIXED_VOL_PCT = 1.0
ANCHOR_MILESTONES = ("erm2_entry", "convergence_report", "council_decision")


def mask_stale(yields: pd.DataFrame, min_len: int = quality.MIN_RUN_MONTHS) -> pd.DataFrame:
    """Set every month inside a run of `min_len`+ identical values to NaN (rule 1)."""
    out = yields.copy()
    for col in out.columns:
        for run in quality.stale_runs(out[col], min_len):
            out.loc[pd.Period(run["start"], "M") : pd.Period(run["end"], "M"), col] = np.nan
    return out


def to_event_time(series: pd.Series, entry) -> pd.Series:
    """Series indexed by months relative to the entry month, over the main window."""
    entry_month = pd.Period(entry, freq="M")
    offsets = pd.Index([(p - entry_month).n for p in series.index])
    s = pd.Series(series.to_numpy(), index=offsets)
    return s.reindex(range(WINDOW[0], WINDOW[1] + 1))


def anchor(s: pd.Series, offset: int | None) -> float:
    """Mean of non-missing values within +/-2 months of `offset` (rule 3)."""
    if offset is None:
        return math.nan
    part = s.reindex(range(offset - ANCHOR_HALF_WIDTH, offset + ANCHOR_HALF_WIDTH + 1))
    return float(part.mean()) if part.notna().any() else math.nan


def milestone_offsets(milestones: pd.DataFrame, country: str, entry) -> dict[str, int | None]:
    """Months from entry for each anchor milestone; None if undated or outside the window."""
    entry_month = pd.Period(entry, freq="M")
    rows = milestones[(milestones["country"] == country) & (milestones["date"] != "")]
    out: dict[str, int | None] = {}
    for name in ANCHOR_MILESTONES:
        match = rows[rows["milestone"] == name]
        if match.empty:
            out[name] = None
            continue
        off = (pd.Period(match["date"].iloc[0][:7], freq="M") - entry_month).n
        out[name] = off if WINDOW[0] <= off <= WINDOW[1] else None
    return out


def reading(total: float, share: float) -> str:
    """H1/H2 reading (rule 5)."""
    if math.isnan(total):
        return "not computed"
    if total <= 0:
        return "no narrowing"
    if math.isnan(share):
        return "not computed"
    return (
        "more before the decision (leans H2)"
        if share > 0.5
        else "more after the decision (leans H1)"
    )


def measures(spr: pd.DataFrame, country: str) -> dict[str, pd.Series]:
    """Main measure and robustness measures for one country (rule 6)."""
    founders = spreads.group_median(spr, config.CHART_A_COUNTRIES)
    controls = config.GR_COMPARATORS if country == "GR" else config.NON_ADOPTER_COMPARATORS
    nonadopters = spreads.group_median(spr, controls)
    return {
        "spread_vs_bund": spr[country],
        "minus_founders_median": spr[country] - founders,
        f"minus_{'_'.join(controls).lower()}_median": spr[country] - nonadopters,
    }


def phase_rows(spr: pd.DataFrame, milestones: pd.DataFrame, data_label: str) -> list[dict]:
    """One row per country and measure: anchors, phase changes and the H1/H2 reading."""
    rows = []
    for event in config.ADOPTION_EVENTS:
        offs = milestone_offsets(milestones, event.country, event.entry)
        for measure, series in measures(spr, event.country).items():
            s = to_event_time(series, event.entry)
            a = {
                "start": anchor(s, WINDOW[0]),
                "erm2_entry": anchor(s, offs["erm2_entry"]),
                "convergence_report": anchor(s, offs["convergence_report"]),
                "council_decision": anchor(s, offs["council_decision"]),
                "entry": anchor(s, 0),
                "post_24": anchor(s, WINDOW[1]),
            }
            included = all(not math.isnan(a[k]) for k in ("start", "council_decision", "entry"))
            total = a["start"] - a["entry"]
            before = a["start"] - a["council_decision"]
            share = before / total if included and total > 0 else math.nan
            rows.append(
                {
                    "country": event.country,
                    "data": data_label,
                    "measure": measure,
                    "coverage_pct": round(100 * s.notna().mean(), 1),
                    "included": included,
                    **{f"offset_{k}": offs[k] for k in ANCHOR_MILESTONES},
                    **{f"s_{k}": round(v, 1) for k, v in a.items()},
                    "narrowing_total": round(total, 1),
                    "narrowing_before_decision": round(before, 1),
                    "narrowing_decision_to_entry": round(a["council_decision"] - a["entry"], 1),
                    "change_entry_to_post24": round(a["post_24"] - a["entry"], 1),
                    "share_before_decision": round(share, 3) if not math.isnan(share) else math.nan,
                    "reading": reading(total, share) if included else "excluded",
                }
            )
    return rows


def fx_volatility(exr: pd.DataFrame, months: int = config.EVENT_MONTHS_BEFORE) -> pd.DataFrame:
    """Annualised volatility of daily log changes over the months before entry (rule 7).

    The rule uses 24 months (the default); shorter windows are for sensitivity charts only.
    """
    rows = []
    for event in config.ADOPTION_EVENTS:
        key = f"EXR.D.{event.legacy_currency}.EUR.SP00.A"
        obs = exr[exr["KEY"] == key].dropna(subset=["OBS_VALUE"])
        dates = pd.to_datetime(obs["TIME_PERIOD"])
        entry = pd.Timestamp(event.entry)
        start = entry - pd.DateOffset(months=months)
        inside = (dates >= start) & (dates < entry)
        rates = obs.loc[inside, "OBS_VALUE"].astype(float).to_numpy()
        changes = np.diff(np.log(rates))
        vol = (
            float(np.std(changes, ddof=1) * math.sqrt(252) * 100) if len(changes) > 1 else math.nan
        )
        rows.append(
            {
                "country": event.country,
                "currency": event.legacy_currency,
                "series_key": key,
                "from": start.date().isoformat(),
                "to": (entry - pd.Timedelta(days=1)).date().isoformat(),
                "n_daily_changes": len(changes),
                "fx_vol_annualised_pct": round(vol, 3),
                "near_fixed": bool(vol < NEAR_FIXED_VOL_PCT),
            }
        )
    return pd.DataFrame(rows)


def h3_table(fx: pd.DataFrame, phases: pd.DataFrame) -> tuple[pd.DataFrame, float, int]:
    """Join FX volatility with total narrowing (main measure, masked data).

    Returns the table, the Spearman rank correlation (reference only) and its n.
    """
    main = phases[
        (phases["measure"] == "spread_vs_bund") & (phases["data"] == "masked") & phases["included"]
    ][["country", "narrowing_total"]]
    table = fx.merge(main, on="country", how="left")
    both = table.dropna(subset=["fx_vol_annualised_pct", "narrowing_total"])
    rho = (
        float(both["fx_vol_annualised_pct"].rank().corr(both["narrowing_total"].rank()))
        if len(both) >= 3
        else math.nan
    )
    return table, rho, len(both)
