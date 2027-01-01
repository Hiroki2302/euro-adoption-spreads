"""Load and validate the milestone table in reference/milestones.csv."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

MILESTONES = (
    "eu_accession",
    "erm_entry",
    "erm2_entry",
    "erm2_revaluation",
    "convergence_report",
    "council_decision",
    "euro_entry",
)
STATUSES = ("verified", "project_spec", "unverified")
PRECISIONS = ("day", "month", "")
LABELS = {
    "eu_accession": "EU accession",
    "erm_entry": "ERM entry",
    "erm2_entry": "ERM II entry",
    "erm2_revaluation": "ERM II revaluation",
    "convergence_report": "Convergence report",
    "council_decision": "Council decision",
    "euro_entry": "Euro entry",
}


def load(path: Path) -> pd.DataFrame:
    """Read the table, check its vocabulary and add a monthly `period` column.

    Rows with no date (unverified) are kept, with an empty period.
    """
    df = pd.read_csv(path, dtype=str, keep_default_na=False)
    bad = sorted(set(df["milestone"]) - set(MILESTONES))
    if bad:
        raise ValueError(f"unknown milestone(s): {bad}")
    bad = sorted(set(df["status"]) - set(STATUSES))
    if bad:
        raise ValueError(f"unknown status(es): {bad}")
    bad = sorted(set(df["precision"]) - set(PRECISIONS))
    if bad:
        raise ValueError(f"unknown precision(s): {bad}")
    if ((df["date"] == "") != (df["precision"] == "")).any():
        raise ValueError("date and precision must be both set or both empty")
    if ((df["date"] == "") & (df["status"] != "unverified")).any():
        raise ValueError("a row without a date must be 'unverified'")
    df["period"] = [pd.Period(d[:7], freq="M") if d else None for d in df["date"]]
    return df


def for_country(df: pd.DataFrame, country: str) -> pd.DataFrame:
    """Dated milestones of one country, in time order."""
    rows = df[(df["country"] == country) & (df["date"] != "")]
    return rows.sort_values("date")
