import numpy as np
import pandas as pd

from euro_adoption_spreads import report_figures as rf


def test_country_dates_table_keeps_only_verified_dates() -> None:
    table = pd.DataFrame(
        {
            "country": ["GR", "GR", "GR"],
            "milestone": ["eu_accession", "convergence_report", "euro_entry"],
            "date": ["1981-01-01", "", "2001-01-01"],
            "status": ["verified", "unverified", "verified"],
        }
    )
    out = rf.country_dates_table(table, ["GR"]).iloc[0]
    assert out["eu_accession"] == "1981-01-01"
    assert out["convergence_report"] == ""
    assert out["role"] == "Later joiner"
    assert out["legacy_currency"] == "GRD"


def test_descriptive_table_counts_stale_months() -> None:
    idx = pd.period_range("2020-01", periods=6, freq="M")
    yields = pd.DataFrame(
        {"DE": [1.0, 1.1, 1.2, 1.3, 1.4, 1.5], "LT": [2.0, 0.16, 0.16, 0.16, np.nan, 3.0]},
        index=idx,
    )
    spr = (yields[["LT"]].sub(yields["DE"], axis=0)) * 100
    out = rf.descriptive_table(yields, spr, ["DE", "LT"]).set_index("country")
    assert out.loc["LT", "months"] == 5
    assert out.loc["LT", "stale_months"] == 3
    assert out.loc["LT", "stale_share_pct"] == 60.0
    assert "spread_mean_bp" not in out.loc["DE"].dropna().index
