from __future__ import annotations

from datetime import date
from pathlib import Path
from typing import Iterable

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_FILE = "hour.csv"

SEASON_LABELS = {
    1: "Season 1 (Spring)",
    2: "Season 2 (Summer)",
    3: "Season 3 (Fall)",
    4: "Season 4 (Winter)",
}
WEATHER_LABELS = {
    1: "Clear / partly cloudy",
    2: "Mist / cloudy",
    3: "Light rain or snow",
    4: "Heavy rain or snow",
}


def load_hourly_dataset(data_dir: str | Path = PROJECT_ROOT) -> pd.DataFrame:
    """Load the hourly source CSV and add readable, derived columns."""
    path = Path(data_dir) / DATA_FILE
    if not path.is_file():
        raise FileNotFoundError(f"Could not find the hourly data at {path}.")

    data = pd.read_csv(path, parse_dates=["dteday"])
    required = {
        "dteday",
        "season",
        "weathersit",
        "workingday",
        "hr",
        "temp",
        "casual",
        "registered",
        "cnt",
    }
    missing_columns = required.difference(data.columns)
    if missing_columns:
        missing = ", ".join(sorted(missing_columns))
        raise ValueError(f"{path.name} is missing required hourly columns: {missing}.")

    data["year"] = data["dteday"].dt.year
    data["month_name"] = data["dteday"].dt.month_name()
    data["weekday_name"] = data["dteday"].dt.day_name()
    data["season_label"] = data["season"].map(SEASON_LABELS).fillna(
        data["season"].map(lambda value: f"Season {value}")
    )
    data["weather_label"] = data["weathersit"].map(WEATHER_LABELS).fillna(
        data["weathersit"].map(lambda value: f"Weather {value}")
    )
    data["temp_c"] = data["temp"] * 41
    data["atemp_c"] = data["atemp"] * 50 if "atemp" in data else pd.NA
    data["humidity_pct"] = data["hum"] * 100 if "hum" in data else pd.NA
    return data


def filter_data(
    data: pd.DataFrame,
    *,
    date_range: tuple[date, date] | None = None,
    years: Iterable[int] | None = None,
    seasons: Iterable[int] | None = None,
    weather_situations: Iterable[int] | None = None,
    workingday: bool | None = None,
    temp_range_c: tuple[float, float] | None = None,
    count_range: tuple[int, int] | None = None,
    hour_range: tuple[int, int] | None = None,
) -> pd.DataFrame:
    """Return records matching all supplied filters."""
    mask = pd.Series(True, index=data.index)

    if date_range is not None:
        start, end = date_range
        mask &= data["dteday"].dt.date.between(start, end)
    if years is not None:
        mask &= data["year"].isin(list(years))
    if seasons is not None:
        mask &= data["season"].isin(list(seasons))
    if weather_situations is not None:
        mask &= data["weathersit"].isin(list(weather_situations))
    if workingday is not None:
        mask &= data["workingday"].eq(int(workingday))
    if temp_range_c is not None:
        low, high = temp_range_c
        mask &= data["temp_c"].between(low, high)
    if count_range is not None:
        low, high = count_range
        mask &= data["cnt"].between(low, high)
    if hour_range is not None:
        if "hr" not in data.columns:
            raise ValueError("An hour range can only be used with hourly data.")
        low, high = hour_range
        mask &= data["hr"].between(low, high)

    return data.loc[mask].copy()
