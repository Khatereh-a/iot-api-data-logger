"""logbook.py: the Excel file. Everything is written to a temporary test folder."""
import datetime as dt

import pytest

import logbook


def row(hour, temperature=5.0):
    return {"time": dt.datetime(2026, 12, 18, hour), "temperature": temperature, "humidity": 80, "wind": 10.0}


def test_rows_are_saved_and_read_back(tmp_path):
    path = tmp_path / "Berlin.xlsx"
    assert logbook.add_rows(path, [row(1), row(2)], about=["City: Berlin"]) == 2
    assert logbook.read_rows(path) == [row(1), row(2)]


def test_the_same_time_is_never_added_twice(tmp_path):
    path = tmp_path / "Berlin.xlsx"
    logbook.add_rows(path, [row(1)])
    assert logbook.add_rows(path, [row(1, temperature=99.0), row(1)]) == 0
    assert logbook.read_rows(path) == [row(1)]


def test_rows_stay_in_time_order(tmp_path):
    path = tmp_path / "Berlin.xlsx"
    logbook.add_rows(path, [row(5)])
    logbook.add_rows(path, [row(3), row(4)])                 # older rows arrive later (past days)
    assert [r["time"].hour for r in logbook.read_rows(path)] == [3, 4, 5]


def test_open_file_is_left_unchanged_and_reported(tmp_path, monkeypatch):
    path = tmp_path / "Berlin.xlsx"
    logbook.add_rows(path, [row(1)])

    def excel_has_it_open(src, dst):
        raise PermissionError("in use")
    monkeypatch.setattr(logbook.os, "replace", excel_has_it_open)

    with pytest.raises(logbook.FileBusy):
        logbook.add_rows(path, [row(2)])
    assert logbook.read_rows(path) == [row(1)]               # old file untouched
    assert not list(tmp_path.glob("~tmp_*"))                  # no temporary file left behind


def test_missing_file_reads_as_empty(tmp_path):
    assert logbook.read_rows(tmp_path / "none.xlsx") == []
