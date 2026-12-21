"""
The window of IoT API Data Logger (a Streamlit page, shown in its own window by main.py).

    1. City          -> which place to log (search by name)
    2. Live logging  -> every 15 minutes: ask the API, add one row to the Excel file
    3. Past days     -> hourly values of up to 92 days back, into the same file
    Right side       -> the Excel file: where it is, and its newest rows
"""

import datetime as dt
import os

import pandas as pd
import streamlit as st

import logbook
import settings as cfg
import source

st.set_page_config(page_title="IoT API Data Logger", page_icon="🌡️", layout="wide")

# ----------------------------------------------------------------------
# State kept between clicks
# ----------------------------------------------------------------------
state = st.session_state
if "settings" not in state:
    state.settings = cfg.load()
    state.logging = False          # live logging on/off
    state.next_check = None        # when the next live check is due
    state.last_check = None
    state.last_row = None          # the newest values received
    state.last_error = None
    state.pending = []             # rows received but not saved yet (file was open in Excel)
    state.found = []               # city search results
    state.message = None           # result of "Get past days"

settings = state.settings
city = settings["city"]
path = cfg.excel_path(settings)
about = cfg.about_lines(city)


def stop_logging():
    state.logging = False
    state.next_check = None


def save_pending():
    """Write the waiting rows to Excel. Returns how many new rows were added."""
    if not state.pending:
        return 0
    try:
        added = logbook.add_rows(path, state.pending, about)
        state.pending = []
        return added
    except logbook.FileBusy as error:
        state.last_error = f"{error} Close it; the values are kept and saved at the next check."
        return 0


def check_now():
    """One live check: ask for the current values, then save them."""
    state.last_check = dt.datetime.now()
    state.next_check = state.last_check + dt.timedelta(minutes=cfg.INTERVAL_MINUTES)
    state.last_error = None
    try:
        row = source.read_current(city)
        state.last_row = row
        state.pending.append(row)
    except source.SourceError as error:
        state.last_error = str(error)
        if not error.retry:            # a wrong request: stop and show why
            stop_logging()
    return save_pending()


@st.fragment(run_every=1)
def live_status():
    """Runs every second: starts a check when it is due, and shows the status light."""
    now = dt.datetime.now()
    if state.logging and state.next_check and now >= state.next_check:
        added = check_now()
        if added or not state.logging:
            st.rerun(scope="app")      # redraw the table, or the stopped state

    if state.logging:
        minutes, seconds = divmod(max(0, int((state.next_check - now).total_seconds())), 60)
        if state.last_error:
            st.warning(f"🟠 **Logging.** The last check failed: {state.last_error}  \n"
                       f"Next try in {minutes}:{seconds:02d}.")
        elif state.last_check:
            st.success(f"🟢 **Logging.** Last check {state.last_check:%H:%M:%S}, "
                       f"next in {minutes}:{seconds:02d}.")
        else:
            st.info("🟢 **Logging.** First check starting…")
        if state.last_row:
            r = state.last_row
            st.markdown(f"Newest values ({r['time']:%Y-%m-%d %H:%M}): **{r['temperature']} °C**, "
                        f"**{r['humidity']} %** humidity, **{r['wind']} km/h** wind")
    elif state.last_error:
        st.error(f"🔴 **Stopped.** {state.last_error}")
    else:
        st.info("⚪ Not logging.")


# ----------------------------------------------------------------------
# Page
# ----------------------------------------------------------------------
st.title("🌡️ IoT API Data Logger")
st.caption("A Windows-based API client for IoT data collection and local data logging.")

left, right = st.columns([1, 1.3], gap="large")

with left:
    # 1. City ------------------------------------------------------------
    st.subheader("1. City")
    st.markdown(f"**{city['name']}**, {city['region']}, {city['country']} · time zone {city['timezone']}")
    with st.expander("Change city"):
        with st.form("search"):
            name = st.text_input("City name", placeholder="for example Vienna")
            searched = st.form_submit_button("Search")
        if searched and name.strip():
            try:
                state.found = source.find_cities(name.strip())
                if not state.found:
                    st.warning("No city found with that name.")
            except source.SourceError as error:
                st.error(str(error))
        if state.found:
            labels = [", ".join(p for p in (c["name"], c["region"], c["country"]) if p) for c in state.found]
            pick = st.radio("Choose the place", range(len(labels)), format_func=lambda i: labels[i])
            if st.button("Use this city"):
                settings["city"] = state.found[pick]
                cfg.save(settings)
                state.found, state.pending, state.last_row, state.message = [], [], None, None
                stop_logging()
                st.rerun()

    # 2. Live logging ----------------------------------------------------
    st.subheader("2. Live logging")
    st.write(f"Every {cfg.INTERVAL_MINUTES} minutes the program asks for the current values "
             "and adds one row to the Excel file. It logs while this window is open.")
    if state.logging:
        if st.button("■  Stop logging", width="stretch"):
            stop_logging()
            st.rerun()
    elif st.button("▶  Start logging", type="primary", width="stretch"):
        state.logging = True
        state.last_error = None
        state.next_check = dt.datetime.now()      # first check right away
        st.rerun()
    live_status()

    # 3. Past days -------------------------------------------------------
    st.subheader("3. Past days")
    today = dt.date.today()
    oldest = today - dt.timedelta(days=source.MAX_PAST_DAYS)
    col_from, col_to = st.columns(2)
    first = col_from.date_input("From", today - dt.timedelta(days=7), min_value=oldest, max_value=today)
    last = col_to.date_input("To", today, min_value=oldest, max_value=today)
    if st.button("⬇  Get past days", width="stretch"):
        if first > last:
            state.message = ("error", "'From' must not be after 'To'.")
        else:
            with st.spinner("Asking the weather service…"):
                try:
                    rows = source.read_days(city, first, last)
                    added = logbook.add_rows(path, rows, about)
                    state.message = ("success", f"Received {len(rows)} hourly rows: {added} added, "
                                                f"{len(rows) - added} were already in the file.")
                except source.SourceError as error:
                    state.message = ("error", str(error))
                except logbook.FileBusy as error:
                    state.message = ("error", f"{error} Close it and try again.")
        st.rerun()
    if state.message:
        kind, text = state.message
        getattr(st, kind)(text)

with right:
    # The Excel file -----------------------------------------------------
    st.subheader("Excel file")
    st.code(str(path), language=None)
    try:
        rows = logbook.read_rows(path)
    except Exception as error:                     # e.g. a damaged file
        rows = []
        st.warning(f"The file could not be read: {error}")
    if rows:
        st.caption(f"{len(rows)} rows, from {rows[0]['time']:%Y-%m-%d %H:%M} to "
                   f"{rows[-1]['time']:%Y-%m-%d %H:%M} (newest first below)")
        table = pd.DataFrame(rows[::-1][:500]).rename(columns=dict(zip(logbook.KEYS, logbook.HEADERS)))
        st.dataframe(table, hide_index=True, width="stretch", height=460, column_config={
            "Time": st.column_config.DatetimeColumn(format="YYYY-MM-DD HH:mm")})
    else:
        st.info("No data yet. Start logging, or get past days.")
    if path.parent.exists() and st.button("📂  Open folder"):
        os.startfile(path.parent)

st.divider()
st.caption("Weather data by [Open-Meteo.com](https://open-meteo.com), licensed under CC BY 4.0. "
           "IoT API Data Logger is open source (MIT licence).")
