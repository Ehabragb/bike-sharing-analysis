from __future__ import annotations

import pandas as pd

from bike_dashboard.data import SEASON_LABELS, WEATHER_LABELS


def build_insights(data: pd.DataFrame) -> list[str]:
    """Create concise observations from the currently filtered records."""
    if data.empty:
        return ["No records match the selected filters."]

    observations = [
        (
            f"The selection contains {len(data):,} records with "
            f"{int(data['cnt'].sum()):,} rentals total "
            f"(mean {data['cnt'].mean():,.1f} rentals per hour)."
        )
    ]

    peak_index = data["cnt"].idxmax()
    peak = data.loc[peak_index]
    peak_label = peak["dteday"].strftime("%b %d, %Y")
    if "hr" in data.columns:
        peak_label += f" at {int(peak['hr']):02d}:00"
    observations.append(
        f"The highest-count hour is {peak_label}, with "
        f"{int(peak['cnt']):,} rentals."
    )

    total = data["cnt"].sum()
    if total:
        casual_share = data["casual"].sum() / total
        observations.append(
            f"Casual riders account for {casual_share:.1%} of rentals in this selection."
        )

    if data["temp_c"].nunique() > 1 and data["cnt"].nunique() > 1:
        temperature_correlation = data["temp_c"].corr(data["cnt"])
        direction = "positive" if temperature_correlation >= 0 else "negative"
        observations.append(
            f"Temperature and rentals have a {direction} correlation "
            f"(Pearson r = {temperature_correlation:.2f}); this is an association, "
            "not evidence that temperature alone caused the difference."
        )

    season_means = data.groupby("season")["cnt"].mean()
    if not season_means.empty:
        top_season = int(season_means.idxmax())
        season_name = SEASON_LABELS.get(top_season, f"Season {top_season}")
        observations.append(
            f"{season_name} has the highest mean rentals per hour "
            f"({season_means.max():,.1f} per hour) among the selected seasons."
        )

    if "hr" in data.columns:
        hourly_means = data.groupby("hr")["cnt"].mean()
        if not hourly_means.empty:
            busiest_hour = int(hourly_means.idxmax())
            observations.append(
                f"Hour {busiest_hour:02d}:00 has the highest average rentals "
                f"({hourly_means.max():,.1f}) among the selected hours."
            )

    weather_means = data.groupby("weathersit")["cnt"].mean()
    if len(weather_means) > 1:
        best_weather = int(weather_means.idxmax())
        weather_name = WEATHER_LABELS.get(best_weather, f"Weather {best_weather}")
        observations.append(
            f"{weather_name} has the highest mean rentals per hour "
            f"({weather_means.max():,.1f} per hour) among the selected weather conditions."
        )

    return observations
