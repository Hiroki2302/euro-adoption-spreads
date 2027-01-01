import numpy as np
import pandas as pd

from euro_adoption_spreads import plots


def test_event_time_sets_entry_month_to_zero_and_drops_leading_gaps() -> None:
    idx = pd.period_range("2025-10", "2026-02", freq="M")
    s = pd.Series([np.nan, 10.0, 20.0, np.nan, 30.0], index=idx, name="BG")
    out = plots.event_time(s, pd.Timestamp("2026-01-01"))
    assert out.index.tolist() == [-2, -1, 0, 1]
    assert np.isnan(out.loc[0])  # interior gap is kept, not filled
    assert out.loc[1] == 30.0
