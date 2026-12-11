#!/usr/bin/env python3
"""Restore clean SQLite DB from seed.sqlite3 using SQLite's online backup API."""

from __future__ import annotations

import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / ".wb_cache" / "system_data"
SEED_FILE = DATA_DIR / "seed.sqlite3"
DB_FILE = DATA_DIR / "db.sqlite3"


def restore() -> None:
    if not SEED_FILE.is_file():
        raise SystemExit(
            f"Missing seed snapshot: {SEED_FILE}. Run tools/system_v2/seed.py first."
        )
    with sqlite3.connect(SEED_FILE) as src, sqlite3.connect(DB_FILE) as dst:
        src.backup(dst)
    print(f"Restored {DB_FILE} from {SEED_FILE}")


if __name__ == "__main__":
    restore()
