from __future__ import annotations

import altair as alt
import pandas as pd


WEEKDAY_ORDER = [
    "Monday",
    "Tuesday",
    "Wednesday",
    "Thursday",
    "Friday",
    "Saturday",
    "Sunday",
]


def rentals_over_time(data: pd.DataFrame) -> alt.Chart:
    values = (
        data.groupby("dteday", as_index=False)["cnt"]
        .sum()
        .rename(columns={"cnt": "Rental count"})
    )
    return (
        alt.Chart(values, title="Rentals over time")
        .mark_line()
        .encode(
            x=alt.X("dteday:T", title="Date"),
            y=alt.Y("Rental count:Q", title="Rental count"),
            tooltip=[
                alt.Tooltip("dteday:T", title="Date"),
                alt.Tooltip("Rental count:Q", format=","),
            ],
        )
        .properties(height=320)
    )


def monthly_trend(data: pd.DataFrame) -> alt.Chart:
    data = data.copy()
    data["month_number"] = data["dteday"].dt.month
    data["Month"] = data["month_number"].map(
        lambda value: [
            "Jan", "Feb", "Mar", "Apr", "May", "Jun",
            "Jul", "Aug", "Sep", "Oct", "Nov", "Dec",
        ][value - 1]
    )
    data["Year"] = data["year"].astype(str)
    monthly = (
        data.groupby(["month_number", "Month", "Year"], as_index=False)["cnt"]
        .sum()
        .rename(columns={"cnt": "Rental count"})
        .sort_values("month_number")
    )
    return (
        alt.Chart(monthly, title="Monthly rentals by year")
        .mark_line(point=True)
        .encode(
            x=alt.X("Month:N", title="Month", sort=[
                "Jan", "Feb", "Mar", "Apr", "May", "Jun",
                "Jul", "Aug", "Sep", "Oct", "Nov", "Dec",
            ]),
            y=alt.Y("Rental count:Q", title="Rental count"),
            color=alt.Color("Year:N", title="Year"),
            tooltip=[
                alt.Tooltip("Month:N"),
                alt.Tooltip("Year:N"),
                alt.Tooltip("Rental count:Q", format=","),
            ],
        )
        .properties(height=320)
    )


def user_type_figure(data: pd.DataFrame) -> alt.Chart:
    totals = data[["casual", "registered"]].sum()
    rider_types = pd.DataFrame(
        {"Rider type": ["Casual", "Registered"], "Rentals": totals.to_numpy()}
    )
    return (
        alt.Chart(rider_types, title="Rentals by rider type")
        .mark_arc(innerRadius=55)
        .encode(
            theta=alt.Theta("Rentals:Q"),
            color=alt.Color("Rider type:N", legend=alt.Legend(title="Rider type")),
            tooltip=[
                alt.Tooltip("Rider type:N"),
                alt.Tooltip("Rentals:Q", format=","),
            ],
        )
        .properties(height=320)
    )


def hourly_pattern(data: pd.DataFrame) -> alt.Chart:
    hourly = (
        data.groupby("hr", as_index=False)["cnt"]
        .mean()
        .rename(columns={"cnt": "Average rentals"})
    )
    return (
        alt.Chart(hourly, title="Average rentals by hour")
        .mark_bar()
        .encode(
            x=alt.X("hr:O", title="Hour of day"),
            y=alt.Y("Average rentals:Q", title="Mean rentals per hour"),
            tooltip=[
                alt.Tooltip("hr:O", title="Hour"),
                alt.Tooltip("Average rentals:Q", format=".1f"),
            ],
        )
        .properties(height=320)
    )


def weekday_pattern(data: pd.DataFrame) -> alt.Chart:
    weekday = (
        data.groupby("weekday_name", as_index=False)["cnt"]
        .mean()
        .rename(columns={"cnt": "Average rentals"})
    )
    weekday["weekday_name"] = pd.Categorical(
        weekday["weekday_name"],
        categories=WEEKDAY_ORDER,
        ordered=True,
    )
    weekday = weekday.sort_values("weekday_name")
    return (
        alt.Chart(weekday, title="Average rentals by weekday")
        .mark_bar()
        .encode(
            x=alt.X("weekday_name:N", title="Weekday", sort=WEEKDAY_ORDER),
            y=alt.Y("Average rentals:Q", title="Mean rentals per hour"),
            tooltip=[
                alt.Tooltip("weekday_name:N", title="Weekday"),
                alt.Tooltip("Average rentals:Q", format=".1f"),
            ],
        )
        .properties(height=320)
    )


def hourly_heatmap(data: pd.DataFrame) -> alt.Chart:
    heatmap = (
        data.groupby(["weekday_name", "hr"], as_index=False, observed=True)["cnt"]
        .mean()
        .rename(columns={"cnt": "Average rentals"})
    )
    return (
        alt.Chart(heatmap, title="Average rentals by weekday and hour")
        .mark_rect()
        .encode(
            x=alt.X("hr:O", title="Hour of day"),
            y=alt.Y("weekday_name:N", title="Weekday", sort=WEEKDAY_ORDER),
            color=alt.Color(
                "Average rentals:Q",
                title="Mean rentals",
                scale=alt.Scale(scheme="yelloworangered"),
            ),
            tooltip=[
                alt.Tooltip("weekday_name:N", title="Weekday"),
                alt.Tooltip("hr:O", title="Hour"),
                alt.Tooltip("Average rentals:Q", format=".1f"),
            ],
        )
        .properties(height=350)
    )


def weather_scatter(data: pd.DataFrame) -> alt.Chart:
    scatter = data
    if len(scatter) > 5000:
        scatter = scatter.sample(n=5000, random_state=42)
    scatter = scatter.rename(
        columns={
            "temp_c": "Temperature",
            "cnt": "Rental count",
            "weather_label": "Weather",
        }
    )
    return (
        alt.Chart(scatter, title="Rentals and temperature")
        .mark_circle(size=35, opacity=0.65)
        .encode(
            x=alt.X("Temperature:Q", title="Temperature (°C)"),
            y=alt.Y("Rental count:Q", title="Rental count"),
            color=alt.Color("Weather:N", title="Weather"),
            tooltip=[
                alt.Tooltip("Temperature:Q", format=".1f"),
                alt.Tooltip("Rental count:Q", format=","),
                alt.Tooltip("Weather:N"),
            ],
        )
        .properties(height=320)
    )


def rentals_by_temperature(data: pd.DataFrame) -> alt.Chart:
    temperature_bins = pd.cut(data["temp_c"], bins=10, duplicates="drop")
    means = data.groupby(temperature_bins, observed=True)["cnt"].mean()
    temperature = pd.DataFrame(
        {
            "Temperature": [interval.mid for interval in means.index],
            "Average rentals": means.to_numpy(),
        }
    )
    return (
        alt.Chart(temperature, title="Mean hourly rentals by temperature range")
        .mark_line(point=True)
        .encode(
            x=alt.X("Temperature:Q", title="Temperature (°C)"),
            y=alt.Y("Average rentals:Q", title="Mean rentals per hour"),
            tooltip=[
                alt.Tooltip("Temperature:Q", format=".1f"),
                alt.Tooltip("Average rentals:Q", format=".1f"),
            ],
        )
        .properties(height=320)
    )


def correlation_figure(data: pd.DataFrame) -> alt.Chart:
    columns = ["temp_c", "atemp_c", "humidity_pct", "windspeed", "cnt"]
    columns = [
        column
        for column in columns
        if column in data.columns and data[column].nunique() > 1
    ]
    if len(columns) < 2:
        return (
            alt.Chart(
                pd.DataFrame({
                    "text": [
                        "Not enough variation in the selected records to calculate correlations."
                    ]
                }),
                title="Correlation between numeric variables",
            )
            .mark_text(fontSize=16)
            .encode(text="text:N")
            .properties(height=320)
        )

    labels = {
        "temp_c": "Temperature",
        "atemp_c": "Feels-like",
        "humidity_pct": "Humidity",
        "windspeed": "Wind speed",
        "cnt": "Rentals",
    }
    correlation = data[columns].corr()
    correlation.index = [labels.get(column, column) for column in correlation.index]
    correlation.columns = [labels.get(column, column) for column in correlation.columns]
    heatmap = correlation.reset_index().melt(
        id_vars="index",
        var_name="Column",
        value_name="Correlation",
    ).rename(columns={"index": "Variable"})

    base = alt.Chart(heatmap, title="Correlation between numeric variables")
    rect = base.mark_rect().encode(
        x=alt.X("Column:N", title=None),
        y=alt.Y("Variable:N", title=None),
        color=alt.Color(
            "Correlation:Q",
            scale=alt.Scale(scheme="redblue", domain=[-1, 1]),
        ),
        tooltip=[
            alt.Tooltip("Variable:N"),
            alt.Tooltip("Column:N"),
            alt.Tooltip("Correlation:Q", format=".2f"),
        ],
    )
    text = base.mark_text().encode(
        x="Column:N",
        y="Variable:N",
        text=alt.Text("Correlation:Q", format=".2f"),
        color=alt.condition(
            abs(alt.datum.Correlation) > 0.5,
            alt.value("white"),
            alt.value("black"),
        ),
    )
    return (rect + text).properties(height=380)
