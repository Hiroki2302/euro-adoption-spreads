import math

import pandas as pd

from euro_adoption_spreads import smoothed


def test_smooth_fills_missing_months_with_nan_not_values():
    idx = pd.PeriodIndex(
        ["2006-01", "2006-02", "2006-03", "2006-05", "2006-06", "2006-07"], freq="M"
    )
    spr = pd.DataFrame({"XX": [1.0, 2.0, 3.0, 5.0, 6.0, 7.0]}, index=idx)
    out = smooth = smoothed.smooth(spr, 3)
    assert len(smooth) == 7  # 2006-04 added as a gap
    assert out.loc[pd.Period("2006-02", "M"), "XX"] == 2.0
    for month in ("2006-03", "2006-04", "2006-05"):
        assert math.isnan(out.loc[pd.Period(month, "M"), "XX"])
    assert out.loc[pd.Period("2006-06", "M"), "XX"] == 6.0


def test_milestone_offsets_counts_months_from_entry():
    rows = []
    for c in smoothed._ORDER:
        rows += [
            (c, "euro_entry", "verified", pd.Period("2008-01", "M")),
            (c, "council_decision", "verified", pd.Period("2007-07", "M")),
            (c, "erm2_entry", "unverified" if c == "GR" else "verified", pd.Period("2005-05", "M")),
        ]
    table = pd.DataFrame(rows, columns=["country", "milestone", "status", "period"])
    out = smoothed.milestone_offsets(table)
    assert out["MT"] == {"erm2_entry": -32, "council_decision": -6}
    assert "erm2_entry" not in out["GR"]
