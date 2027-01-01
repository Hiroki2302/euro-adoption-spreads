"""Check availability of 10-year yields (ECB IRS) and legacy FX rates (ECB EXR).

Run with:  uv run python -m euro_adoption_spreads.check_data
Writes raw downloads (full history of every series) to data/raw/ and summary tables to
outputs/tables/: series_coverage.csv (full history), data_availability.csv (provisional
windows, for reference only) and series_splits.csv.
"""

from __future__ import annotations

import argparse
from collections import Counter
from pathlib import Path

import pandas as pd

from euro_adoption_spreads import availability, config, ecb, quality

# Wildcard SDMX keys used to *search* for series; concrete keys come from the response.
IRS_SEARCH_KEY = "...L40....."  # every IRS series with a 10-year maturity (TR_TYPE = L40)
EXR_SEARCH_KEY = "D..EUR.SP00.A"  # daily reference rates: units of currency per euro

COLUMNS = [
    "country",
    "role",
    "dataset",
    "series_key",
    "currency",
    "title",
    "start",
    "end",
    "n_obs",
    "missing_total",
    "required_start",
    "required_end",
    "missing_in_required",
    "missing_months_in_required",
    "non_a_status_in_required",
    "meets_required",
    "source_url",
    "retrieved_at",
]


def _status_counts(obs: pd.DataFrame, in_window: pd.Series) -> str:
    counts = Counter(obs.loc[in_window, "OBS_STATUS"])
    counts.pop("A", None)
    return " ".join(f"{k or 'blank'}:{v}" for k, v in sorted(counts.items()))


def _missing_row(country: str, role: str, dataset: str, start: str, end: str) -> dict:
    row = dict.fromkeys(COLUMNS, "")
    row.update(
        country=country,
        role=role,
        dataset=dataset,
        series_key="(none found)",
        required_start=start,
        required_end=end,
        meets_required=False,
    )
    return row


def yield_rows(data: pd.DataFrame, keys: list[str], dl: ecb.Download) -> list[dict]:
    de_keys = ecb.keys_for_area(keys, config.BASE_COUNTRY)
    latest = data.loc[data["KEY"].isin(de_keys), "TIME_PERIOD"].max()
    rows = []
    for req in availability.yield_requirements(latest):
        area_keys = ecb.keys_for_area(keys, req.country)
        if not area_keys:
            rows.append(_missing_row(req.country, req.role, "IRS", req.start, req.end))
            continue
        for key in area_keys:
            obs = data[data["KEY"] == key]
            summary = availability.summarize_monthly(obs, req.start, req.end)
            in_window = obs["TIME_PERIOD"].between(req.start, req.end)
            rows.append(
                {
                    "country": req.country,
                    "role": req.role,
                    "dataset": "IRS",
                    "series_key": key,
                    "currency": obs["CURRENCY_TRANS"].iloc[0],
                    "title": obs["TITLE"].iloc[0],
                    "required_start": req.start,
                    "required_end": req.end,
                    "non_a_status_in_required": _status_counts(obs, in_window),
                    "source_url": dl.url,
                    "retrieved_at": dl.retrieved_at,
                    **summary,
                }
            )
    return rows


def fx_rows(data: pd.DataFrame, keys: list[str], dl: ecb.Download) -> list[dict]:
    rows = []
    for event in config.ADOPTION_EVENTS:
        start, end = availability.fx_window(event)
        cur_keys = ecb.keys_for_area(keys, event.legacy_currency)
        if not cur_keys:
            rows.append(_missing_row(event.country, "h3_fx_pre_entry", "EXR", start, end))
            continue
        for key in cur_keys:
            obs = data[data["KEY"] == key]
            summary = availability.summarize_daily(obs, start, end)
            months = obs["TIME_PERIOD"].str[:7]
            rows.append(
                {
                    "country": event.country,
                    "role": "h3_fx_pre_entry",
                    "dataset": "EXR",
                    "series_key": key,
                    "currency": obs["CURRENCY"].iloc[0],
                    "title": obs["TITLE"].iloc[0],
                    "required_start": start,
                    "required_end": end,
                    "non_a_status_in_required": _status_counts(obs, months.between(start, end)),
                    "source_url": dl.url,
                    "retrieved_at": dl.retrieved_at,
                    **summary,
                }
            )
    return rows


COVERAGE_COLUMNS = [
    "dataset",
    "country",
    "series_key",
    "currency",
    "start",
    "end",
    "n_obs",
    "missing_total",
    "missing_months",
    "non_a_status",
    "source_url",
    "retrieved_at",
]


def coverage_rows(
    data: pd.DataFrame, keys: list[str], dataset: str, dl: ecb.Download, *, daily: bool = False
) -> list[dict]:
    """Full-history coverage of every downloaded series, independent of any window.

    For monthly series `missing_*` counts months with no value between the first and last
    month; for daily series it counts published dates with a blank value.
    """
    currency_col = "CURRENCY" if daily else "CURRENCY_TRANS"
    # IRS keys carry the country at position 2; EXR keys carry the currency there.
    by_currency = {e.legacy_currency: e.country for e in config.ADOPTION_EVENTS}
    rows = []
    for key in keys:
        obs = data[data["KEY"] == key]
        if obs.empty:
            continue
        months = obs["TIME_PERIOD"].str[:7]
        first, last = months.min(), months.max()
        if daily:
            s = availability.summarize_daily(obs, first, last)
        else:
            s = availability.summarize_monthly(obs, first, last)
        rows.append(
            {
                "dataset": dataset,
                "country": by_currency.get(key.split(".")[2], "") if daily else key.split(".")[2],
                "series_key": key,
                "currency": obs[currency_col].iloc[0],
                "start": s["start"],
                "end": s["end"],
                "n_obs": s["n_obs"],
                "missing_total": s["missing_total"],
                "missing_months": "" if daily else s["missing_months_in_required"],
                "non_a_status": _status_counts(obs, pd.Series(True, index=obs.index)),
                "source_url": dl.url,
                "retrieved_at": dl.retrieved_at,
            }
        )
    return rows


def split_rows(data: pd.DataFrame, keys: list[str]) -> list[dict]:
    """For every needed country with more than one 10-year series, describe the split."""
    countries = sorted({r.country for r in availability.yield_requirements("2000-01")})
    rows = []
    for country in countries:
        area_keys = ecb.keys_for_area(keys, country)
        if len(area_keys) < 2:
            continue
        series = {k: data[data["KEY"] == k].sort_values("TIME_PERIOD") for k in area_keys}
        ordered = sorted(area_keys, key=lambda k: series[k]["TIME_PERIOD"].max())
        for first, second in zip(ordered, ordered[1:], strict=False):
            rows.append(
                {
                    "country": country,
                    "first_series": first,
                    "second_series": second,
                    **availability.compare_split(series[first], series[second]),
                }
            )
    return rows


def fetch(flow: str, search_key: str, areas: list[str], raw_dir: Path, name: str, get):
    """Search keys, then download data for the matching areas. Saves both raw files."""
    keys_dl = ecb.download(ecb.build_url(flow, search_key, keys_only=True), get)
    ecb.save_raw(keys_dl, raw_dir, f"{name}_keys")
    all_keys = ecb.series_keys(keys_dl.text)
    wanted = sorted(k for a in areas for k in ecb.keys_for_area(all_keys, a))
    parts = search_key.split(".")
    parts[1] = "+".join(sorted(set(areas)))
    data_dl = ecb.download(ecb.build_url(flow, ".".join(parts)), get)
    ecb.save_raw(data_dl, raw_dir, name)
    data = ecb.parse_csv(data_dl.text)
    data = data[data["KEY"].isin(wanted)].copy()
    return data, wanted, data_dl


def run(raw_dir: Path, out_dir: Path, get: ecb.Getter = ecb.http_get_text) -> pd.DataFrame:
    yield_countries = sorted({r.country for r in availability.yield_requirements("2000-01")})
    irs, irs_keys, irs_dl = fetch("IRS", IRS_SEARCH_KEY, yield_countries, raw_dir, "irs_10y", get)
    irs = irs[irs["FREQ"] == "M"]
    irs_keys = [k for k in irs_keys if k.split(".")[1] == "M"]

    currencies = [e.legacy_currency for e in config.ADOPTION_EVENTS]
    exr, exr_keys, exr_dl = fetch("EXR", EXR_SEARCH_KEY, currencies, raw_dir, "exr_daily", get)

    table = pd.DataFrame(
        yield_rows(irs, irs_keys, irs_dl) + fx_rows(exr, exr_keys, exr_dl), columns=COLUMNS
    )
    out_dir.mkdir(parents=True, exist_ok=True)
    table.to_csv(out_dir / "data_availability.csv", index=False)
    pd.DataFrame(split_rows(irs, irs_keys)).to_csv(out_dir / "series_splits.csv", index=False)
    coverage = pd.DataFrame(
        coverage_rows(irs, irs_keys, "IRS", irs_dl)
        + coverage_rows(exr, exr_keys, "EXR", exr_dl, daily=True),
        columns=COVERAGE_COLUMNS,
    )
    coverage.to_csv(out_dir / "series_coverage.csv", index=False)
    quality.stale_table(irs).to_csv(out_dir / "stale_runs.csv", index=False)
    return table


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw-dir", type=Path, default=Path("data/raw"))
    parser.add_argument("--out-dir", type=Path, default=Path("outputs/tables"))
    args = parser.parse_args()
    table = run(args.raw_dir, args.out_dir)
    print(table[["country", "role", "series_key", "start", "end", "meets_required"]])


if __name__ == "__main__":
    main()
