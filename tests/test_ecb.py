import json
from datetime import UTC, datetime

import pandas as pd
import pytest

from euro_adoption_spreads import ecb

CSV = (
    "KEY,FREQ,REF_AREA,TIME_PERIOD,OBS_VALUE,OBS_STATUS\n"
    "IRS.M.DE.L.L40.CI.0000.EUR.N.Z,M,DE,2020-01,-0.2,A\n"
    "IRS.M.DE.L.L40.CI.0000.EUR.N.Z,M,DE,2020-02,,M\n"
    "IRS.M.BG.L.L40.CI.0000.BGN.N.Z,M,BG,2020-01,0.3,A\n"
)


def test_build_url() -> None:
    assert ecb.build_url("IRS", "M.DE.L.L40.CI.0000.EUR.N.Z") == (
        "https://data-api.ecb.europa.eu/service/data/IRS/M.DE.L.L40.CI.0000.EUR.N.Z?format=csvdata"
    )
    assert "detail=serieskeysonly&format=csvdata" in ecb.build_url("IRS", "M..", keys_only=True)


def test_download_uses_injected_getter_and_stamps_time() -> None:
    calls = []

    def fake_get(url: str) -> str:
        calls.append(url)
        return CSV

    dl = ecb.download("https://example.invalid/x", fake_get, now=datetime(2027, 1, 1, tzinfo=UTC))
    assert calls == ["https://example.invalid/x"]
    assert dl.text == CSV
    assert dl.retrieved_at == "2027-01-01T00:00:00+00:00"


def test_save_raw_writes_unchanged_text_and_metadata(tmp_path) -> None:
    dl = ecb.Download(url="https://example.invalid/x", text=CSV, retrieved_at="2027-01-01")
    path = ecb.save_raw(dl, tmp_path / "raw", "irs")
    assert path.read_text(encoding="utf-8") == CSV
    meta = json.loads((tmp_path / "raw" / "irs.meta.json").read_text(encoding="utf-8"))
    assert meta["url"] == dl.url
    assert meta["retrieved_at"] == "2027-01-01"
    assert meta["bytes"] == len(CSV.encode())


def test_parse_csv_keeps_blanks_as_nan() -> None:
    df = ecb.parse_csv(CSV)
    assert df["OBS_VALUE"].iloc[0] == pytest.approx(-0.2)
    assert pd.isna(df["OBS_VALUE"].iloc[1])
    assert len(df) == 3  # no rows dropped or filled


def test_series_keys_and_area_filter() -> None:
    keys = ecb.series_keys(CSV)
    assert keys == ["IRS.M.BG.L.L40.CI.0000.BGN.N.Z", "IRS.M.DE.L.L40.CI.0000.EUR.N.Z"]
    assert ecb.keys_for_area(keys, "DE") == ["IRS.M.DE.L.L40.CI.0000.EUR.N.Z"]
    assert ecb.keys_for_area(keys, "D") == []


def test_network_is_blocked_in_tests() -> None:
    with pytest.raises(AssertionError, match="network"):
        ecb.http_get_text("https://example.invalid")
