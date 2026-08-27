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

url = "https://air-quality-api.open-meteo.com/v1/air-quality"

params = {
    "latitude": [l["lat"] for l in locations],
    "longitude": [l["lon"] for l in locations],
    "start_date": "2019-01-01",
    "end_date": "2026-08-26",
    "hourly": [
        "pm10",
        "pm2_5",
        "carbon_monoxide",
        "carbon_dioxide",
        "nitrogen_dioxide",
        "sulphur_dioxide",
        "ozone",
        "dust",
        "ammonia",
        "methane",
        "alder_pollen",
        "birch_pollen",
        "grass_pollen",
        "mugwort_pollen",
        "olive_pollen",
        "ragweed_pollen",
        "uv_index",
        "uv_index_clear_sky",
    ],
    "timezone": "GMT",
}

responses = openmeteo.weather_api(url, params=params)

all_air_quality = []

for location, response in zip(locations, responses):

    print(f"Processing {location['city']}")

    hourly = response.Hourly()

    df = pd.DataFrame({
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

        # Air quality variables
        "pm10": hourly.Variables(0).ValuesAsNumpy(),
        "pm2_5": hourly.Variables(1).ValuesAsNumpy(),
        "carbon_monoxide": hourly.Variables(2).ValuesAsNumpy(),
        "carbon_dioxide": hourly.Variables(3).ValuesAsNumpy(),
        "nitrogen_dioxide": hourly.Variables(4).ValuesAsNumpy(),
        "sulphur_dioxide": hourly.Variables(5).ValuesAsNumpy(),
        "ozone": hourly.Variables(6).ValuesAsNumpy(),
        "dust": hourly.Variables(7).ValuesAsNumpy(),
        "ammonia": hourly.Variables(8).ValuesAsNumpy(),
        "methane": hourly.Variables(9).ValuesAsNumpy(),
        "alder_pollen": hourly.Variables(10).ValuesAsNumpy(),
        "birch_pollen": hourly.Variables(11).ValuesAsNumpy(),
        "grass_pollen": hourly.Variables(12).ValuesAsNumpy(),
        "mugwort_pollen": hourly.Variables(13).ValuesAsNumpy(),
        "olive_pollen": hourly.Variables(14).ValuesAsNumpy(),
        "ragweed_pollen": hourly.Variables(15).ValuesAsNumpy(),
        "uv_index": hourly.Variables(16).ValuesAsNumpy(),
        "uv_index_clear_sky": hourly.Variables(17).ValuesAsNumpy(),
    })

    all_air_quality.append(df)

# Combine all cities
air_quality_df = pd.concat(all_air_quality, ignore_index=True)

# Save staging CSV
air_quality_df.to_csv("data/air_quality_staging.csv", index=False)

print("\nAir quality extraction complete.")
print(f"Rows exported: {len(air_quality_df):,}")
