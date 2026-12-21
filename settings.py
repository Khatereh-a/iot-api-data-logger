"""
Settings: the chosen city and where the Excel files go. Stored in settings.ini next to the program.
settings.ini is created on first use and is not part of the repository (your city stays private).
"""

import configparser
import os
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
SETTINGS_FILE = Path(os.environ.get("IOT_LOGGER_SETTINGS", HERE / "settings.ini"))
APP_FOLDER_NAME = "IoT API Data Logger"
INTERVAL_MINUTES = 15          # the weather service updates its current values every 15 minutes

DEFAULT_CITY = {"name": "Berlin", "country": "Germany", "region": "State of Berlin",
                "latitude": 52.52437, "longitude": 13.41053, "timezone": "Europe/Berlin"}


def load():
    """Read settings.ini. A missing, empty or broken file gives the default city, never an error."""
    config = configparser.ConfigParser(interpolation=None)
    try:
        config.read(SETTINGS_FILE, encoding="utf-8")
    except (configparser.Error, UnicodeDecodeError):
        config = configparser.ConfigParser(interpolation=None)
    return {"city": _read_city(config),
            "folder": config.get("app", "folder", fallback="").strip()}


def _read_city(config):
    """The saved city, or the default city if any required value is missing or wrong."""
    if not config.has_section("city"):
        return dict(DEFAULT_CITY)
    saved = {key: config.get("city", key, fallback="").strip() for key in DEFAULT_CITY}
    try:
        latitude, longitude = float(saved["latitude"]), float(saved["longitude"])
    except ValueError:
        return dict(DEFAULT_CITY)
    if not (saved["name"] and saved["timezone"]
            and -90 <= latitude <= 90 and -180 <= longitude <= 180):
        return dict(DEFAULT_CITY)
    return {**saved, "latitude": latitude, "longitude": longitude}


def save(settings):
    config = configparser.ConfigParser(interpolation=None)
    config["city"] = {key: str(value) for key, value in settings["city"].items()}
    config["app"] = {"folder": settings.get("folder", "")}
    with open(SETTINGS_FILE, "w", encoding="utf-8") as file:
        file.write("# IoT API Data Logger settings. folder: leave empty for Documents\\IoT API Data Logger\n")
        config.write(file)


def documents_folder():
    """The real Documents folder, also when Windows moved it to OneDrive."""
    try:
        import winreg
        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER,
                             r"Software\Microsoft\Windows\CurrentVersion\Explorer\User Shell Folders")
        value, _ = winreg.QueryValueEx(key, "Personal")
        return Path(os.path.expandvars(value))
    except OSError:
        return Path.home() / "Documents"


def output_folder(settings):
    override = os.environ.get("IOT_LOGGER_FOLDER")            # used by the tests
    if override:
        return Path(override)
    return Path(settings["folder"]) if settings["folder"] else documents_folder() / APP_FOLDER_NAME


def excel_path(settings):
    """One Excel file per city, for example Documents\\IoT API Data Logger\\Berlin.xlsx"""
    name = re.sub(r'[\\/:*?"<>|]+', "_", settings["city"]["name"]).strip(" .") or "city"
    return output_folder(settings) / f"{name}.xlsx"


def about_lines(city):
    """Text for the 'About' sheet of the Excel file."""
    return [f"City: {city['name']}, {city['country']} "
            f"(latitude {city['latitude']}, longitude {city['longitude']}, time zone {city['timezone']})",
            "Times are local times of the city.",
            "Weather data by Open-Meteo.com, licensed under CC BY 4.0 (https://open-meteo.com).",
            "Made with IoT API Data Logger."]
