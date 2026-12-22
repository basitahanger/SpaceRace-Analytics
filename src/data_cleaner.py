"""Cleaning helpers: dates, prices, countries and historical grouping."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

try:  # iso3166 is a required dependency (see requirements.txt)
    from iso3166 import countries as _iso_countries
except ImportError as exc:  # pragma: no cover
    raise ImportError("Install the 'iso3166' package: pip install iso3166") from exc

# --- Instructor-specified location corrections (applied to the raw country token)
INSTRUCTOR_COUNTRY_CORRECTIONS = {
    "Russia": "Russian Federation",
    "New Mexico": "USA",
    "Yellow Sea": "China",
    "Shahrud Missile Test Site": "Iran",
    "Pacific Missile Range Facility": "USA",
    "Barents Sea": "Russian Federation",
    "Gran Canaria": "USA",  # per course instructions (the site is actually in Spain)
}

# --- Additional name variants that the iso3166 package cannot look up directly
ISO_NAME_ALIASES = {
    "Iran": "Iran, Islamic Republic of",
    "North Korea": "Korea, Democratic People's Republic of",
    "South Korea": "Korea, Republic of",
}

MONTH_ORDER = [
    "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December",
]

# Soviet-era launch sites lie in today's Russia and Kazakhstan.
SOVIET_SITE_COUNTRIES = ("Russian Federation", "Kazakhstan")
COLD_WAR_END_YEAR = 1991
FAILURE_STATUSES = ("Failure", "Partial Failure", "Prelaunch Failure")


def parse_dates(series: pd.Series) -> pd.Series:
    """Parse 'Fri Aug 07, 2020 05:12 UTC' (time optional) into datetimes."""
    full = pd.to_datetime(series, format="%a %b %d, %Y %H:%M UTC", errors="coerce")
    date_only = pd.to_datetime(series, format="%a %b %d, %Y", errors="coerce")
    return full.fillna(date_only)


def parse_price(series: pd.Series) -> pd.Series:
    """Convert Price (strings such as '1,160.0') to float USD millions."""
    return pd.to_numeric(series.astype("string").str.replace(",", "", regex=False), errors="coerce")


def resolve_country(raw_name: str):
    """Return (standard_name, alpha3) for a raw country token, or (None, None)."""
    name = INSTRUCTOR_COUNTRY_CORRECTIONS.get(raw_name, raw_name)
    name = ISO_NAME_ALIASES.get(name, name)
    try:
        c = _iso_countries.get(name)
    except KeyError:
        return None, None
    return c.name, c.alpha3


def historical_group(country: str, year: int):
    """USSR for Soviet-era (<= 1991) launches from Russian/Kazakh sites, else the country."""
    if country in SOVIET_SITE_COUNTRIES and year <= COLD_WAR_END_YEAR:
        return "USSR"
    return country


def clean_launch_data(raw: pd.DataFrame) -> pd.DataFrame:
    """Return a cleaned copy of the raw launch data. No rows are dropped."""
    df = raw.copy()
    df = df.drop(columns=[c for c in ("Unnamed: 0", "Unnamed: 0.1") if c in df.columns])

    df["Date"] = parse_dates(df["Date"])
    df["Year"] = df["Date"].dt.year
    df["Month"] = df["Date"].dt.month
    df["Month_Name"] = df["Date"].dt.month_name()
    df["Day"] = df["Date"].dt.day
    df["Weekday"] = df["Date"].dt.day_name()

    df["Price"] = parse_price(df["Price"])  # USD millions, NaN if unknown
    df["Price_Known"] = df["Price"].notna()

    df["Country_Raw"] = df["Location"].astype(str).str.split(",").str[-1].str.strip()
    resolved = df["Country_Raw"].map(resolve_country)
    df["Country"] = resolved.str[0]
    df["Country_Code"] = resolved.str[1]
    df["Country_Resolved"] = df["Country"].notna()

    df["Is_Failure"] = df["Mission_Status"].isin(FAILURE_STATUSES)
    df["Rocket_Name"] = df["Detail"].str.split("|").str[0].str.strip()
    df["Historical_Group"] = [
        historical_group(c, y) if pd.notna(c) else None
        for c, y in zip(df["Country"], df["Year"])
    ]
    df["Duplicate_Flag"] = df.duplicated(subset=["Organisation", "Location", "Date", "Detail",
                                                 "Rocket_Status", "Price", "Mission_Status"], keep="first")
    return df


def save_cleaned_data(df: pd.DataFrame, path: str | Path) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=False)
    return path


if __name__ == "__main__":  # python -m src.data_cleaner
    from .data_loader import find_data_file, load_raw_data

    src_csv = find_data_file()
    out = save_cleaned_data(clean_launch_data(load_raw_data(src_csv)),
                            src_csv.parent / "cleaned_mission_launches.csv")
    print(f"Cleaned data written to {out}")
