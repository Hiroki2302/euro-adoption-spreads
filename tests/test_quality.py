from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from euro_adoption_spreads import quality

NOTES = Path(__file__).resolve().parents[1] / "reference" / "data_quality_notes.csv"


def monthly(start: str, values: list[float]) -> pd.Series:
    return pd.Series(values, index=pd.period_range(start, periods=len(values), freq="M"))


def test_stale_runs_finds_runs_of_three_or_more() -> None:
    s = monthly("2022-01", [1.0, 0.16, 0.16, 0.16, 0.16, 2.0, 2.0, 3.0])
    assert quality.stale_runs(s) == [
        {"start": "2022-02", "end": "2022-05", "months": 4, "value": 0.16}
    ]


def test_stale_runs_broken_by_missing_month() -> None:
    s = monthly("2022-01", [1.0, 1.0, np.nan, 1.0, 1.0])
    assert quality.stale_runs(s) == []


def test_stale_runs_broken_by_gap_in_index() -> None:
    idx = pd.PeriodIndex(["2022-01", "2022-02", "2022-04"], freq="M")
    assert quality.stale_runs(pd.Series([1.0, 1.0, 1.0], index=idx)) == []


def test_stale_runs_run_at_end_is_reported() -> None:
    s = monthly("2024-01", [3.0, 3.93, 3.93, 3.93])
    assert quality.stale_runs(s)[-1] == {
        "start": "2024-02",
        "end": "2024-04",
        "months": 3,
        "value": 3.93,
    }


def test_stale_table_per_key() -> None:
    irs = pd.DataFrame(
        {
            "KEY": ["IRS.M.LT.X"] * 4,
            "TIME_PERIOD": ["2022-01", "2022-02", "2022-03", "2022-04"],
            "OBS_VALUE": [0.16, 0.16, 0.16, 2.88],
        }
    )
    t = quality.stale_table(irs)
    assert t.to_dict("records") == [
        {
            "country": "LT",
            "series_key": "IRS.M.LT.X",
            "start": "2022-01",
            "end": "2022-03",
            "months": 3,
            "value": 0.16,
        }
    ]


def test_reference_notes_are_valid() -> None:
    df = quality.load_notes(NOTES)
    assert {"LT", "BG"} <= set(df["country"])


def test_load_notes_rejects_verified_without_url(tmp_path) -> None:
    path = tmp_path / "n.csv"
    path.write_text(
        "country,start,end,issue,status,source,source_url,note\n"
        "LT,,,unchanged_value,verified,x,,y\n",
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="URL"):
        quality.load_notes(path)
