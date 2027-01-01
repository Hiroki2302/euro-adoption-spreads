"""Smoke test: exploratory charts render from synthetic offline data."""

from pathlib import Path

import pandas as pd

from euro_adoption_spreads import config, explore

MILESTONES = Path(__file__).resolve().parents[1] / "reference" / "milestones.csv"


def synthetic_irs_csv() -> str:
    areas = (
        (config.BASE_COUNTRY,)
        + config.CHART_A_COUNTRIES
        + tuple(e.country for e in config.ADOPTION_EVENTS)
        + config.NON_ADOPTER_COMPARATORS
        + config.EXTRA_NON_ADOPTERS
        + config.GR_COMPARATORS
    )
    months = [str(p) for p in pd.period_range("1995-01", "2026-11", freq="M")]
    lines = ["KEY,FREQ,REF_AREA,TIME_PERIOD,OBS_VALUE"]
    for i, area in enumerate(areas):
        key = f"IRS.M.{area}.L.L40.CI.0000.EUR.N.Z"
        lines += [f"{key},M,{area},{m},{1.0 + 0.1 * i}" for m in months]
    return "\n".join(lines) + "\n"


def test_explore_writes_one_png_per_chart(tmp_path) -> None:
    raw = tmp_path / "irs.csv"
    raw.write_text(synthetic_irs_csv(), encoding="utf-8")
    paths = explore.run(raw, MILESTONES, tmp_path / "fig")
    names = sorted(p.name for p in paths)
    expected = ["founding_members.png", "joiners_event_time.png"] + [
        f"joiner_{e.country}.png" for e in config.ADOPTION_EVENTS
    ]
    assert names == sorted(expected)
    for p in paths:
        assert p.read_bytes()[:8] == b"\x89PNG\r\n\x1a\n"
