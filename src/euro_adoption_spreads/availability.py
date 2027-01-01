"""Check whether downloaded series cover the windows each analysis needs.

Nothing here fills, splices or otherwise alters observations.
"""

from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

from euro_adoption_spreads import config

MAX_LISTED_MISSING = 12


@dataclass(frozen=True)
class Requirement:
    country: str
    role: str
    start: str  # YYYY-MM
    end: str  # YYYY-MM


def shift_month(month: str, offset: int) -> str:
    return str(pd.Period(month, freq="M") + offset)


def month_of(day) -> str:
    return str(pd.Period(day, freq="M"))


def event_window(event: config.AdoptionEvent, latest: str) -> tuple[str, str]:
    """Chart B window in calendar months: entry-24 .. entry+23 (or latest month)."""
    entry = month_of(event.entry)
    start = shift_month(entry, -config.EVENT_MONTHS_BEFORE)
    end = latest if event.window_to_latest else shift_month(entry, config.EVENT_MONTHS_AFTER)
    return start, end


def fx_window(event: config.AdoptionEvent) -> tuple[str, str]:
    """Pre-entry FX window for H3: the 24 months before the entry month (provisional)."""
    entry = month_of(event.entry)
    return shift_month(entry, -config.EVENT_MONTHS_BEFORE), shift_month(entry, -1)


def yield_requirements(latest: str) -> list[Requirement]:
    """All (country, role, window) combinations the planned charts need."""
    reqs = [
        Requirement(config.BASE_COUNTRY, "bund_base", config.CHART_A_SUPPLEMENTARY_START, latest)
    ]
    reqs += [
        Requirement(c, "chart_a", config.CHART_A_SUPPLEMENTARY_START, latest)
        for c in config.CHART_A_COUNTRIES
    ]
    windows = {e.country: event_window(e, latest) for e in config.ADOPTION_EVENTS}
    reqs += [Requirement(c, "chart_b_event", s, e) for c, (s, e) in windows.items()]

    non_gr = [w for c, w in windows.items() if c != "GR"]
    nonadopter_start = min(s for s, _ in non_gr)
    nonadopter_end = max(e for _, e in non_gr)
    reqs += [
        Requirement(c, "comparison_nonadopter", nonadopter_start, nonadopter_end)
        for c in config.NON_ADOPTER_COMPARATORS
    ]
    reqs += [
        Requirement(c, "comparison_nonadopter_extra", nonadopter_start, nonadopter_end)
        for c in config.EXTRA_NON_ADOPTERS
    ]
    gr_start, gr_end = windows["GR"]
    reqs += [Requirement(c, "comparison_gr", gr_start, gr_end) for c in config.GR_COMPARATORS]
    return reqs


def _months(start: str, end: str) -> pd.PeriodIndex:
    return pd.period_range(start, end, freq="M")


def summarize_monthly(obs: pd.DataFrame, req_start: str, req_end: str) -> dict:
    """Coverage of one monthly series. `obs` has TIME_PERIOD (YYYY-MM) and OBS_VALUE."""
    valid = obs.dropna(subset=["OBS_VALUE"])
    periods = pd.PeriodIndex(obs["TIME_PERIOD"], freq="M")
    valid_periods = set(pd.PeriodIndex(valid["TIME_PERIOD"], freq="M"))
    first, last = periods.min(), periods.max()
    span_missing = [p for p in _months(str(first), str(last)) if p not in valid_periods]
    req_missing = [p for p in _months(req_start, req_end) if p not in valid_periods]
    return {
        "start": str(first),
        "end": str(last),
        "n_obs": len(valid),
        "missing_total": len(span_missing),
        "missing_in_required": len(req_missing),
        "missing_months_in_required": " ".join(str(p) for p in req_missing[:MAX_LISTED_MISSING])
        + (" ..." if len(req_missing) > MAX_LISTED_MISSING else ""),
        "meets_required": not req_missing,
    }


def summarize_daily(obs: pd.DataFrame, req_start: str, req_end: str) -> dict:
    """Coverage of one daily series over a window of months.

    `missing_*` counts published dates with a blank value (e.g. market holidays).
    The window is met when every month in it has at least one valid observation.
    """
    dates = pd.to_datetime(obs["TIME_PERIOD"])
    blank = obs["OBS_VALUE"].isna().to_numpy()
    months = dates.dt.to_period("M")
    in_req = (
        (months >= pd.Period(req_start, "M")) & (months <= pd.Period(req_end, "M"))
    ).to_numpy()
    valid_months = set(months[~blank])
    req_missing = [p for p in _months(req_start, req_end) if p not in valid_months]
    return {
        "start": dates.min().date().isoformat(),
        "end": dates.max().date().isoformat(),
        "n_obs": int((~blank).sum()),
        "missing_total": int(blank.sum()),
        "missing_in_required": int((blank & in_req).sum()),
        "missing_months_in_required": " ".join(str(p) for p in req_missing[:MAX_LISTED_MISSING]),
        "meets_required": not req_missing,
    }


def compare_split(a: pd.DataFrame, b: pd.DataFrame) -> dict:
    """Describe two series for one country: overlap, splice month and level gaps.

    `a` is the series that ends first. Reports only; never joins the series.
    """
    sa = a.set_index("TIME_PERIOD")["OBS_VALUE"]
    sb = b.set_index("TIME_PERIOD")["OBS_VALUE"]
    overlap = sa.index.intersection(sb.index).sort_values()
    diff = (sb[overlap] - sa[overlap]).dropna()
    a_last = sa.dropna().index.max()
    splice = shift_month(a_last, 1)
    out = {
        "overlap_start": overlap.min() if len(overlap) else "",
        "overlap_end": overlap.max() if len(overlap) else "",
        "overlap_months": len(overlap),
        "overlap_months_equal": int((diff.abs() < 1e-9).sum()),
        "overlap_max_abs_diff": float(diff.abs().max()) if len(diff) else float("nan"),
        "first_series_last_month": a_last,
        "splice_month": splice,
        "first_series_last_value": float(sa[a_last]),
        "second_series_value_at_last": float(sb.get(a_last, float("nan"))),
        "second_series_value_at_splice": float(sb.get(splice, float("nan"))),
    }
    out["step_at_splice"] = out["second_series_value_at_splice"] - out["first_series_last_value"]
    return out
