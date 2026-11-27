from __future__ import annotations

import math

import streamlit as st

from bike_dashboard.data import (
    SEASON_LABELS,
    WEATHER_LABELS,
    filter_data,
    load_hourly_dataset,
)
from bike_dashboard.figures import (
    correlation_figure,
    hourly_heatmap,
    hourly_pattern,
    monthly_trend,
    rentals_by_temperature,
    rentals_over_time,
    user_type_figure,
    weather_scatter,
    weekday_pattern,
)
from bike_dashboard.insights import build_insights


st.set_page_config(
    page_title="Capital Bikeshare Explorer",
    page_icon="🚲",
    layout="wide",
)


@st.cache_data(show_spinner=False)
def get_dataset():
    return load_hourly_dataset()


def build_sidebar(data):
    st.sidebar.header("Filters")

    start_date = data["dteday"].min().date()
    end_date = data["dteday"].max().date()
    selected_dates = st.sidebar.date_input(
        "Date range",
        value=(start_date, end_date),
        min_value=start_date,
        max_value=end_date,
        key="dates",
    )
    if isinstance(selected_dates, (tuple, list)) and len(selected_dates) == 2:
        date_range = (selected_dates[0], selected_dates[1])
    else:
        date_range = (start_date, end_date)

    available_years = sorted(data["year"].unique().tolist())
    years = st.sidebar.multiselect(
        "Year",
        options=available_years,
        default=available_years,
        key="years",
    )

    available_seasons = sorted(data["season"].unique().tolist())
    seasons = st.sidebar.multiselect(
        "Season",
        options=available_seasons,
        default=available_seasons,
        format_func=lambda value: SEASON_LABELS.get(value, f"Season {value}"),
        key="seasons",
    )

    available_weather = sorted(data["weathersit"].unique().tolist())
    weather = st.sidebar.multiselect(
        "Weather",
        options=available_weather,
        default=available_weather,
        format_func=lambda value: WEATHER_LABELS.get(value, f"Weather {value}"),
        key="weather",
    )

    workingday_choice = st.sidebar.selectbox(
        "Day type", ["All days", "Working days", "Non-working days"]
    )
    workingday = {
        "All days": None,
        "Working days": True,
        "Non-working days": False,
    }[workingday_choice]

    min_temp = math.floor(float(data["temp_c"].min()) * 2) / 2
    max_temp = math.ceil(float(data["temp_c"].max()) * 2) / 2
    temp_range = st.sidebar.slider(
        "Temperature (°C)",
        min_value=min_temp,
        max_value=max_temp,
        value=(min_temp, max_temp),
        step=0.5,
        key="temperature",
    )

    min_count = int(data["cnt"].min())
    max_count = int(data["cnt"].max())
    count_range = st.sidebar.slider(
        "Rental count per hour",
        min_value=min_count,
        max_value=max_count,
        value=(min_count, max_count),
        key="count",
    )

    hour_range = st.sidebar.slider(
        "Hour of day",
        min_value=0,
        max_value=23,
        value=(0, 23),
        key="hours",
    )

    return filter_data(
        data,
        date_range=date_range,
        years=years,
        seasons=seasons,
        weather_situations=weather,
        workingday=workingday,
        temp_range_c=temp_range,
        count_range=count_range,
        hour_range=hour_range,
    )


def show_overview(data):
    total_rentals = int(data["cnt"].sum())
    average_rentals = data["cnt"].mean()
    average_temp = data["temp_c"].mean()
    casual_share = data["casual"].sum() / total_rentals if total_rentals else 0

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total rentals", f"{total_rentals:,}")
    col2.metric("Average rentals per hour", f"{average_rentals:,.1f}")
    col3.metric("Average temperature", f"{average_temp:.1f} °C")
    col4.metric("Casual rider share", f"{casual_share:.1%}")

    st.altair_chart(
        rentals_over_time(data),
        width="stretch",
        alt="Rental counts over time",
    )
    left, right = st.columns(2)
    with left:
        st.altair_chart(
            monthly_trend(data),
            width="stretch",
            alt="Monthly rental totals by year",
        )
    with right:
        st.altair_chart(
            user_type_figure(data),
            width="stretch",
            alt="Share of casual and registered bike rentals",
        )


def show_time_patterns(data):
    left, right = st.columns(2)
    with left:
        st.altair_chart(
            hourly_pattern(data),
            width="stretch",
            alt="Average rentals by hour of day",
        )
    with right:
        st.altair_chart(
            weekday_pattern(data),
            width="stretch",
            alt="Average rentals by weekday",
        )
    st.altair_chart(
        hourly_heatmap(data),
        width="stretch",
        alt="Heatmap of average rentals by weekday and hour",
    )


def show_weather(data):
    left, right = st.columns(2)
    with left:
        st.altair_chart(
            weather_scatter(data),
            width="stretch",
            alt="Rental counts by temperature and weather type",
        )
    with right:
        st.altair_chart(
            rentals_by_temperature(data),
            width="stretch",
            alt="Mean hourly rentals across temperature ranges",
        )
    st.altair_chart(
        correlation_figure(data),
        width="stretch",
        alt="Correlation between temperature, humidity, wind speed, and rentals",
    )


def main():
    st.title("🚲 Capital Bikeshare Data Explorer")
    st.caption(
        "Explore hourly bike rentals in Washington, D.C. (2011–2012). "
        "Charts and insights update with the sidebar filters."
    )

    data = get_dataset()
    filtered = build_sidebar(data)

    st.sidebar.caption(
        f"Showing {len(filtered):,} of {len(data):,} records."
    )
    if filtered.empty:
        st.warning("No records match these filters. Broaden one or more selections.")
        return

    overview_tab, time_tab, weather_tab, insights_tab, data_tab = st.tabs(
        ["Overview", "Time patterns", "Weather", "Insights", "Data"]
    )

    with overview_tab:
        show_overview(filtered)
    with time_tab:
        show_time_patterns(filtered)
    with weather_tab:
        show_weather(filtered)
    with insights_tab:
        st.subheader("What the selected records show")
        for insight in build_insights(filtered):
            st.markdown(f"- {insight}")
        st.caption(
            "These are descriptive statistics for the selected records; "
            "correlation does not establish cause and effect."
        )
    with data_tab:
        st.subheader("Filtered records")
        st.dataframe(filtered, width="stretch", hide_index=True)
        csv = filtered.to_csv(index=False).encode("utf-8")
        st.download_button(
            "Download filtered data as CSV",
            data=csv,
            file_name="bike_sharing_hourly_filtered.csv",
            mime="text/csv",
        )


if __name__ == "__main__":
    main()
