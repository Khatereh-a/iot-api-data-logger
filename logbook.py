"""
The Excel log file.

    INPUT: rows  ->  PROCESS: merge with the rows already in the file, skip times it already has,
                              sort by time, write safely  ->  OUTPUT: one .xlsx file per city

Safe writing: the whole file is written under a temporary name first, then swapped in with one
operation (os.replace). The file is always either the old version or the new one, never half.
"""

import os
from pathlib import Path

from openpyxl import Workbook, load_workbook

HEADERS = ["Time", "Temperature (°C)", "Humidity (%)", "Wind (km/h)"]
KEYS = ["time", "temperature", "humidity", "wind"]
SHEET = "Log"


class FileBusy(Exception):
    """The file is open in another program (usually Excel), so it cannot be replaced right now."""


def read_rows(path):
    """All rows in the file, oldest first. An empty list if the file doesn't exist yet."""
    path = Path(path)
    if not path.exists():
        return []
    workbook = load_workbook(path, read_only=True)
    try:
        sheet = workbook[SHEET] if SHEET in workbook.sheetnames else workbook.active
        return [dict(zip(KEYS, values)) for values in sheet.iter_rows(min_row=2, values_only=True)
                if values and values[0] is not None]
    finally:
        workbook.close()


def add_rows(path, rows, about=()):
    """
    Add rows whose time is not in the file yet. Returns how many were added.
    `about` = lines for the 'About' sheet (city, data source credit).
    Raises FileBusy if the file is open in another program; nothing is lost, try again later.
    """
    path = Path(path)
    existing = read_rows(path)
    known = {row["time"] for row in existing}
    new = []
    for row in rows:
        if row["time"] not in known:          # the same time is never stored twice
            known.add(row["time"])
            new.append(row)
    if not new:
        return 0
    _write(path, sorted(existing + new, key=lambda row: row["time"]), about)
    return len(new)


def _write(path, rows, about):
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = SHEET
    sheet.append(HEADERS)
    for row in rows:
        sheet.append([row[key] for key in KEYS])
    for cell in sheet["A"][1:]:
        cell.number_format = "yyyy-mm-dd hh:mm"
    for column, width in zip("ABCD", (18, 17, 13, 12)):
        sheet.column_dimensions[column].width = width
    sheet.freeze_panes = "A2"
    if about:
        info = workbook.create_sheet("About")
        for line in about:
            info.append([line])
        info.column_dimensions["A"].width = 70

    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_name("~tmp_" + path.name)
    workbook.save(temp)
    try:
        os.replace(temp, path)                 # one step: old file or new file, never half
    except PermissionError:
        temp.unlink(missing_ok=True)
        raise FileBusy(f"{path.name} is open in another program.") from None
