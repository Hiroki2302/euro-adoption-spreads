"""Download and parse series from the ECB Data Portal API (SDMX REST, CSV format)."""

from __future__ import annotations

import hashlib
import io
import json
from collections.abc import Callable, Iterable
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path

import pandas as pd
import requests

API_ROOT = "https://data-api.ecb.europa.eu/service/data"
TIMEOUT_SECONDS = 60

# A getter takes a URL and returns the response body as text. Injected in tests.
Getter = Callable[[str], str]


def http_get_text(url: str) -> str:
    """Fetch a URL and return its body; raise on HTTP errors."""
    response = requests.get(url, timeout=TIMEOUT_SECONDS)
    response.raise_for_status()
    return response.text


def build_url(flow: str, key: str, *, keys_only: bool = False) -> str:
    """Build an ECB API URL for a dataset (flow) and an SDMX key (wildcards allowed)."""
    params = "format=csvdata"
    if keys_only:
        params = "detail=serieskeysonly&" + params
    return f"{API_ROOT}/{flow}/{key}?{params}"


@dataclass(frozen=True)
class Download:
    url: str
    text: str
    retrieved_at: str  # ISO 8601, UTC


def download(url: str, get: Getter = http_get_text, now: datetime | None = None) -> Download:
    """Fetch a URL and stamp the retrieval time."""
    text = get(url)
    stamp = (now or datetime.now(UTC)).isoformat(timespec="seconds")
    return Download(url=url, text=text, retrieved_at=stamp)


def save_raw(dl: Download, raw_dir: Path, name: str) -> Path:
    """Save a download unchanged as <name>.csv with a <name>.meta.json sidecar."""
    raw_dir.mkdir(parents=True, exist_ok=True)
    data_path = raw_dir / f"{name}.csv"
    data = dl.text.encode("utf-8")
    data_path.write_bytes(data)
    meta = {
        "url": dl.url,
        "retrieved_at": dl.retrieved_at,
        "bytes": len(data),
        "sha256": hashlib.sha256(data).hexdigest(),
    }
    (raw_dir / f"{name}.meta.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    return data_path


def parse_csv(text: str) -> pd.DataFrame:
    """Parse ECB 'csvdata' output. Values stay as published; blanks become NaN (not filled)."""
    df = pd.read_csv(io.StringIO(text), dtype=str, keep_default_na=False)
    if "OBS_VALUE" in df.columns:
        df["OBS_VALUE"] = pd.to_numeric(df["OBS_VALUE"].replace("", None), errors="raise")
    return df


def series_keys(text: str) -> list[str]:
    """Return the series keys listed in a 'serieskeysonly' (or full) CSV response."""
    df = parse_csv(text)
    return sorted(df["KEY"].unique().tolist()) if len(df) else []


def keys_for_area(keys: Iterable[str], ref_area: str, position: int = 2) -> list[str]:
    """Filter SDMX keys (FLOW.FREQ.AREA...) by the dimension at `position` (0 = flow)."""
    return sorted(k for k in keys if k.split(".")[position] == ref_area)
