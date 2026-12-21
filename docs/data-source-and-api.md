# The data source and its API


This document answers four questions, in order:

1. Why do we need a data source at all?
2. How do we find one? (keywords and a checklist)
3. What does our source, Open-Meteo, offer, and which parts do we use? How do we get the list of its functions?
4. How do we check an API ourselves before writing any code?

---

## Step 1. Why a data source?

**The need** (see the [Project definition](project-definition.md)): a record of temperature, humidity and wind for one city.

We have no weather station. Someone else measures and computes the weather, and offers it. So version 1 needs a **data source**: a service on the internet that gives weather values to programs.

### Website or API?

Many services have both. They look at the same data in two different ways:

| | Website | API |
|---|---|---|
| Made for | People | Programs |
| You get | A page (HTML) with text, pictures and charts | Data only, usually as **JSON** text |
| You use it with | A browser, by clicking | Code, by sending a **request** to an **address (URL)** |
| Example | open-meteo.com: maps, documentation | api.open-meteo.com/v1/forecast?... |

An API works like a protocol to a peripheral: you send a request in a fixed format and get an answer in a fixed format. Our program uses only the API. The website is where we **read the documentation**.

---

## Step 2. How to find a data source

### Keywords

| You are looking for | Search for |
|---|---|
| Any free API on a topic | `free <topic> API`, `<topic> API no key`, `open <topic> data API` |
| Weather in particular | `free weather API`, `historical weather API`, `weather API JSON` |
| Data from public authorities | `open data portal <country or city>`, `national weather service open data` |
| IoT sensor data that others share | `public IoT sensor data API`, `ThingSpeak public channels`, `Sensor.Community API` |
| Lists of public APIs | `public APIs list github` (the "public-apis" list on GitHub sorts hundreds of free APIs by topic) |
| The rules of one service | `<service name> API documentation`, `<service name> rate limit`, `<service name> terms` |

### Checklist: is this source usable?

Answer these before writing code. Any "no" can stop the project.

| Question | Why it matters | Open-Meteo |
|---|---|---|
| Is it free for my use? | A paid source costs money, and some free ones forbid certain uses. | Yes, for **non-commercial** use. |
| Does it need a key or an account? | A key is a secret and must never be in a public repository. | No key. |
| What are the limits? | Too many requests get refused or blocked. | 600 per minute, 5,000 per hour, 10,000 per day, counted per IP address. |
| What must I credit? | Licences often require a credit line. | Data licence CC BY 4.0: credit Open-Meteo (one line with a link; see section 7 of the [Project definition](project-definition.md)). |
| Is the documentation clear? | You build on it. | Yes: every parameter is described, with examples. |
| Does it use HTTPS and JSON? | Standard and easy to read in any language. | Yes. |
| Does it have the data I need? | Variables, time range, time resolution. | Temperature, humidity and wind; hourly; current values every 15 minutes; past days. |

Result: Open-Meteo passes for version 1.

---

## Step 3. What Open-Meteo offers, and what we use

### How to get the list of API functions

The list of functions is in the service's **documentation**, not in the API itself. You find it like this:

```mermaid
flowchart LR
    A["<b>1. Website</b><br/>find 'API', 'Docs'<br/>or 'Developers'"] --> B["<b>2. Docs menu</b><br/>one entry per API<br/>= the list of functions"]
    B --> C["<b>3. One API page</b><br/>endpoint<br/>+ parameter table<br/>+ example URL"]
    C --> D["<b>4. Try the<br/>example URL</b><br/>(step 4)"]
```

| Step | On Open-Meteo |
|---|---|
| 1. Website | [open-meteo.com](https://open-meteo.com) → **API Docs** in the top menu. |
| 2. Docs menu | The menu lists every API: Weather Forecast, Historical Weather, Air Quality and so on. This menu **is** the list of functions. |
| 3. One API page | Near the bottom, the section **API Documentation** gives the endpoint and a table of every parameter. Higher up, you tick the values you want and the page builds a complete example URL for you. |
| 4. Try it | Open that URL in the browser (step 4). |

This is how the table of 13 APIs below was made: by reading the docs menu and opening each API page.

Other APIs sometimes offer more:

| Way | What you get |
|---|---|
| An **OpenAPI / Swagger** page, often at `/docs` or `/openapi.json` | A complete, clickable list of all functions, made by the server itself. |
| Browser **F12 → Network → Fetch/XHR** on the service's own website | The API requests that the website's frontend sends. Use this only for APIs you are allowed to use. |

### How to read API documentation

For every function of an API, look for the same seven things:

| What | Meaning | Example (Open-Meteo forecast) |
|---|---|---|
| Endpoint | The address of the function | `https://api.open-meteo.com/v1/forecast` |
| Method | What kind of request | `GET` (read only) |
| Required parameters | Must always be sent | `latitude`, `longitude` |
| Optional parameters | Choose what you want | `current`, `hourly`, `past_days`, `start_date`, `end_date`, `timezone` |
| Answer format | The shape of the JSON | `current` and `current_units`, or `hourly` and `hourly_units` |
| Errors | What a failure looks like | HTTP 400 and `{"error": true, "reason": "..."}` |
| Limits and terms | How much and for what | See the checklist in step 2 |

### The functions we use

Open-Meteo has several APIs. These three matter to us:

| Function | Endpoint | What it gives | Used in version 1? |
|---|---|---|---|
| Forecast | `api.open-meteo.com/v1/forecast` | Current values (15-minute data), hourly values, forecast up to 16 days ahead, and up to 92 days back (`past_days`, or `start_date` and `end_date`) | **Yes**: for live logging and for past days |
| Historical (archive) | `archive-api.open-meteo.com/v1/archive` | Hourly values back to 1940, about 5 days behind today | No: 92 days back is enough for version 1, and one endpoint is simpler |
| Geocoding | `geocoding-api.open-meteo.com/v1/search` | The latitude, longitude and time zone of a city | **Yes**: for the city search in the window |

**Good to know:** these values come from **weather models**, not from one thermometer. That is fine for logging and learning. In version 2, our own ESP32 sensor gives real measured values.

### All 13 Open-Meteo APIs

Each **try** link is a complete URL (endpoint + parameters), so it opens in the browser. All 13 were tested on 18 Dec 2026 and answered `200` (OK).

| API | Endpoint | What it gives | |
|---|---|---|---|
| Weather Forecast ✅ | `api.open-meteo.com/v1/forecast` | Now (every 15 min), 16 days ahead, 92 days back | [try](https://api.open-meteo.com/v1/forecast?latitude=52.52&longitude=13.41&current=temperature_2m) |
| Geocoding ✅ | `geocoding-api.open-meteo.com/v1/search` | City name → latitude, longitude, time zone | [try](https://geocoding-api.open-meteo.com/v1/search?name=Berlin&count=1) |
| Historical Weather | `archive-api.open-meteo.com/v1/archive` | Since 1940, 5 days behind today | [try](https://archive-api.open-meteo.com/v1/archive?latitude=52.52&longitude=13.41&start_date=2026-01-01&end_date=2026-01-02&hourly=temperature_2m) |
| Historical Forecast | `historical-forecast-api.open-meteo.com/v1/forecast` | Old forecasts as one series | [try](https://historical-forecast-api.open-meteo.com/v1/forecast?latitude=52.52&longitude=13.41&start_date=2026-01-01&end_date=2026-01-02&hourly=temperature_2m) |
| Previous Model Runs | `previous-runs-api.open-meteo.com/v1/forecast` | What was forecast 1–7 days before | [try](https://previous-runs-api.open-meteo.com/v1/forecast?latitude=52.52&longitude=13.41&hourly=temperature_2m_previous_day1&past_days=1&forecast_days=1) |
| Ensemble | `ensemble-api.open-meteo.com/v1/ensemble` | All ensemble members, up to 35 days | [try](https://ensemble-api.open-meteo.com/v1/ensemble?latitude=52.52&longitude=13.41&hourly=temperature_2m&models=icon_seamless&forecast_days=1) |
| Seasonal Forecast | `seasonal-api.open-meteo.com/v1/seasonal` | Up to 7 months ahead | [try](https://seasonal-api.open-meteo.com/v1/seasonal?latitude=52.52&longitude=13.41&daily=temperature_2m_max) |
| Climate Change | `climate-api.open-meteo.com/v1/climate` | Daily projections 1950–2050 | [try](https://climate-api.open-meteo.com/v1/climate?latitude=52.52&longitude=13.41&start_date=2030-01-01&end_date=2030-01-31&models=EC_Earth3P_HR&daily=temperature_2m_max) |
| Marine Weather | `marine-api.open-meteo.com/v1/marine` | Waves, sea temperature, currents | [try](https://marine-api.open-meteo.com/v1/marine?latitude=54.54&longitude=10.23&hourly=wave_height&forecast_days=1) |
| Air Quality | `air-quality-api.open-meteo.com/v1/air-quality` | PM2.5, ozone, AQI, pollen | [try](https://air-quality-api.open-meteo.com/v1/air-quality?latitude=52.52&longitude=13.41&hourly=pm2_5&forecast_days=1) |
| Satellite Radiation | `satellite-api.open-meteo.com/v1/archive` | Solar radiation since 1983 | [try](https://satellite-api.open-meteo.com/v1/archive?latitude=52.52&longitude=13.41&hourly=shortwave_radiation&past_days=1) |
| Elevation | `api.open-meteo.com/v1/elevation` | Ground height | [try](https://api.open-meteo.com/v1/elevation?latitude=52.52&longitude=13.41) |
| Flood | `flood-api.open-meteo.com/v1/flood` | River discharge | [try](https://flood-api.open-meteo.com/v1/flood?latitude=59.91&longitude=10.75&daily=river_discharge) |

---

## Step 4. How to check an API yourself

**Why:** before you write a driver for a new sensor, you first send it a few commands by hand in a serial terminal and look at what comes back. We do the same with an API, and **the browser is our terminal**. The documentation doesn't always say everything. For example, it doesn't show a full "current" answer, and it doesn't say what happens over the limit.

**You need:** only a browser (Edge, Chrome or any other). Each test below is a link: click it and look at the answer.

```mermaid
flowchart LR
    A["<b>4.1</b> First request"] --> B["<b>4.2</b> Change one<br/>thing at a time"] --> C["<b>4.3</b> Send wrong<br/>input on purpose"] --> D["<b>4.4</b> Read the<br/>headers"] --> E["<b>4.5</b> Write down<br/>the findings"]
```

### 4.1 Send the first request

Click this link: **[test 1](https://api.open-meteo.com/v1/forecast?latitude=52.52&longitude=13.41&current=temperature_2m,relative_humidity_2m,wind_speed_10m&timezone=Europe/Berlin)**. The browser sends a GET request, and the API answers with JSON. Tick **Pretty-print** at the top of the page to make it readable. You see something like this (18 December 2026, Berlin):

```json
{
  "latitude": 52.512604, "longitude": 13.419517,
  "timezone": "Europe/Berlin",
  "current_units": {"time": "iso8601", "interval": "seconds",
                    "temperature_2m": "°C", "relative_humidity_2m": "%", "wind_speed_10m": "km/h"},
  "current": {"time": "2026-12-18T21:15", "interval": 900,
              "temperature_2m": 3.3, "relative_humidity_2m": 86, "wind_speed_10m": 8.2}
}
```

| Part of the answer | Meaning |
|---|---|
| `latitude`, `longitude` | The model's grid point nearest to the place we asked for |
| `current_units` | The unit of each value: °C, %, km/h |
| `current.time` | The time of the values, in local time, because we sent `timezone=Europe/Berlin` |
| `current.interval: 900` | 900 seconds = the values change every 15 minutes |
| `temperature_2m` … | The values we want to log |

**The link is built from parts.** A request is the endpoint, then `?`, then the parameters joined with `&`:

```
https://api.open-meteo.com/v1/forecast  ?  latitude=52.52  &  longitude=13.41  &  current=temperature_2m
└────────────── endpoint ─────────────┘     └──────────── parameters (no spaces in the real URL) ──────────┘
```

**Why the endpoint alone "doesn't open":** [`https://api.open-meteo.com/v1/forecast`](https://api.open-meteo.com/v1/forecast) without parameters answers `{"error":true,"reason":"Provide latitude and longitude, or a bounding_box."}`. The link works; the API is telling you that the required parameters are missing.

### 4.2 Change one thing at a time

Change one parameter, click, and compare with the answer before.

| # | Request (what we changed) | Answer | What we learned |
|---|---|---|---|
| 2 | [`hourly=temperature_2m&past_days=1&forecast_days=1`](https://api.open-meteo.com/v1/forecast?latitude=52.52&longitude=13.41&hourly=temperature_2m&past_days=1&forecast_days=1) | 200 | Hourly values for yesterday and today, as two lists (`time` and the values). |
| 3 | [`hourly=temperature_2m&start_date=2026-12-10&end_date=2026-12-10`](https://api.open-meteo.com/v1/forecast?latitude=52.52&longitude=13.41&hourly=temperature_2m&start_date=2026-12-10&end_date=2026-12-10&timezone=Europe/Berlin) | 200 | Exactly one past day: 24 values, from 00:00 to 23:00. |
| 7 | [Geocoding `name=Berlin&count=1`](https://geocoding-api.open-meteo.com/v1/search?name=Berlin&count=1) | 200 | Berlin is at latitude 52.52, longitude 13.41, time zone Europe/Berlin. |

The answer to an hourly request: the values come as **parallel lists**. The same position in each list belongs together:

```json
"hourly": {
  "time":           ["2026-12-10T00:00", "2026-12-10T01:00", "..."],
  "temperature_2m": [7.7,                7.6,                "..."]
}
```

### 4.3 Send wrong input on purpose

**Why:** our program must know what an error looks like so that it can react correctly. These three links are wrong on purpose:

| # | Request (what we changed) | Answer | What we learned |
|---|---|---|---|
| 4 | [`current=tempeture_2m`](https://api.open-meteo.com/v1/forecast?latitude=52.52&longitude=13.41&current=tempeture_2m) (misspelled) | 400 | `{"error": true, "reason": "Invalid value ..."}` |
| 5 | [`past_days=200`](https://api.open-meteo.com/v1/forecast?latitude=52.52&longitude=13.41&hourly=temperature_2m&past_days=200) | 400 | `{"reason": "Past days is invalid. Allowed range 0 to 93. Given 200.", "error": true}` |
| 6 | [`latitude=999`](https://api.open-meteo.com/v1/forecast?latitude=999&longitude=13.41&current=temperature_2m) | 400 | `{"reason": "Latitude must be in range of -90 to 90°. Given: 999.0.", "error": true}` |

Every error has the same shape: status **400** and a `reason` in plain words.

### 4.4 Read the headers

Look at the headers, not only the body. Limits are often reported there, like a status register next to the data register. The page hides them; there are two ways to see them:

- **In Edge or Chrome:** open test 1, press **F12** → **Network** tab → press **F5** to reload → click the `forecast?...` line → **Headers** → *Response headers*.
- **In Python** (status, headers and body):

```python
import requests

url = "https://api.open-meteo.com/v1/forecast"
params = {"latitude": 52.52, "longitude": 13.41,
          "current": "temperature_2m,relative_humidity_2m,wind_speed_10m",
          "timezone": "Europe/Berlin"}
r = requests.get(url, params=params, timeout=30)
print(r.status_code)                            # 200 = OK
print(r.headers.get("X-RateLimit-Remaining"))   # requests left this minute
print(r.json())                                 # the data
```

Headers of every forecast answer:

```
X-RateLimit-Limit: 600        X-RateLimit-Remaining: 599
X-RateLimit-Window: 60        X-RateLimit-Cost: 1
```

### 4.5 Write down the findings

Write the findings down. They are the facts our design is built on (the requirements R1–R6 are in the [Project definition](project-definition.md)):

| Fact | Source | Design decision |
|---|---|---|
| Current values change every 15 minutes (`interval` 900). | Test 1 | Live logging asks every 15 minutes; asking more often gives nothing new (see R3). |
| The same `time` can come back twice: a value with time 21:15 and interval 900 s stays the answer until 21:30. | Test 1 | A row is added only if its time is new (see R5). |
| Past days: the server allows 0 to 93; the documentation says 92. | Test 5, documentation | We use at most 92 (see R4). |
| Hourly data comes as parallel lists. | Tests 2 and 3 | The code joins them into rows: `time[i]` with `value[i]`. |
| Units come in `*_units`: °C, %, km/h. | Test 1 | The Excel column headers name these units. |
| `timezone` sets the local day. | Documentation, test 3 | We ask in the city's time zone, so a "day" is that city's day. |
| A bad request gives 400 and a `reason`. | Tests 4 to 6 | Repeating the same wrong request won't help, so logging stops and the window shows the reason. |
| Limits are reported in `X-RateLimit-*` headers. | Step 4.4 | We use about 4 requests per hour, far below the limit (see R6). |
| What happens over the limit is not documented. | Documentation | We treat any unexpected answer as an error, show it in the window and try again at the next check (see R6). |

Next: [Design (UML)](design-uml.md), which turns these facts into parts of the program.
