"""Load and validate the original mission_launches.csv file."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

# Exact column names found in the original CSV (as read by pandas).
EXPECTED_COLUMNS = [
    "Unnamed: 0.1",
    "Unnamed: 0",
    "Organisation",
    "Location",
    "Date",
    "Detail",
    "Rocket_Status",
    "Price",
    "Mission_Status",
]

CSV_NAME = "mission_launches.csv"


def find_data_file(start: str | Path | None = None) -> Path:
    """Locate mission_launches.csv.

    Looks in the given folder, its ``data/`` sub-folder, and up to three parent
    folders (also checking a ``SpaceRace-Analytics/`` sub-folder at each level).
    Raises ``FileNotFoundError`` with a helpful message if nothing is found.
    """
    start = Path(start) if start else Path.cwd()
    start = start.resolve()
    searched = []
    for base in [start, *list(start.parents)[:3]]:
        for candidate in (
            base / "data" / CSV_NAME,
            base / CSV_NAME,
            base / "SpaceRace-Analytics" / "data" / CSV_NAME,
        ):
            searched.append(str(candidate))
            if candidate.is_file():
                return candidate
    raise FileNotFoundError(
        f"Could not find '{CSV_NAME}'. Place it in the project's data/ folder "
        "or pass an explicit path. Locations checked:\n  " + "\n  ".join(searched)
    )


def load_raw_data(path: str | Path | None = None) -> pd.DataFrame:
    """Load the original CSV unchanged and validate its columns."""
    csv_path = Path(path) if path else find_data_file()
    if not csv_path.is_file():
        raise FileNotFoundError(f"Data file not found: {csv_path}")
    df = pd.read_csv(csv_path)
    missing = [c for c in EXPECTED_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(
            f"{csv_path.name} is missing expected columns: {missing}. "
            f"Found: {list(df.columns)}"
        )
    return df
