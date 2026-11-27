# Capital Bikeshare Hourly Explorer

A modular Streamlit dashboard for analyzing the hourly Capital Bikeshare dataset
from 2011–2012. The dashboard reads `hour.csv` only; `day.csv` is not used.

## streamlit app link
https://bike-sharing-analysis-ehab.streamlit.app/

## Features

- Filter by date, year, season, weather, working-day status, temperature, rental
- count per hour, and hour of day.
- Explore demand over time, monthly totals, rider types, weekday/hour patterns,
  weather relationships, and descriptive insights.
- Download the currently filtered records as CSV.

Temperature is converted from the dataset's normalized `temp` value to Celsius
using the source documentation's `temp * 41` conversion. The hourly CSV contains
some dates with fewer than 24 records, so charts use the records present and do
not treat absent hours as zero-rental hours.

## Questions This Dashboard Helps Answer

- How does bike rental demand change throughout the day and across months?
- Which seasons and weather conditions are associated with higher rental demand?
- How do registered and casual riders differ in their usage patterns?
- How does demand vary between working days and non-working days?
- Is there a relationship between temperature and bike rentals?

## Key Performance Indicators

The dashboard provides summary metrics for the currently selected data, including:
- Total bike rentals
- Registered and casual rentals
- Average rentals per hour
- Peak rental hour

## Key Findings

The dashboard provides filter-aware descriptive insights to help users understand rental patterns and explore how demand changes across different conditions.

## Run locally

From this directory, create and activate a virtual environment, then install the
dependencies:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
streamlit run app.py
```

Keep `hour.csv` in this project directory. The app loads it directly and reports
a clear error if it is missing.

## Run tests

```powershell
python -m unittest discover -s tests
```

## Project layout

```text
app.py                  Streamlit UI, sidebar filters, tabs, and page layout
bike_dashboard/
  data.py               CSV loading, derived columns, and filtering
  figures.py            Interactive Altair chart builders
  insights.py           Filter-aware descriptive insights
tests/
  test_data.py          Focused tests for loading and filters
hour.csv                Hourly source data used by the dashboard
requirements.txt        Python dependencies
```
