"""source.py with fake API answers: no internet needed."""
import datetime as dt

import pytest
import requests

import source

CITY = {"name": "Berlin", "latitude": 52.52, "longitude": 13.41, "timezone": "Europe/Berlin"}


class FakeResponse:
    def __init__(self, status, body):
        self.status_code = status
        self.ok = status < 400
        self._body = body

    def json(self):
        return self._body


def answer(monkeypatch, status, body):
    """Make requests.get return this answer, and remember what was asked."""
    asked = {}

    def fake_get(url, params, timeout, headers):
        asked.update(url=url, params=params, timeout=timeout)
        return FakeResponse(status, body)

    monkeypatch.setattr(source.requests, "get", fake_get)
    return asked


def test_current_values_become_one_row(monkeypatch):
    asked = answer(monkeypatch, 200, {"current": {
        "time": "2026-12-18T21:15", "interval": 900,
        "temperature_2m": 3.3, "relative_humidity_2m": 86, "wind_speed_10m": 8.2}})
    row = source.read_current(CITY)
    assert row == {"time": dt.datetime(2026, 12, 18, 21, 15), "temperature": 3.3, "humidity": 86, "wind": 8.2}
    assert asked["params"]["current"] == "temperature_2m,relative_humidity_2m,wind_speed_10m"
    assert asked["timeout"] == 30


def test_hourly_lists_are_joined_and_future_hours_dropped(monkeypatch):
    answer(monkeypatch, 200, {"utc_offset_seconds": 0, "hourly": {
        "time": ["2020-01-01T00:00", "2020-01-01T01:00", "2999-01-01T00:00"],
        "temperature_2m": [7.7, 7.6, 1.0],
        "relative_humidity_2m": [90, 91, 50],
        "wind_speed_10m": [12.4, 11.0, 5.0]}})
    rows = source.read_days(CITY, dt.date(2020, 1, 1), dt.date(2020, 1, 1))
    assert [r["temperature"] for r in rows] == [7.7, 7.6]          # time[i] goes with value[i]
    assert rows[1] == {"time": dt.datetime(2020, 1, 1, 1), "temperature": 7.6, "humidity": 91, "wind": 11.0}


def test_bad_request_stops_with_the_service_reason(monkeypatch):
    answer(monkeypatch, 400, {"error": True, "reason": "Past days is invalid."})
    with pytest.raises(source.SourceError) as error:
        source.read_current(CITY)
    assert "Past days is invalid." in str(error.value)
    assert error.value.retry is False


def test_server_problem_can_be_retried(monkeypatch):
    answer(monkeypatch, 503, {})
    with pytest.raises(source.SourceError) as error:
        source.read_current(CITY)
    assert error.value.retry is True


def test_no_connection_can_be_retried(monkeypatch):
    def no_network(*args, **kwargs):
        raise requests.ConnectionError("down")
    monkeypatch.setattr(source.requests, "get", no_network)
    with pytest.raises(source.SourceError) as error:
        source.read_current(CITY)
    assert "No connection" in str(error.value)
    assert error.value.retry is True


def test_city_search(monkeypatch):
    answer(monkeypatch, 200, {"results": [{"name": "Berlin", "latitude": 52.52437, "longitude": 13.41053,
                                           "country": "Germany", "admin1": "State of Berlin",
                                           "timezone": "Europe/Berlin"}]})
    assert source.find_cities("Berlin") == [{"name": "Berlin", "country": "Germany", "region": "State of Berlin",
                                             "latitude": 52.52437, "longitude": 13.41053,
                                             "timezone": "Europe/Berlin"}]
