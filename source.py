"""
Talks to the data source: the Open-Meteo weather API.

    INPUT: a city (latitude, longitude, time zone)  ->  PROCESS: HTTP GET, check the answer
    OUTPUT: rows like {"time": datetime, "temperature": 3.3, "humidity": 86, "wind": 8.2}

This is the only file that knows the API. To read from my own server later (for example my
ESP32 posting to it), replace this file and keep the same three functions.
"""

import datetime as dt

import requests

FORECAST_URL = "https://api.open-meteo.com/v1/forecast"
GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
VARIABLES = {"temperature": "temperature_2m", "humidity": "relative_humidity_2m", "wind": "wind_speed_10m"}
MAX_PAST_DAYS = 92          # the service allows about 92 days back
TIMEOUT = 30                # seconds; never wait forever
USER_AGENT = "iot-api-data-logger/1.0"


class SourceError(Exception):
    """A problem to show to the user. retry=False means trying again will not help."""

    def __init__(self, message, retry=True):
        super().__init__(message)
        self.retry = retry


def _get(url, params):
    """One HTTP GET. Returns the JSON body, or raises SourceError with a plain message."""
    try:
        response = requests.get(url, params=params, timeout=TIMEOUT, headers={"User-Agent": USER_AGENT})
    except requests.RequestException as error:
        raise SourceError(f"No connection to the weather service ({error.__class__.__name__}).") from None
    try:
        body = response.json()
    except ValueError:
        body = {}
    if response.status_code == 400:                    # our request is wrong: repeating it won't help
        raise SourceError(f"The weather service refused the request: {body.get('reason', 'bad request')}",
                          retry=False)
    if not response.ok:                                # busy, limit reached, server problem: try later
        raise SourceError(f"The weather service answered {response.status_code}.")
    return body


def _row(time_text, values):
    return {"time": dt.datetime.fromisoformat(time_text), **values}


def find_cities(name, count=5):
    """City name -> up to `count` matching places with their coordinates and time zone."""
    body = _get(GEOCODING_URL, {"name": name, "count": count, "language": "en", "format": "json"})
    return [{"name": r["name"],
             "country": r.get("country", ""),
             "region": r.get("admin1", ""),
             "latitude": r["latitude"],
             "longitude": r["longitude"],
             "timezone": r.get("timezone") or "auto"}
            for r in body.get("results") or []]


def read_current(city):
    """The current values (the service updates them every 15 minutes) as one row."""
    body = _get(FORECAST_URL, {"latitude": city["latitude"], "longitude": city["longitude"],
                               "current": ",".join(VARIABLES.values()), "timezone": city["timezone"]})
    current = body.get("current") or {}
    if "time" not in current:
        raise SourceError("The weather service sent no current values.")
    return _row(current["time"], {key: current.get(api) for key, api in VARIABLES.items()})


def read_days(city, first_day, last_day):
    """Hourly values from first_day to last_day (dates, both included). Only hours that have passed."""
    body = _get(FORECAST_URL, {"latitude": city["latitude"], "longitude": city["longitude"],
                               "hourly": ",".join(VARIABLES.values()), "timezone": city["timezone"],
                               "start_date": first_day.isoformat(), "end_date": last_day.isoformat()})
    hourly = body.get("hourly") or {}
    times = hourly.get("time") or []
    columns = {key: hourly.get(api) or [None] * len(times) for key, api in VARIABLES.items()}

    # The answer for today also holds forecast hours. Keep only the past, in the city's own time.
    city_now = (dt.datetime.now(dt.timezone.utc).replace(tzinfo=None)
                + dt.timedelta(seconds=body.get("utc_offset_seconds", 0)))
    rows = []
    for i, time_text in enumerate(times):                 # parallel lists: time[i] belongs with value[i]
        row = _row(time_text, {key: values[i] for key, values in columns.items()})
        if row["time"] <= city_now and row["temperature"] is not None:
            rows.append(row)
    return rows
