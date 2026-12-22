import sqlite3
from pathlib import Path
DB_PATH = Path(__file__).resolve().parent.parent / "fleetcare.db"

def get_connection():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys=ON")
    return conn

def init_db():
    with get_connection() as c:
        c.executescript("""
        CREATE TABLE IF NOT EXISTS users(
          id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT UNIQUE NOT NULL,
          email TEXT, password_hash TEXT NOT NULL, created_at TEXT DEFAULT CURRENT_TIMESTAMP);
        CREATE TABLE IF NOT EXISTS vehicles(
          id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL,
          vehicle_id TEXT NOT NULL, registration_no TEXT NOT NULL, model TEXT NOT NULL,
          vehicle_type TEXT, fuel_type TEXT, year INTEGER, odometer_km REAL DEFAULT 0,
          last_service_date TEXT, created_at TEXT DEFAULT CURRENT_TIMESTAMP,
          UNIQUE(user_id, vehicle_id), UNIQUE(user_id, registration_no),
          FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE);
        CREATE TABLE IF NOT EXISTS readings(
          id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL, vehicle_id TEXT NOT NULL,
          timestamp TEXT NOT NULL, engine_temp REAL, battery_voltage REAL, speed REAL,
          rpm REAL, oil_pressure REAL, mileage REAL, engine_hours REAL,
          engine_health REAL, thermal_health REAL, duty_health REAL, overall_health REAL,
          risk_tier TEXT, issues TEXT, recommendation TEXT,
          FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE);
        CREATE TABLE IF NOT EXISTS maintenance(
          id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL, vehicle_id TEXT NOT NULL,
          service_date TEXT NOT NULL, maintenance_type TEXT NOT NULL, description TEXT,
          cost REAL DEFAULT 0, next_service_date TEXT, status TEXT DEFAULT 'Completed',
          FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE);
        CREATE TABLE IF NOT EXISTS alerts(
          id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL, vehicle_id TEXT NOT NULL,
          created_at TEXT DEFAULT CURRENT_TIMESTAMP, severity TEXT NOT NULL, message TEXT NOT NULL,
          status TEXT DEFAULT 'Pending',
          FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE);
        """)
