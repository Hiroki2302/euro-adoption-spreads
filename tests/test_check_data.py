"""End-to-end run of check_data with a fake getter (no network)."""

import pandas as pd

from euro_adoption_spreads import availability, check_data, config

IRS_HEADER = "KEY,FREQ,REF_AREA,CURRENCY_TRANS,TITLE,TIME_PERIOD,OBS_VALUE,OBS_STATUS"
EXR_HEADER = "KEY,FREQ,CURRENCY,TITLE,TIME_PERIOD,OBS_VALUE,OBS_STATUS"


def _irs_csv() -> str:
    areas = sorted({r.country for r in availability.yield_requirements("2000-01")})
    months = [str(p) for p in pd.period_range("1995-01", "2026-11", freq="M")]
    lines = [IRS_HEADER]
    for area in areas:
        if area == "HR":
            continue  # simulate a country with no series
        cur = "BGN" if area == "BG" else "EUR"
        key = f"IRS.M.{area}.L.L40.CI.0000.{cur}.N.Z"
        last = "2025-12" if area == "BG" else "2026-11"
        lines += [f"{key},M,{area},{cur},t,{m},1.0,A" for m in months if m <= last]
    bg = "IRS.M.BG.L.L40.CI.0000.EUR.N.Z"
    lines += [f"{bg},M,BG,EUR,t,{m},1.0,A" for m in months]
    return "\n".join(lines) + "\n"


def _exr_csv() -> str:
    lines = [EXR_HEADER]
    for e in config.ADOPTION_EVENTS:
        key = f"EXR.D.{e.legacy_currency}.EUR.SP00.A"
        for d in pd.date_range("1999-01-04", e.entry, freq="B")[:-1]:
            lines.append(f"{key},D,{e.legacy_currency},t,{d.date()},1.0,A")
    return "\n".join(lines) + "\n"


def fake_get(url: str) -> str:
    return _irs_csv() if "/IRS/" in url else _exr_csv()


def test_run_offline(tmp_path) -> None:
    table = check_data.run(tmp_path / "raw", tmp_path / "out", get=fake_get)

    assert (tmp_path / "out" / "data_availability.csv").exists()
    assert (tmp_path / "raw" / "irs_10y.meta.json").exists()
    assert (tmp_path / "raw" / "exr_daily_keys.csv").exists()

    hr = table[(table["country"] == "HR") & (table["dataset"] == "IRS")]
    assert hr["series_key"].tolist() == ["(none found)"]
    assert not hr["meets_required"].any()

    bg = table[(table["country"] == "BG") & (table["role"] == "chart_b_event")]
    assert bg.set_index("currency")["meets_required"].to_dict() == {"BGN": False, "EUR": True}

    fx = table[table["role"] == "h3_fx_pre_entry"]
    assert len(fx) == len(config.ADOPTION_EVENTS) and fx["meets_required"].all()

    coverage = pd.read_csv(tmp_path / "out" / "series_coverage.csv")
    assert "RO" in set(coverage["country"])
    assert set(coverage["dataset"]) == {"IRS", "EXR"}
    fx = coverage[coverage["dataset"] == "EXR"].set_index("currency")["country"]
    assert fx["GRD"] == "GR" and fx["BGN"] == "BG"
    bg = coverage[coverage["series_key"] == "IRS.M.BG.L.L40.CI.0000.BGN.N.Z"].iloc[0]
    assert (bg["start"], bg["end"]) == ("1995-01", "2025-12")

    splits = pd.read_csv(tmp_path / "out" / "series_splits.csv")
    assert splits["country"].tolist() == ["BG"]
    assert splits["splice_month"].tolist() == ["2026-01"]
