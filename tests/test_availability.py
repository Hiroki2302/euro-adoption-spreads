from datetime import date

import numpy as np
import pandas as pd

from euro_adoption_spreads import availability, config


def monthly(periods, values) -> pd.DataFrame:
    return pd.DataFrame({"TIME_PERIOD": periods, "OBS_VALUE": values})


def test_event_window_fixed_and_to_latest() -> None:
    sk = config.AdoptionEvent("SK", date(2008, 7, 8), date(2009, 1, 1), "SKK")
    assert availability.event_window(sk, "2026-11") == ("2007-01", "2010-12")
    bg = config.AdoptionEvent("BG", date(2025, 7, 8), date(2026, 1, 1), "BGN", True)
    assert availability.event_window(bg, "2026-11") == ("2024-01", "2026-11")


def test_fx_window_is_24_months_before_entry() -> None:
    gr = config.AdoptionEvent("GR", date(2000, 6, 19), date(2001, 1, 1), "GRD")
    assert availability.fx_window(gr) == ("1999-01", "2000-12")


def test_requirements_cover_all_groups() -> None:
    reqs = availability.yield_requirements("2026-11")
    roles = {(r.country, r.role) for r in reqs}
    assert ("DE", "bund_base") in roles
    assert all((c, "chart_a") in roles for c in config.CHART_A_COUNTRIES)
    assert ("GB", "comparison_gr") in roles
    pl = next(r for r in reqs if r.country == "PL")
    assert (pl.start, pl.end) == ("2005-01", "2026-11")  # SI window start .. BG latest


def test_summarize_monthly_counts_gaps_and_blanks() -> None:
    obs = monthly(["2020-01", "2020-02", "2020-04"], [1.0, np.nan, 2.0])
    s = availability.summarize_monthly(obs, "2020-01", "2020-05")
    assert (s["start"], s["end"], s["n_obs"]) == ("2020-01", "2020-04", 2)
    assert s["missing_total"] == 2  # 2020-02 blank, 2020-03 absent
    assert s["missing_in_required"] == 3  # plus 2020-05 after the series ends
    assert s["missing_months_in_required"] == "2020-02 2020-03 2020-05"
    assert s["meets_required"] is False


def test_summarize_monthly_meets_when_complete() -> None:
    obs = monthly(["2019-12", "2020-01", "2020-02"], [1.0, 1.1, 1.2])
    assert availability.summarize_monthly(obs, "2020-01", "2020-02")["meets_required"] is True


def test_summarize_daily_blank_holidays_do_not_fail_window() -> None:
    obs = pd.DataFrame(
        {
            "TIME_PERIOD": ["2020-01-01", "2020-01-02", "2020-02-03"],
            "OBS_VALUE": [np.nan, 1.5, 1.6],
        }
    )
    s = availability.summarize_daily(obs, "2020-01", "2020-02")
    assert s["missing_in_required"] == 1
    assert s["meets_required"] is True
    assert availability.summarize_daily(obs, "2020-01", "2020-03")["meets_required"] is False


def test_compare_split_reports_without_joining() -> None:
    old = monthly(["2025-11", "2025-12"], [4.0, 3.9])
    new = monthly(["2025-11", "2025-12", "2026-01"], [4.0, 3.8, 3.7])
    out = availability.compare_split(old, new)
    assert out["splice_month"] == "2026-01"
    assert out["overlap_months"] == 2
    assert out["overlap_months_equal"] == 1
    assert abs(out["overlap_max_abs_diff"] - 0.1) < 1e-9
    assert abs(out["step_at_splice"] - (3.7 - 3.9)) < 1e-9
    assert len(old) == 2 and len(new) == 3  # inputs untouched
