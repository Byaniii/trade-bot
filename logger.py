"""
logger.py — Persist trading signals to a CSV log file.

Appends each signal as a row. Creates the file with headers if it doesn't exist.
"""

import csv
import os
from pathlib import Path

import config
from signal import Signal


def log_signal(signal: Signal, log_dir: str | None = None, log_file: str | None = None) -> str:
    """
    Append a signal to the CSV log file.

    Parameters
    ----------
    signal : Signal
        The trading signal to log.
    log_dir : str, optional
        Directory for log output. Defaults to config.LOG_DIR.
    log_file : str, optional
        Log filename. Defaults to config.LOG_FILE.

    Returns
    -------
    str
        Absolute path to the log file.
    """
    log_dir = log_dir or config.LOG_DIR
    log_file = log_file or config.LOG_FILE

    Path(log_dir).mkdir(parents=True, exist_ok=True)
    filepath = os.path.join(log_dir, log_file)

    # Determine if we need to write headers
    write_header = not os.path.exists(filepath)

    row = signal.to_dict()

    with open(filepath, "a", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=row.keys())
        if write_header:
            writer.writeheader()
        writer.writerow(row)

    return os.path.abspath(filepath)
