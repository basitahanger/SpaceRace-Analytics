"""Reusable analysis helpers (statistics, annual counts, failure rates, spending)."""

from __future__ import annotations

import numpy as np
import pandas as pd

from .data_cleaner import FAILURE_STATUSES


def mission_status_table(df: pd.DataFrame) -> pd.DataFrame:
    counts = df["Mission_Status"].value_counts()
    return pd.DataFrame({"Count": counts, "Percent": (counts / len(df) * 100).round(2)})


def organisation_stats(df: pd.DataFrame) -> pd.DataFrame:
    """Per-organisation launches, known-price coverage, total and mean known price."""
    g = df.groupby("Organisation")
    out = pd.DataFrame({
        "Launches": g.size(),
        "Priced_Launches": g["Price"].count(),
        "Total_Known_Spend_USDm": g["Price"].sum(min_count=1),
        "Mean_Known_Price_USDm": g["Price"].mean(),
        "Success_Pct": g["Mission_Status"].apply(lambda s: (s == "Success").mean() * 100),
    })
    return out.sort_values("Launches", ascending=False)


def annual_launch_counts(df: pd.DataFrame) -> pd.Series:
    """Launches per year, with zero-launch years included."""
    counts = df.groupby("Year").size()
    return counts.reindex(range(int(df["Year"].min()), int(df["Year"].max()) + 1), fill_value=0)


def failure_rates_by_year(df: pd.DataFrame) -> pd.DataFrame:
    """Counts and percentages (denominator = all launches in the year)."""
    t = pd.crosstab(df["Year"], df["Mission_Status"])
    for status in ("Success", *FAILURE_STATUSES):
        if status not in t:
            t[status] = 0
    t["Total"] = t[["Success", *FAILURE_STATUSES]].sum(axis=1)
    t["Any_Failure"] = t[list(FAILURE_STATUSES)].sum(axis=1)
    t["Any_Failure_Pct"] = t["Any_Failure"] / t["Total"] * 100
    return t


def build_summary_statistics(df: pd.DataFrame) -> pd.DataFrame:
    """Headline statistics as a tidy Metric / Value / Note table."""
    price = df["Price"].dropna()
    annual = annual_launch_counts(df)
    rows = [
        ("Total missions", len(df), ""),
        ("Organisations", df["Organisation"].nunique(), ""),
        ("First launch date", df["Date"].min().date().isoformat(), ""),
        ("Last launch date", df["Date"].max().date().isoformat(), "2020 is a partial year"),
    ]
    for status, n in df["Mission_Status"].value_counts().items():
        rows.append((f"Missions: {status}", int(n), f"{n / len(df) * 100:.2f}% of all missions"))
    for status, n in df["Rocket_Status"].value_counts().items():
        rows.append((f"Rocket status: {status}", int(n), f"{n / len(df) * 100:.2f}% of all missions"))
    rows += [
        ("Missions with known price", int(price.size), f"{price.size / len(df) * 100:.2f}% coverage"),
        ("Missions with missing price", int(df["Price"].isna().sum()), "Excluded from price statistics only"),
        ("Mean known price (USD m)", round(price.mean(), 2), "Known prices only"),
        ("Median known price (USD m)", round(price.median(), 2), "Known prices only"),
        ("Minimum known price (USD m)", round(price.min(), 2), "Known prices only"),
        ("Maximum known price (USD m)", round(price.max(), 2), "Known prices only"),
        ("Mean launches per year", round(annual.mean(), 2), f"{annual.index.min()}-{annual.index.max()}"),
        ("Median launches per year", float(annual.median()), ""),
        ("Busiest year", int(annual.idxmax()), f"{int(annual.max())} launches"),
        ("Quietest year", int(annual.idxmin()), f"{int(annual.min())} launches"),
    ]
    return pd.DataFrame(rows, columns=["Metric", "Value", "Note"])
