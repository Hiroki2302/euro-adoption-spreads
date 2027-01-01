"""Data-quality checks that flag, but never change, observations."""

from __future__ import annotations

import pandas as pd

MIN_RUN_MONTHS = 3


def stale_runs(series: pd.Series, min_len: int = MIN_RUN_MONTHS) -> list[dict]:
    """Runs of at least `min_len` consecutive months with an identical value.

    A run of unchanged values often means no market price was observed (e.g. the
    benchmark bond was not traded, or a primary-market yield was carried). Missing
    months break a run.
    """
    s = series.sort_index()
    runs: list[dict] = []
    start = prev_period = prev_value = None
    length = 0

    def close() -> None:
        if start is not None and length >= min_len:
            runs.append(
                {
                    "start": str(start),
                    "end": str(prev_period),
                    "months": length,
                    "value": prev_value,
                }
            )

    for period, value in s.items():
        contiguous = prev_period is not None and (period - prev_period).n == 1
        if pd.notna(value) and contiguous and value == prev_value:
            length += 1
        else:
            close()
            start, length = (period, 1) if pd.notna(value) else (None, 0)
        prev_period, prev_value = period, value
    close()
    return runs


def stale_table(irs: pd.DataFrame) -> pd.DataFrame:
    """Stale runs for every series key in an ECB IRS download."""
    rows = []
    for key, g in irs.groupby("KEY"):
        s = g.set_index("TIME_PERIOD")["OBS_VALUE"]
        s.index = pd.PeriodIndex(s.index, freq="M")
        for run in stale_runs(s):
            rows.append({"country": key.split(".")[2], "series_key": key, **run})
    return pd.DataFrame(rows, columns=["country", "series_key", "start", "end", "months", "value"])


def load_notes(path) -> pd.DataFrame:
    """Read reference/data_quality_notes.csv and check its vocabulary."""
    df = pd.read_csv(path, dtype=str, keep_default_na=False)
    issues = {"primary_market_yields", "missing_month", "benchmark_not_traded", "unchanged_value"}
    bad = sorted(set(df["issue"]) - issues)
    if bad:
        raise ValueError(f"unknown issue(s): {bad}")
    bad = sorted(set(df["status"]) - {"verified", "unverified"})
    if bad:
        raise ValueError(f"unknown status(es): {bad}")
    if ((df["status"] == "verified") & ~df["source_url"].str.startswith("https://")).any():
        raise ValueError("a verified note must cite a URL")
    return df
