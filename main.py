"""
Starts IoT API Data Logger in its own window.

    start the program -> start the app server in the background -> open an Edge app window
    close the window  -> the app server stops too

The app server (Streamlit) makes the page; the Edge window shows it, without address bar.
No Edge on this PC: the page opens in the default browser, and a message box stops the app.
They talk inside this PC only (127.0.0.1), on the first free port from 8765 to 8784.
"""

import os
import socket
import subprocess
import sys
import time
import urllib.request
import webbrowser
from pathlib import Path

HERE = Path(__file__).resolve().parent
PORTS = range(8765, 8785)
BASE_PATH = "iot-logger"                  # our address: http://127.0.0.1:<port>/iot-logger/
WINDOW_TITLE = "IoT API Data Logger"      # the page title set in app.py
EDGE_PROFILE = Path(os.environ.get("LOCALAPPDATA", HERE)) / "IoT API Data Logger" / "edge-profile"


def url(port):
    return f"http://127.0.0.1:{port}/{BASE_PATH}/"


def is_ours(port):
    """True only if OUR app answers on this port (another program may use the same port)."""
    try:
        with urllib.request.urlopen(f"{url(port)}_stcore/health", timeout=1) as answer:
            return answer.read().strip() == b"ok"
    except Exception:
        return False


def is_free(port):
    with socket.socket() as s:
        try:
            s.bind(("127.0.0.1", port))
            return True
        except OSError:
            return False


def find_edge():
    for base in (os.environ.get("ProgramFiles(x86)"), os.environ.get("ProgramFiles"),
                 os.environ.get("LOCALAPPDATA")):
        if base:
            path = Path(base) / "Microsoft" / "Edge" / "Application" / "msedge.exe"
            if path.exists():
                return path
    return None


def app_window_open():
    """True while a window titled exactly like the app is visible."""
    import ctypes
    from ctypes import wintypes
    user32 = ctypes.windll.user32
    found = []

    def check(hwnd, _):
        if user32.IsWindowVisible(hwnd):
            length = user32.GetWindowTextLengthW(hwnd)
            title = ctypes.create_unicode_buffer(length + 1)
            user32.GetWindowTextW(hwnd, title, length + 1)
            if title.value == WINDOW_TITLE:
                found.append(hwnd)
        return True

    user32.EnumWindows(ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)(check), 0)
    return bool(found)


def message(text):
    import ctypes
    ctypes.windll.user32.MessageBoxW(None, text, WINDOW_TITLE, 0x10)


def main():
    port = next((p for p in PORTS if is_free(p)), None)
    if port is None:
        message(f"No free port between {PORTS.start} and {PORTS.stop - 1}.")
        return

    log = open(HERE / "app.log", "a", encoding="utf-8")
    log.write(f"\n===== started {time.strftime('%Y-%m-%d %H:%M:%S')} on port {port} =====\n")
    log.flush()
    server = subprocess.Popen(
        [sys.executable, "-m", "streamlit", "run", str(HERE / "app.py"),
         f"--server.port={port}", f"--server.baseUrlPath={BASE_PATH}"],
        cwd=HERE, stdout=log, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL,
        creationflags=subprocess.CREATE_NO_WINDOW)
    try:
        for _ in range(120):                                  # wait up to 60 s for the server
            if is_ours(port) or server.poll() is not None:
                break
            time.sleep(0.5)
        if not is_ours(port):
            message(f"The program could not start. Details are in:\n{HERE / 'app.log'}")
            return

        edge = find_edge()
        if edge is None:                                      # no Edge: normal browser tab
            webbrowser.open(url(port))
            message("The logger is open in your browser.\nClick OK to stop it.")
            return
        window = subprocess.Popen([str(edge), f"--app={url(port)}", f"--user-data-dir={EDGE_PROFILE}",
                                   "--window-size=1300,900", "--no-first-run", "--no-default-browser-check"])
        for _ in range(60):                                   # wait up to 30 s for the window
            if app_window_open():
                break
            time.sleep(0.5)
        if app_window_open():
            while app_window_open():                          # wait until the user closes it
                time.sleep(1)
        else:
            window.wait()
    finally:
        server.terminate()                                    # window closed: stop the server


if __name__ == "__main__":
    main()
