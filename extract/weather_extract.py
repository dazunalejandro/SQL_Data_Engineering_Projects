import pandas as pd
from openmeteo_client import get_client

openmeteo = get_client()

# Locations
locations = [
    {"city": "Madrid", "lat": 40.4168, "lon": -3.7038},
    {"city": "Barcelona", "lat": 41.3851, "lon": 2.1734},
    {"city": "Oviedo", "lat": 43.3619, "lon": -5.8494},
    {"city": "Valencia", "lat": 39.4699, "lon": -0.3763},
]

url = "https://archive-api.open-meteo.com/v1/archive"

params = {
    "latitude": [l["lat"] for l in locations],
    "longitude": [l["lon"] for l in locations],
    "start_date": "2019-01-01",
    "end_date": "2026-08-26",
    "daily": [
        "sunrise",
        "sunset",
        "daylight_duration",
        "sunshine_duration",
    ],
    "hourly": [
        "temperature_2m",
        "relative_humidity_2m",
        "dew_point_2m",
        "apparent_temperature",
        "precipitation",
        "rain",
        "weather_code",
        "cloud_cover",
        "cloud_cover_low",
        "cloud_cover_mid",
        "cloud_cover_high",
        "wind_speed_10m",
        "wind_speed_100m",
    ],
    "timezone": "GMT",
}

responses = openmeteo.weather_api(url, params=params)

# Store all cities before exporting
all_hourly = []
all_daily = []

# Process each city
for location, response in zip(locations, responses):

    print(f"\nProcessing {location['city']}")

    # --------------------
    # Hourly data
    # --------------------
    hourly = response.Hourly()

    hourly_df = pd.DataFrame({
        "datetime": pd.date_range(
            start=pd.to_datetime(hourly.Time(), unit="s", utc=True),
            end=pd.to_datetime(hourly.TimeEnd(), unit="s", utc=True),
            freq=pd.Timedelta(seconds=hourly.Interval()),
            inclusive="left"
        ),

        # Location
        "city": location["city"],
        "latitude": location["lat"],
        "longitude": location["lon"],
        "elevation": response.Elevation(),

        # Weather
        "temperature_2m": hourly.Variables(0).ValuesAsNumpy(),
        "relative_humidity_2m": hourly.Variables(1).ValuesAsNumpy(),
        "dew_point_2m": hourly.Variables(2).ValuesAsNumpy(),
        "apparent_temperature": hourly.Variables(3).ValuesAsNumpy(),
        "precipitation": hourly.Variables(4).ValuesAsNumpy(),
        "rain": hourly.Variables(5).ValuesAsNumpy(),
        "weather_code": hourly.Variables(6).ValuesAsNumpy(),
        "cloud_cover": hourly.Variables(7).ValuesAsNumpy(),
        "cloud_cover_low": hourly.Variables(8).ValuesAsNumpy(),
        "cloud_cover_mid": hourly.Variables(9).ValuesAsNumpy(),
        "cloud_cover_high": hourly.Variables(10).ValuesAsNumpy(),
        "wind_speed_10m": hourly.Variables(11).ValuesAsNumpy(),
        "wind_speed_100m": hourly.Variables(12).ValuesAsNumpy(),
    })

    all_hourly.append(hourly_df)

    # --------------------
    # Daily data
    # --------------------
    daily = response.Daily()

    daily_df = pd.DataFrame({
        "date": pd.date_range(
            start=pd.to_datetime(daily.Time(), unit="s", utc=True),
            end=pd.to_datetime(daily.TimeEnd(), unit="s", utc=True),
            freq=pd.Timedelta(seconds=daily.Interval()),
            inclusive="left"
        ),

        # Location
        "city": location["city"],
        "latitude": location["lat"],
        "longitude": location["lon"],
        "elevation": response.Elevation(),

        # Daily variables
        "sunrise": pd.to_datetime(
            daily.Variables(0).ValuesInt64AsNumpy(),
            unit="s",
            utc=True
        ),
        "sunset": pd.to_datetime(
            daily.Variables(1).ValuesInt64AsNumpy(),
            unit="s",
            utc=True
        ),
        "daylight_duration": daily.Variables(2).ValuesAsNumpy(),
        "sunshine_duration": daily.Variables(3).ValuesAsNumpy(),
    })

    all_daily.append(daily_df)

# Combine all cities
hourly_weather = pd.concat(all_hourly, ignore_index=True)
daily_weather = pd.concat(all_daily, ignore_index=True)

# Save staging files
hourly_weather.to_csv("data/weather_hourly_staging.csv", index=False)
daily_weather.to_csv("data/weather_daily_staging.csv", index=False)

print("\nExtraction complete.")
print(f"Hourly rows: {len(hourly_weather):,}")
print(f"Daily rows: {len(daily_weather):,}")
