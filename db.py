import sqlite3
from contextlib import closing
from datetime import date
from pathlib import Path

import pandas as pd

BASE_DIR = Path(__file__).parent
CSV_PATH = BASE_DIR / "data" / "christ_campus_pulse_data.csv"
DB_PATH = BASE_DIR / "data" / "unispace.db"
TABLE = "readings"


def get_connection():
    return sqlite3.connect(DB_PATH, check_same_thread=False)


def table_exists(conn):
    row = conn.execute(
        "SELECT name FROM sqlite_master WHERE type = 'table' AND name = ?", (TABLE,)
    ).fetchone()
    return row is not None


def ensure_database():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    csv_data = pd.read_csv(CSV_PATH)
    with closing(get_connection()) as conn:
        needs_seed = True
        if table_exists(conn):
            count = conn.execute(f"SELECT COUNT(*) FROM {TABLE}").fetchone()[0]
            needs_seed = count != len(csv_data)
        if needs_seed:
            csv_data.to_sql(TABLE, conn, if_exists="replace", index=False)
            conn.execute(
                f"CREATE INDEX IF NOT EXISTS idx_{TABLE}_date_location ON {TABLE} (Date, Location)"
            )
            conn.commit()
    return len(csv_data)


def _ensure_readings_table():
    """Rebuild the local database if the SQLite file exists without its readings table."""
    with closing(get_connection()) as conn:
        ready = table_exists(conn)
    if not ready:
        ensure_database()


def get_locations():
    _ensure_readings_table()
    with closing(get_connection()) as conn:
        rows = conn.execute(f"SELECT DISTINCT Location FROM {TABLE} ORDER BY Location").fetchall()
    return [row[0] for row in rows]


def get_date_bounds():
    _ensure_readings_table()
    with closing(get_connection()) as conn:
        low, high = conn.execute(f"SELECT MIN(Date), MAX(Date) FROM {TABLE}").fetchone()
    return date.fromisoformat(low), date.fromisoformat(high)


def fetch_readings(start_date, end_date, locations):
    _ensure_readings_table()
    if not locations:
        return pd.DataFrame()
    placeholders = ",".join("?" for _ in locations)
    query = f"""
        SELECT Date, Time, Day, Location, Crowd_Level, Occupancy, Capacity,
               Waiting_Time_Min, Available_Seats, Data_Type
        FROM {TABLE}
        WHERE Date BETWEEN ? AND ?
          AND Location IN ({placeholders})
        ORDER BY Date, Time, Location
    """
    params = [start_date.isoformat(), end_date.isoformat(), *locations]
    with closing(get_connection()) as conn:
        data = pd.read_sql_query(query, conn, params=params)
    if data.empty:
        return data
    data["Date"] = pd.to_datetime(data["Date"])
    data["Occupancy_Rate"] = (data["Occupancy"] / data["Capacity"] * 100).clip(0, 100)
    data["Time_Slot"] = data["Time"].str.slice(0, 5)
    data["Day_Name"] = data["Date"].dt.day_name()
    return data