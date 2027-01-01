"""Build monthly spreads vs Germany and comparison-group medians.

No filling, splicing or smoothing: a month without a value stays missing.
"""

from __future__ import annotations

from collections.abc import Sequence

import pandas as pd

from euro_adoption_spreads import config


class SplitSeriesError(ValueError):
    """Raised when a country has several series that disagree; a human must decide."""


def _one_series(obs: pd.DataFrame) -> pd.Series:
    s = obs.set_index("TIME_PERIOD")["OBS_VALUE"]
    s.index = pd.PeriodIndex(s.index, freq="M")
    return s.sort_index()


def country_yields(irs: pd.DataFrame) -> pd.DataFrame:
    """Monthly 10-year yields, one column per country (REF_AREA).

    If a country has several series keys, the one that runs latest is used, and only if
    every other key lies inside its span with identical values (e.g. BG BGN vs EUR).
    Otherwise SplitSeriesError is raised instead of joining anything.
    """
    columns = {}
    for area, area_obs in irs.groupby("REF_AREA"):
        series = {k: _one_series(g) for k, g in area_obs.groupby("KEY")}
        main_key = max(series, key=lambda k: series[k].index.max())
        main = series[main_key]
        for key, other in series.items():
            if key == main_key:
                continue
            inside = other.index.min() >= main.index.min()
            common = other.index.intersection(main.index)
            same = len(common) == len(other) and (other - main[common]).abs().max() < 1e-9
            if not (inside and same):
                raise SplitSeriesError(f"{area}: {key} differs from {main_key}")
        columns[area] = main
    return pd.DataFrame(columns).sort_index()


def spreads_bp(yields: pd.DataFrame, base: str = config.BASE_COUNTRY) -> pd.DataFrame:
    """Spread of each country over the base country, in basis points."""
    out = yields.drop(columns=base).sub(yields[base], axis=0) * 100
    return out


def group_median(spreads: pd.DataFrame, members: Sequence[str]) -> pd.Series:
    """Median across members, only for months where every member has a value.

    Requiring all members keeps the group's composition constant over time.
    """
    block = spreads[list(members)]
    med = block.median(axis=1)
    return med.where(block.notna().all(axis=1))


def comparison_groups(country: str) -> dict[str, tuple[str, ...]]:
    """Comparison groups (label -> members) drawn for one later joiner."""
    events = {e.country: e for e in config.ADOPTION_EVENTS}
    event = events[country]
    groups: dict[str, tuple[str, ...]] = {
        "Founding members (9)": config.CHART_A_COUNTRIES,
    }
    if country == "GR":
        groups["DK, SE, GB"] = config.GR_COMPARATORS
    else:
        base = config.NON_ADOPTER_COMPARATORS
        groups[", ".join(base)] = base
        extra = base + config.EXTRA_NON_ADOPTERS
        groups[", ".join(extra)] = extra
    earlier = tuple(e.country for e in config.ADOPTION_EVENTS if e.entry < event.entry)
    if earlier:
        groups[f"Earlier joiners ({', '.join(earlier)})"] = earlier
    return groups
