import math

import numpy as np
import pandas as pd

from euro_adoption_spreads import analysis


def monthly(start: str, values) -> pd.Series:
    return pd.Series(values, index=pd.period_range(start, periods=len(values), freq="M"))


def test_mask_stale_removes_whole_run_only() -> None:
    df = pd.DataFrame({"LT": monthly("2022-01", [1.0, 0.16, 0.16, 0.16, 2.0])})
    out = analysis.mask_stale(df)
    assert out["LT"].isna().tolist() == [False, True, True, True, False]
    assert df["LT"].notna().all()  # original untouched


def test_to_event_time_offsets() -> None:
    s = monthly("2014-11", [1.0, 2.0, 3.0])
    e = analysis.to_event_time(s, "2015-01-01")
    assert e.loc[-2] == 1.0 and e.loc[0] == 3.0
    assert e.index[0] == analysis.WINDOW[0] and e.index[-1] == analysis.WINDOW[1]


def test_anchor_mean_of_nonmissing_within_two_months() -> None:
    s = pd.Series([np.nan, 10.0, np.nan, 20.0, np.nan], index=range(-2, 3))
    assert analysis.anchor(s, 0) == 15.0
    assert math.isnan(analysis.anchor(pd.Series([np.nan] * 5, index=range(-2, 3)), 0))
    assert math.isnan(analysis.anchor(s, None))


def test_reading_rules() -> None:
    assert analysis.reading(-5.0, math.nan) == "no narrowing"
    assert analysis.reading(100.0, 0.8).endswith("(leans H2)")
    assert analysis.reading(100.0, 0.5).endswith("(leans H1)")
    assert analysis.reading(100.0, -0.1).endswith("(leans H1)")


def test_milestone_offsets_outside_window_is_none() -> None:
    ms = pd.DataFrame(
        {
            "country": ["LV", "LV", "LV"],
            "milestone": ["erm2_entry", "convergence_report", "council_decision"],
            "date": ["2005-05-02", "2013-06-05", "2013-07-09"],
        }
    )
    offs = analysis.milestone_offsets(ms, "LV", "2014-01-01")
    assert offs == {"erm2_entry": None, "convergence_report": -7, "council_decision": -6}


def test_fx_volatility_window_length() -> None:
    # GRD per EUR: flat until mid-2000, then alternating; Greece entered on 2001-01-01.
    days = pd.bdate_range("1998-12-01", "2000-12-29")
    rates = np.where(
        days < pd.Timestamp("2000-07-01"), 340.0, 340.0 + 0.5 * (np.arange(len(days)) % 2)
    )
    exr = pd.DataFrame(
        {
            "KEY": "EXR.D.GRD.EUR.SP00.A",
            "TIME_PERIOD": days.strftime("%Y-%m-%d"),
            "OBS_VALUE": rates,
        }
    )
    short = analysis.fx_volatility(exr, months=6).set_index("country").loc["GR"]
    full = analysis.fx_volatility(exr).set_index("country").loc["GR"]
    assert short["from"] == "2000-07-01"
    assert full["from"] == "1999-01-01"
    assert short["fx_vol_annualised_pct"] > full["fx_vol_annualised_pct"] > 0
