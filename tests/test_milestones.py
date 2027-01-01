from pathlib import Path

import pytest

from euro_adoption_spreads import config
from euro_adoption_spreads import milestones as ms

TABLE = Path(__file__).resolve().parents[1] / "reference" / "milestones.csv"
HEADER = "country,milestone,date,precision,status,source,source_url,note\n"


def test_reference_table_is_valid() -> None:
    df = ms.load(TABLE)
    joiners = {e.country for e in config.ADOPTION_EVENTS}
    others = (
        set(config.CHART_A_COUNTRIES)
        | {config.BASE_COUNTRY}
        | set(config.NON_ADOPTER_COMPARATORS)
        | set(config.GR_COMPARATORS)
        | set(config.EXTRA_NON_ADOPTERS)
    )
    assert joiners <= set(df["country"]) <= joiners | others
    founders = df[df["country"].isin(config.CHART_A_COUNTRIES + (config.BASE_COUNTRY,))]
    assert set(founders.loc[founders["milestone"] == "euro_entry", "date"]) == {"1999-01-01"}


def test_reference_table_matches_config_dates() -> None:
    df = ms.load(TABLE)
    for event in config.ADOPTION_EVENTS:
        rows = df[df["country"] == event.country].set_index("milestone")["date"]
        assert rows["euro_entry"] == event.entry.isoformat(), event.country
        assert rows["council_decision"] == event.decision.isoformat(), event.country


def test_verified_rows_cite_a_url() -> None:
    df = ms.load(TABLE)
    verified = df[df["status"] == "verified"]
    assert (verified["source_url"].str.startswith("https://")).all()


def test_load_rejects_unknown_status(tmp_path) -> None:
    path = tmp_path / "m.csv"
    path.write_text(HEADER + "HR,euro_entry,2023-01-01,day,guessed,x,,\n", encoding="utf-8")
    with pytest.raises(ValueError, match="status"):
        ms.load(path)


def test_load_requires_unverified_when_date_missing(tmp_path) -> None:
    path = tmp_path / "m.csv"
    path.write_text(HEADER + "GR,convergence_report,,,verified,x,,\n", encoding="utf-8")
    with pytest.raises(ValueError, match="unverified"):
        ms.load(path)


def test_for_country_skips_undated_and_sorts(tmp_path) -> None:
    path = tmp_path / "m.csv"
    path.write_text(
        HEADER
        + "GR,euro_entry,2001-01-01,day,verified,x,https://a,\n"
        + "GR,convergence_report,,,unverified,x,,\n"
        + "GR,erm_entry,1998-03-16,day,verified,x,https://a,\n",
        encoding="utf-8",
    )
    rows = ms.for_country(ms.load(path), "GR")
    assert rows["milestone"].tolist() == ["erm_entry", "euro_entry"]
