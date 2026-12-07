"""Download hourly Open-Meteo weather history for Spanish cities as CSV."""

import argparse
import csv
import json
import re
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import urlopen


GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
ARCHIVE_URL = "https://archive-api.open-meteo.com/v1/archive"
APP_DIR = Path(__file__).resolve().parent
WEATHER_DIR = APP_DIR / "weather_data"

# CSV column names and their corresponding Open-Meteo variables.
WEATHER_COLUMNS = {
    "temperature_c": "temperature_2m", ## температура воздуха на высоте 2 метра над землёй
    "humidity_pct": "relative_humidity_2m", ## влажность в процентах
    "wind_kmh": "wind_speed_10m",
    "wind_direction_deg": "wind_direction_10m",
    "wind_gust_kmh": "wind_gusts_10m", ## скорость порывов ветра (на выс. 10 м)
    "precipitation_mm": "precipitation", ## Количество осадков в миллиметрах (мм)
    "pressure_hpa": "pressure_msl", ## Атмосферное давление, приведенное к уровню моря
    "cloud_cover_pct": "cloud_cover", ## Общая облачность в процентах
}


def get_json(endpoint, **params):
    try:
        with urlopen(f"{endpoint}?{urlencode(params)}", timeout=30) as response:
            return json.load(response)
    except HTTPError as error:
        with error:
            try:
                reason = json.load(error).get("reason", error.reason)
            except ValueError:
                reason = error.reason
        raise RuntimeError(f"Open-Meteo HTTP {error.code}: {reason}") from error


def download_city(city, start_date, end_date, output_dir):
    matches = get_json(GEOCODING_URL, name=city, countryCode="ES", count=1)
    if not matches.get("results"):
        raise ValueError(f"No location found in Spain for {city!r}")
    location = matches["results"][0]

    payload = get_json(
        ARCHIVE_URL,
        latitude=location["latitude"],
        longitude=location["longitude"],
        start_date=start_date.isoformat(),
        end_date=end_date.isoformat(),
        hourly=",".join(WEATHER_COLUMNS.values()),
        timezone="GMT",
        temperature_unit="celsius",
        wind_speed_unit="kmh",
        precipitation_unit="mm",
    )
    hourly = payload["hourly"]
    timestamps = hourly["time"]
    expected_hours = ((end_date - start_date).days + 1) * 24
    if len(timestamps) != expected_hours:
        raise ValueError(f"Expected {expected_hours} hours, received {len(timestamps)}")
    measurements = [hourly[variable] for variable in WEATHER_COLUMNS.values()]

    city_slug = re.sub(r"[^\w-]+", "_", location["name"].lower()).strip("_")
    output_dir.mkdir(parents=True, exist_ok=True)
    path = output_dir / f"{city_slug}_{location['id']}_{start_date}_{end_date}.csv"
    temporary_file = NamedTemporaryFile(
        mode="w", encoding="utf-8", newline="", dir=output_dir, delete=False
    )
    temporary_path = Path(temporary_file.name)
    try:
        with temporary_file:
            writer = csv.writer(temporary_file)
            writer.writerow(["date_utc", "hour_utc", *WEATHER_COLUMNS])
            for timestamp, *values in zip(timestamps, *measurements, strict=True):
                day, hour = timestamp.split("T")
                writer.writerow([day, hour, *values])
        temporary_path.replace(path)
    finally:
        temporary_path.unlink(missing_ok=True)
    return path


def load_data(*cities, days=30, end_date=None, output_dir=WEATHER_DIR):
    # parser = argparse.ArgumentParser(description=__doc__)
    # parser.add_argument("cities", nargs="+", help="Spanish city names, e.g. Madrid Barcelona")
    # parser.add_argument("--days", type=int, default=30, help="Number of days (default: 30)")
    # parser.add_argument("--end", type=date.fromisoformat, help="Last day, inclusive (YYYY-MM-DD)")
    # parser.add_argument("--out", type=Path, default=Path("weather_data"), help="Output directory")
    # args = parser.parse_args()

    today = datetime.now(timezone.utc).date()
    end_date = end_date or today - timedelta(days=1)
    if days < 1:
        raise ValueError("Invalid days argument")
    if end_date >= today:
        raise ValueError("End must be before today (UTC)")
    try:
        start_date = end_date - timedelta(days=days - 1)
    except OverflowError:
        raise ValueError("Days is too large for the given end date")

    for city in cities:
        try:
            print(download_city(city, start_date, end_date, output_dir))
        except (OSError, RuntimeError, ValueError, KeyError) as error:
            print("An error occurred:", error)
            raise RuntimeError(f"An error occurred: {error}")
    return True

# if __name__ == "__main__":
#     raise SystemExit(load_data())
