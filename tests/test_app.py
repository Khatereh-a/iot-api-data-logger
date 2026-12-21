"""The window (app.py), run without a browser. Fake API answers; files go to a temporary folder."""
import datetime as dt
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

import logbook
import settings
import source

APP = str(Path(__file__).resolve().parent.parent / "app.py")


@pytest.fixture
def app(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "SETTINGS_FILE", tmp_path / "settings.ini")
    monkeypatch.setenv("IOT_LOGGER_FOLDER", str(tmp_path / "data"))
    return AppTest.from_file(APP, default_timeout=30)


def button(at, text):
    return next(b for b in at.button if text in b.label)


def test_window_opens(app):
    app.run()
    assert not app.exception
    assert app.title[0].value.endswith("IoT API Data Logger")
    assert any("Not logging" in i.value for i in app.info)


def test_get_past_days_writes_the_excel_file(app, tmp_path, monkeypatch):
    rows = [{"time": dt.datetime(2026, 12, 17, h), "temperature": 4.0, "humidity": 80, "wind": 9.0}
            for h in range(24)]
    monkeypatch.setattr(source, "read_days", lambda city, first, last: rows)
    app.run()
    button(app, "Get past days").click().run()
    assert not app.exception
    assert any("24 added" in s.value for s in app.success)
    assert len(logbook.read_rows(tmp_path / "data" / "Berlin.xlsx")) == 24


def test_start_logging_switches_on(app):
    app.run()
    button(app, "Start logging").click().run()
    assert not app.exception
    assert app.session_state["logging"] is True
