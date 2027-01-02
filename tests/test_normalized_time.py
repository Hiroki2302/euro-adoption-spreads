import math

import pandas as pd
import pytest

from euro_adoption_spreads import normalized_time as nt


def _monthly(values, start="2006-01"):
    idx = pd.period_range(start, periods=len(values), freq="M")
    return pd.Series(values, index=idx, dtype=float)


def test_anchor_is_0_and_entry_is_100():
    s = _monthly(range(13), start="2006-07")  # 2006-07 .. 2007-07
    x = nt.to_normalized(s, pd.Period("2006-07", "M"), pd.Period("2007-01", "M"))
    assert x.index[0] == 0
    assert x.index[6] == 100
    assert x.index[12] == 200
    assert x.iloc[6] == 6


def test_anchor_not_before_entry_is_rejected():
    s = _monthly([1.0, 2.0])
    with pytest.raises(ValueError):
        nt.to_normalized(s, pd.Period("2007-01", "M"), pd.Period("2007-01", "M"))


def test_full_months_keeps_gaps_as_nan():
    s = _monthly([1.0, 2.0, 3.0]).drop(pd.Period("2006-02", "M"))
    out = nt.full_months(s)
    assert len(out) == 3
    assert math.isnan(out.iloc[1])


def test_centred_ma_does_not_fill_gaps():
    s = _monthly([1.0, 2.0, 3.0, float("nan"), 5.0, 6.0, 7.0])
    ma = nt.centred_ma(s, 3)
    assert ma.iloc[1] == 2.0
    assert ma.iloc[:5].iloc[[0, 2, 3, 4]].isna().all()
    assert ma.iloc[5] == 6.0
    assert math.isnan(ma.iloc[6])


def test_anchor_month_uses_verified_rows_only():
    table = pd.DataFrame(
        {
            "country": ["XX", "XX"],
            "milestone": ["erm2_entry", "council_decision"],
            "status": ["verified", "unverified"],
            "period": [pd.Period("2005-05", "M"), None],
        }
    )
    assert nt.anchor_month(table, "XX", "erm2_entry") == pd.Period("2005-05", "M")
    assert nt.anchor_month(table, "XX", "council_decision") is None
