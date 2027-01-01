"""Project constants: country groups, event dates and analysis windows.

These mirror CLAUDE.md. Series keys are NOT stored here: they are resolved from the
ECB API at run time so that no key is guessed.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date

BASE_COUNTRY = "DE"

# Chart A: spreads vs Germany. LU excluded (private-bond proxy until 2010-05).
CHART_A_COUNTRIES = ("AT", "BE", "ES", "FI", "FR", "IE", "IT", "NL", "PT")
CHART_A_START = "1999-01"
CHART_A_SUPPLEMENTARY_START = "1995-01"

# Chart B event window, in months relative to the entry month (entry month = 0).
EVENT_MONTHS_BEFORE = 24
EVENT_MONTHS_AFTER = 23


@dataclass(frozen=True)
class AdoptionEvent:
    country: str
    decision: date
    entry: date
    legacy_currency: str
    window_to_latest: bool = False  # True: post-entry window runs to the latest month


# EE excluded: no comparable 10-year government bond series.
# LT decision date verified: Council Decision 2014/509/EU of 23 July 2014 (OJ L 228).
ADOPTION_EVENTS = (
    AdoptionEvent("GR", date(2000, 6, 19), date(2001, 1, 1), "GRD"),
    AdoptionEvent("SI", date(2006, 7, 11), date(2007, 1, 1), "SIT"),
    AdoptionEvent("CY", date(2007, 7, 10), date(2008, 1, 1), "CYP"),
    AdoptionEvent("MT", date(2007, 7, 10), date(2008, 1, 1), "MTL"),
    AdoptionEvent("SK", date(2008, 7, 8), date(2009, 1, 1), "SKK"),
    AdoptionEvent("LV", date(2013, 7, 9), date(2014, 1, 1), "LVL"),
    AdoptionEvent("LT", date(2014, 7, 23), date(2015, 1, 1), "LTL"),
    AdoptionEvent("HR", date(2022, 7, 12), date(2023, 1, 1), "HRK"),
    AdoptionEvent("BG", date(2025, 7, 8), date(2026, 1, 1), "BGN", window_to_latest=True),
)

# Comparison group 2: non-adopters. GR uses a different set.
NON_ADOPTER_COMPARATORS = ("PL", "CZ", "HU")
GR_COMPARATORS = ("DK", "SE", "GB")
# Extra non-adopter used only in an alternative comparison group (exploratory).
EXTRA_NON_ADOPTERS = ("RO",)
