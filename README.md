# IoT API Data Logger

**A Windows-based API client for IoT data collection and local data logging.**

Websites *show* IoT data. To *analyse* it, you need it in files. This app gets the data through an API and logs it to Excel, automatically.

<!-- Screenshot: save it as docs/screenshot.png, then remove these comment marks.
![IoT API Data Logger](docs/screenshot.png)
-->

---

## Why

IoT devices send data to a server, and a website shows it. This app gets the **same data through the same API**, but keeps it for analysis.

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

| Document | Inside |
|---|---|
| 1. [Project definition](docs/project-definition.md) | The idea · IoT big picture · requirements R1–R6 · version 2 |
| 2. [Data source and API](docs/data-source-and-api.md) | How to find an API · how to get its list of functions · all 13 Open-Meteo APIs · how to test it by hand |
| 3. [Design (UML)](docs/design-uml.md) | Use case · files · class · sequence · states · deployment |

---

## Quick start (Windows)

Needs [Python 3.12](https://www.python.org/downloads/) and Microsoft Edge.

```bash
git clone https://github.com/<your-account>/iot-api-data-logger.git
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
