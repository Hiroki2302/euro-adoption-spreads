import numpy as np
import pandas as pd
import pytest

from euro_adoption_spreads import config, spreads


def irs_rows(key: str, area: str, values: dict[str, float]) -> list[dict]:
    return [
        {"KEY": key, "REF_AREA": area, "TIME_PERIOD": p, "OBS_VALUE": v} for p, v in values.items()
    ]


def test_country_yields_uses_longer_key_when_split_series_are_identical() -> None:
    irs = pd.DataFrame(
        irs_rows("BG.BGN", "BG", {"2025-11": 3.9, "2025-12": 3.8})
        + irs_rows("BG.EUR", "BG", {"2025-11": 3.9, "2025-12": 3.8, "2026-01": 3.7})
    )
    out = spreads.country_yields(irs)
    assert out["BG"].tolist() == [3.9, 3.8, 3.7]


def test_country_yields_refuses_to_join_differing_series() -> None:
    irs = pd.DataFrame(
        irs_rows("X.OLD", "XX", {"2025-12": 3.0})
        + irs_rows("X.NEW", "XX", {"2025-12": 3.5, "2026-01": 3.4})
    )
    with pytest.raises(spreads.SplitSeriesError):
        spreads.country_yields(irs)


def test_spreads_bp_keeps_gaps() -> None:
    idx = pd.period_range("2020-01", periods=3, freq="M")
    yields = pd.DataFrame({"DE": [1.0, 1.0, 1.0], "IT": [2.0, np.nan, 2.5]}, index=idx)
    out = spreads.spreads_bp(yields)
    assert list(out.columns) == ["IT"]
    assert out["IT"].iloc[0] == pytest.approx(100.0)
    assert np.isnan(out["IT"].iloc[1])


def test_group_median_requires_every_member() -> None:
    idx = pd.period_range("2020-01", periods=2, freq="M")
    df = pd.DataFrame({"A": [1.0, 1.0], "B": [3.0, np.nan], "C": [5.0, 5.0]}, index=idx)
    med = spreads.group_median(df, ["A", "B", "C"])
    assert med.iloc[0] == 3.0
    assert np.isnan(med.iloc[1])


def test_comparison_groups() -> None:
    gr = spreads.comparison_groups("GR")
    assert gr["DK, SE, GB"] == config.GR_COMPARATORS
    assert not any(label.startswith("Earlier") for label in gr)
    hr = spreads.comparison_groups("HR")
    assert hr["PL, CZ, HU"] == ("PL", "CZ", "HU")
    assert hr["PL, CZ, HU, RO"] == ("PL", "CZ", "HU", "RO")
    assert hr["Earlier joiners (GR, SI, CY, MT, SK, LV, LT)"] == (
        "GR",
        "SI",
        "CY",
        "MT",
        "SK",
        "LV",
        "LT",
    )
