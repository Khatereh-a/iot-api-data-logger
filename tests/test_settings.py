"""settings.ini: a missing, empty or broken file must never stop the program."""
import pytest

import settings

EMPTY_VALUES = """# IoT API Data Logger settings. folder: leave empty for Documents\\IoT API Data Logger
[city]
name =
country =
region =
latitude =
longitude =
timezone =

[app]
folder =
"""


@pytest.fixture
def ini(tmp_path, monkeypatch):
    path = tmp_path / "settings.ini"
    monkeypatch.setattr(settings, "SETTINGS_FILE", path)
    return path


@pytest.mark.parametrize("text", [
    "",                                                     # empty file
    EMPTY_VALUES,                                           # all values empty
    "this is not an ini file",                              # no section header
    "[city]\nname = Vienna\n",                              # coordinates missing
    "[city]\nname = X\nlatitude = abc\nlongitude = 1\ntimezone = UTC\n",   # not a number
    "[city]\nname = X\nlatitude = 999\nlongitude = 1\ntimezone = UTC\n",   # out of range
])
def test_bad_file_gives_default_city(ini, text):
    ini.write_text(text, encoding="utf-8")
    assert settings.load() == {"city": settings.DEFAULT_CITY, "folder": ""}


def test_missing_file_gives_default_city(ini):
    assert settings.load()["city"] == settings.DEFAULT_CITY


def test_saved_city_comes_back(ini):
    vienna = {"name": "Vienna", "country": "Austria", "region": "",
              "latitude": 48.20849, "longitude": 16.37208, "timezone": "Europe/Vienna"}
    settings.save({"city": vienna, "folder": ""})
    assert settings.load()["city"] == vienna
