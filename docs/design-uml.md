# Design (UML)

Seven views of the same program. Each answers one question.

| # | View | Question |
|---|---|---|
| 1 | Use case | Who does what? |
| 2 | Input → process → output | What goes in and out of each part? |
| 3 | Component | Which parts use which? |
| 4 | Class | What is inside each part? |
| 5 | Sequence | Who talks to whom, in what order? |
| 6 | State + activity | How does logging behave over time? |
| 7 | Deployment | What runs where? |

---

## 1. Use case: who does what

```mermaid
flowchart LR
    U((User))
    API((Open-Meteo<br/>API))
    U --- UC1([Choose city])
    U --- UC2([Start / stop logging])
    U --- UC3([Get past days])
    U --- UC4([Open the Excel file])
    UC1 --- API
    UC2 --- API
    UC3 --- API
```

---

## 2. Input → process → output

```mermaid
flowchart LR
    S[settings.py] -->|city| A[app.py] -->|city| SRC[source.py] -->|rows| A -->|rows| L[logbook.py] -->|.xlsx| X[(Excel file)]
```

| Part | Input | Process | Output |
|---|---|---|---|
| `settings.py` | settings.ini | Read or save the city | City, file path |
| `source.py` | City, dates | HTTP GET, check the answer, JSON → rows | Rows, or an error |
| `logbook.py` | Rows | Skip known times, sort, temporary file → swap | Excel file |
| `app.py` | Clicks, a 1-second timer | Run a check when due; show status and table | The window |
| `main.py` | Double-click | Start the server, open the window, wait | A running app |

---

## 3. Component: which part uses which

```mermaid
flowchart TB
    M[main.py<br/><i>launcher</i>] -->|starts| A[app.py<br/><i>window + control</i>]
    A --> SRC[source.py<br/><i>only API code</i>]
    A --> L[logbook.py<br/><i>Excel</i>]
    A --> S[settings.py<br/><i>city, folder</i>]
    SRC -->|HTTPS| API[(Open-Meteo)]
    L --> X[(Excel file)]
```

`source.py` and `logbook.py` don't know each other, so a new data source means replacing `source.py` only.

---

## 4. Class: what is inside each part

```mermaid
classDiagram
    class source {
        <<module>>
        +find_cities(name) list~City~
        +read_current(city) Row
        +read_days(city, first, last) list~Row~
    }
    class logbook {
        <<module>>
        +read_rows(path) list~Row~
        +add_rows(path, rows) int
    }
    class settings {
        <<module>>
        +load() Settings
        +save(settings)
        +excel_path(settings) Path
    }
    class app {
        <<module>>
        +check_now() int
        +live_status()
    }
    class Row {
        +datetime time
        +float temperature
        +float humidity
        +float wind
    }
    class SourceError {
        +bool retry
    }
    class FileBusy
    app ..> source
    app ..> logbook
    app ..> settings
    source ..> Row : creates
    source ..> SourceError : raises
    logbook ..> FileBusy : raises
```

| Error | Meaning | `retry` |
|---|---|---|
| `SourceError` | No network, server problem | ✅ try again in 15 min |
| `SourceError` | `400`: wrong request | ❌ stop and show why |
| `FileBusy` | Excel has the file open | ✅ row kept, saved next time |

---

## 5. Sequence: who talks to whom

**Live logging**

```mermaid
sequenceDiagram
    actor U as User
    participant A as app.py
    participant S as source.py
    participant API as Open-Meteo
    participant L as logbook.py
    U->>A: Start logging
    loop every 15 minutes
        A->>S: read_current(city)
        S->>API: GET /v1/forecast?current=...
        API-->>S: 200 + JSON
        S-->>A: Row
        A->>L: add_rows(path, [row])
        L-->>A: 1 added (or 0: time already there)
    end
    U->>A: Stop logging
```

**Past days**

```mermaid
sequenceDiagram
    actor U as User
    participant A as app.py
    participant S as source.py
    participant API as Open-Meteo
    participant L as logbook.py
    U->>A: Get past days (from, to)
    A->>S: read_days(city, from, to)
    S->>API: GET /v1/forecast?hourly=...&start_date&end_date
    API-->>S: 200 + parallel lists
    S-->>A: rows (only hours that have passed)
    A->>L: add_rows(path, rows)
    L-->>A: N added
    A-->>U: Received 168 rows, 160 added, 8 already in the file
```

---

## 6. State + activity: logging over time

**State machine:** the status light.

```mermaid
stateDiagram-v2
    state "⚪ Off" as Off
    state "Checking" as Check
    state "🟢 Logging" as Green
    state "🟠 Logging, last check failed" as Amber
    state "🔴 Stopped" as Red
    [*] --> Off
    Off --> Check : Start
    Check --> Green : row saved
    Check --> Amber : no network / file open
    Check --> Red : 400 wrong request
    Green --> Check : 15 min
    Amber --> Check : 15 min
    Green --> Off : Stop
    Amber --> Off : Stop
    Red --> Check : Start
```

**Activity:** one check.

```mermaid
flowchart TD
    A([15 min passed]) --> B[GET current values]
    B --> C{Answer?}
    C -- 400 --> R[🔴 Stop, show reason]
    C -- no network / 5xx --> Y[🟠 Show error, wait 15 min]
    C -- 200 --> D[Row → waiting list]
    D --> E{Excel file free?}
    E -- no --> Y2[🟠 Keep row, wait 15 min]
    E -- yes --> F{Time already in file?}
    F -- yes --> G[🟢 Nothing to add]
    F -- no --> H[🟢 Add row, refresh table]
```

---

## 7. Deployment: what runs where

```mermaid
flowchart LR
    subgraph PC["Your PC (Windows)"]
        M[main.py<br/>launcher] -->|starts| SV[Streamlit server<br/>runs app.py]
        M -->|opens| E[Edge window]
        E <-->|127.0.0.1:8765| SV
        SV --> X[(Excel file)]
        SV --> INI[(settings.ini)]
    end
    subgraph NET[Internet]
        API[(Open-Meteo API)]
    end
    SV -->|HTTPS| API
```

**Processes and threads**

| Process | Job |
|---|---|
| `main.py` | Starts the server, opens the window, stops the server when the window closes |
| Streamlit server | Runs `app.py`: the page and the logging |
| Edge | Shows the page in its own window (no Edge: the default browser shows it in a normal tab) |

| Question | Answer |
|---|---|
| Why 3 processes? | Streamlit makes a web page → it needs a browser to show it → `main.py` ties both into one app. |
| Any threads of our own? | No. One check every 15 min takes < 1 s; a 1-second timer in `app.py` is enough. |
| Port 8765? | The address of the server inside this PC. If it is taken, the next free one (up to 8784). |
| When does logging run? | While the window is open. |

---

## Feature → part

Features as listed in the [README](../README.md#what-it-does).

| Feature | Part |
|---|---|
| Own window | `main.py` |
| City search, Start/Stop | `app.py`, `settings.py`, `source.find_cities` |
| Live logging every 15 min | `app.py` (timer), `source.read_current` |
| Past days | `source.read_days` |
| No repeated times, safe file | `logbook.add_rows` |
| Fair use, network errors, credit | `app.py` (15 min), `SourceError`, About sheet in Excel |