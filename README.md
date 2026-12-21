# IoT API Data Logger

**A Windows-based API client for IoT data collection and local data logging.**

Websites *show* IoT data. To *analyse* it, you need it in files. This app gets the data through an API and logs it to Excel, automatically.

<!-- Screenshot: save it as docs/screenshot.png, then remove these comment marks.
![IoT API Data Logger](docs/screenshot.png)
-->

**Contents:** [Why](#why) · [What it does](#what-it-does) · [How it works](#how-it-works) · [Project files](#project-files) · [Quick start](#quick-start-windows) · [Roadmap](#roadmap)

---

## Why

IoT devices send data to a server, and a website shows it. This app gets the **same data through the same API**, but keeps it for analysis.

> **Where the idea comes from:** at work, our IoT devices send data to a server, and to analyse it we had to download it from the website, one variable of one device at a time. I built a local app that reads it through the server's API instead, automatically and in real time, without changing the server: backend changes are best reserved for mature, long-term features. ([More](docs/project-definition.md#1-the-idea))

```mermaid
flowchart LR
    D[IoT device<br/>measures] -->|sends data| B[Backend server]
    B <--> DB[(Database)]
    B --- API{{API}}
    API <--> F[Frontend<br/>website for customers]
    API <--> W[<b>IoT API Data Logger</b><br/>logs to Excel]
```

| Component | Role |
|---|---|
| IoT device | Measures and sends |
| Backend | Receives, processes, answers requests |
| Database | Stores the measurements |
| API | The backend's interface for other software |
| Frontend | Shows data to customers |
| **This app** | Gets the same data, logs it for analysis |

> Nobody reads the database directly: the frontend and this app both ask the backend through the API.

**Used in:** ❄ cold storage (temperature limits) · 🌱 greenhouses (irrigation) · ⚙ machines (failure warnings) · ⚡ energy (peaks, costs) · 💧 water (quality) · 🌦 weather (trends)

---

## What it does

```mermaid
flowchart LR
    I["<b>Input</b><br/>city<br/>Start / Stop<br/>past days"] --> P["<b>Process</b><br/>1. acquire: GET from the API<br/>2. process: JSON → values<br/>3. log: new row in Excel"] --> O["<b>Output</b><br/>Excel file<br/>one row per reading"]
```

| Feature | Why |
|---|---|
| 🪟 Own window on Windows | Used like any desktop program |
| 🌍 Search any city | Simple to use |
| ▶ Live logging: every 15 min, one new row (while the window is open) | The API updates every 15 min |
| ⬇ Past days, up to 92 days back | History for analysis |
| 📄 One Excel file per city, sorted, no repeated times | Trustworthy data |
| 🛡 Never half-written; waits if the file is open in Excel | No lost or broken data |
| 🤝 4 requests per hour; keeps going after network errors | Fair use of a free API |

**Data logger, not data acquisition:** acquisition is only the reading step (often fast hardware). A logger reads at a fixed interval and **keeps every value**, unattended.

---

## How it works

One live check, every 15 minutes:

| API answer (JSON) | → | Excel row |
|---|---|---|
| `"time": "2026-12-18T21:15", "temperature_2m": 3.3, "relative_humidity_2m": 86, "wind_speed_10m": 8.2` | → | `2026-12-18 21:15 · 3.3 °C · 86 % · 8.2 km/h` |

---

## Project files

Click a name to open it.

```
iot-api-data-logger/
├── start.bat            ← double-click to start
├── main.py              launcher: starts the app and opens its window
├── app.py               the window: buttons, status, table
├── source.py            talks to the API
├── logbook.py           writes the Excel file
├── settings.py          remembers the city and the folder
├── docs/                the documents (read 1 → 2 → 3)
├── tests/               automatic tests
└── requirements.txt, pytest.ini, .streamlit/, .gitignore, LICENSE
```

### Documents: read in this order

| # | Document | What you find inside |
|---|---|---|
| 1 | [Project definition](docs/project-definition.md) | The idea, the IoT big picture, what to call it, real-world uses, requirements R1–R6, version 2 |
| 2 | [Data source and API](docs/data-source-and-api.md) | How to find an API, how to get its list of functions, all 13 Open-Meteo APIs, how to test it by hand |
| 3 | [Design (UML)](docs/design-uml.md) | Use case, input → process → output per file, class, sequence, states, deployment |

### Code

| File | What it is | Input → Output |
|---|---|---|
| [start.bat](start.bat) | Double-click to start the app | – → runs `main.py` |
| [main.py](main.py) | Launcher: starts the app on this PC, opens it in its own Edge window (no Edge: your default browser), stops it when the window closes | – → window |
| [app.py](app.py) | The window: city search, Start / Stop, past days, status light, newest rows | clicks → calls the other files |
| [source.py](source.py) | The **only** file that talks to the API (replaced in version 2) | city → values (time, temperature, humidity, wind) |
| [logbook.py](logbook.py) | Adds rows to the Excel file safely: no repeated times, never half-written | values → Excel file |
| [settings.py](settings.py) | Remembers the chosen city and where the Excel files go | `settings.ini` → city, folder |

### Tests

| File | What it checks |
|---|---|
| [tests/test_source.py](tests/test_source.py) | API answer → rows, city search, and what happens on a bad request, a server problem or no connection (fake answers, no internet needed) |
| [tests/test_logbook.py](tests/test_logbook.py) | Excel rows are saved, sorted and never repeated; a file open in Excel is left unchanged |
| [tests/test_settings.py](tests/test_settings.py) | A missing, empty or broken `settings.ini` gives the default city; a saved city comes back |
| [tests/test_app.py](tests/test_app.py) | The window opens, Start logging works, Get past days writes the Excel file |

### Other files

| File | What it is |
|---|---|
| [requirements.txt](requirements.txt) | The Python packages to install |
| [pytest.ini](pytest.ini) | Settings for the tests |
| [.streamlit/config.toml](.streamlit/config.toml) | Settings for the window's local server (only this PC can open it) |
| [.gitignore](.gitignore) | Files Git must never publish |
| [LICENSE](LICENSE) | MIT licence for the code |

**Made while running, never published:** `settings.ini` (your city) and `app.log` (the launcher's log), both blocked by `.gitignore`, and your Excel files, which are saved outside the project in `Documents\IoT API Data Logger\`.

---

## Quick start (Windows)

Needs [Python](https://www.python.org/downloads/) 3.10 or newer (tested with 3.12). Microsoft Edge, already on Windows 10 and 11, gives the app its own window; without Edge, the app opens in your default browser.

```bash
git clone https://github.com/Khatereh-a/iot-api-data-logger.git
cd iot-api-data-logger
pip install -r requirements.txt
```

Double-click **`start.bat`**. Close the window to stop. Tests: `pytest`

---

## Roadmap

```mermaid
flowchart LR
    V1["<b>v1</b><br/>Open-Meteo API"] --> V2["<b>v2</b><br/>my ESP32 + my server"] --> V3["<b>v3</b><br/>installer, charts"]
```

In v2 only `source.py` changes: it is the only file that talks to the API.

---

Weather data by [Open-Meteo.com](https://open-meteo.com) ([CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)), free for non-commercial use. Code: [MIT licence](LICENSE).
