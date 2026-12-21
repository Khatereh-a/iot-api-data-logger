# IoT API Data Logger

*A Windows application that collects measurements through an API and logs them automatically to Excel.*


## 1. The idea

In many IoT projects, embedded devices send their measurements to a server, and customers see the data on a website. The **backend** on the server does the work and keeps the data in a **database**. The **frontend** (the website) gets the data from the backend through an **API** and displays it.

Sometimes we need the data to **analyse** it, not just to look at it. One way is a small application on our own computer that gets the data through the same API, just like the frontend does, but runs **locally on Windows** instead of being a public website. It collects the data and saves it to Excel, where we can analyse it.

I defined this project to learn how an API works and how to get data through one. The application reads temperature from a public weather API that we are allowed to use, saves it to an Excel file, and keeps updating the file automatically.

## 2. A typical IoT web application

```mermaid
flowchart LR
    D[Embedded device / sensor<br/>measures temperature] -->|sends data| B[Backend server]
    B <--> DB[(Database)]
    B --- API{{API}}
    API <--> F[Frontend<br/>website for customers]
    API <--> W[My Windows application<br/>collects data, exports to Excel]
```

| Component | What it does |
|---|---|
| Embedded device | Measures physical values such as temperature, humidity, pressure or vibration, and sends them to the server. |
| Backend | Runs on the server. Receives and processes data, answers requests and works with the database. |
| Database | Stores the measurements, device information and timestamps. |
| API | The defined interface through which other software talks to the backend. It is part of the backend, not a separate server. |
| Frontend | The website or mobile app for users. It asks the backend for data through the API and displays it. |
| My Windows application | Asks the backend for data through the same API, and logs it to Excel for analysis. |

Two points that are easy to get wrong:
- The frontend never talks to the database directly. It talks to the backend through the API, and the backend reads the database.
- My application does the same. It doesn't need to know how the backend stores data or how the website shows it. It only needs the API's documentation and its answer format.

## 3. What to call it

| Term | Meaning |
|---|---|
| API client | Software that communicates with an API |
| Desktop application | Software installed and run on Windows |
| Data logger | Software that collects and records data over time |
| Data acquisition | Collecting measurements from devices or other sources |

This project is a **Windows-based IoT API data logger**.

## 4. What the application does

1. **Data acquisition:** send HTTP requests to a public API and receive temperature measurements.
2. **Data processing:** read the answer, take out the fields we need (time, temperature, humidity, wind) and put them in order.
3. **Data logging:** add the measurements to an Excel file automatically, at a fixed interval.

## 5. Where this is used in real IoT projects

The same pattern (get data through an API, keep it locally, analyse it) appears in many fields:

| Field | Measured | Typical analysis |
|---|---|---|
| Cold storage of food and medicine | Temperature, humidity | Daily min, max and average; how often the allowed range was exceeded |
| Greenhouses | Air temperature, humidity, soil moisture, light | Daily trends; when irrigation is needed |
| Industrial machines | Motor temperature, vibration, current | Rising trends that warn of failures (predictive maintenance) |
| Energy | Voltage, current, power, kWh | Daily and monthly use, peak times, costs |
| Water | Temperature, pH, flow | Quality changes, daily consumption |
| Weather stations | Temperature, humidity, wind | Hourly and daily trends, comparing places |

## 6. How it works

1. The application starts and reads its settings (city, interval, Excel file).
2. It sends an HTTP **GET** request to the API.
3. The API answers with data in **JSON** format.
4. The application reads the answer and takes out time, temperature, humidity and wind.
5. It adds a new row to the Excel file.
6. It repeats automatically every 15 minutes, while logging is switched on and the window is open.

Example. The API answers (a real answer from Open-Meteo, shortened):

```json
"current": {"time": "2026-12-18T21:15", "temperature_2m": 3.3,
            "relative_humidity_2m": 86, "wind_speed_10m": 8.2}
```

The application adds one row to Excel:

| Time | Temperature (°C) | Humidity (%) | Wind (km/h) |
|---|---|---|---|
| 2026-12-18 21:00 | 3.4 | 85 | 8.0 |
| **2026-12-18 21:15** | **3.3** | **86** | **8.2** |

## 7. Version 1: what it must do

Data source: **Open-Meteo**, a public weather API. It is free for non-commercial use, needs no account, and asks only that the data source is credited.

**"Credited" means:** whoever uses the data must say where it comes from. The licence is CC BY 4.0 ("BY" = name the author). In practice it's one line, "Weather data by Open-Meteo.com", with a link. The application shows this line at the bottom of its window and writes it on the **About** sheet of every Excel file, so the credit stays with the data when you share the file.

| No. | Requirement | Why |
|---|---|---|
| R1 | The application installs on Windows and opens in its own window. | It is used like any desktop program. |
| R2 | The user searches for and chooses the city, and starts or stops logging with one button. | Simple to use. |
| R3 | While logging, every 15 minutes it gets the current temperature, humidity and wind, and adds one row to the Excel file. | Automatic logging. The service updates its values every 15 minutes. |
| R4 | It can also get past days (up to 92 days back) into the same file. | Analysis needs history, not only new values. |
| R5 | The same time is never added twice, the Excel file is never left broken, and if the file is open in Excel, the row is saved as soon as the file is free. | The data must be trustworthy. |
| R6 | It sends few requests, keeps working after a network error, and credits Open-Meteo. | Fair use of a free service. |

## 8. Version 2

The data source becomes **my own ESP32 sensor and my own server**, the complete chain from section 2. The Windows application stays the same; only the part that talks to the API (the file `source.py`) changes.

---

Next: [Data source and API](data-source-and-api.md) · then [Design (UML)](design-uml.md) · back to the [README](../README.md)
