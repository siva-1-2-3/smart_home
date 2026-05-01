# db.py
import sqlite3
from datetime import datetime

DB_PATH = "smart_home.db"

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""
    CREATE TABLE IF NOT EXISTS logs (
        id INTEGER PRIMARY KEY,
        ts TEXT,
        room TEXT,
        occupancy TEXT,
        temperature TEXT,
        light TEXT,
        time_period TEXT,
        actions TEXT,
        predicted_energy REAL
    )
    """)
    conn.commit()
    conn.close()

def insert_log(room, occupancy, temperature, light, time_period, actions, predicted_energy):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    ts = datetime.utcnow().isoformat()
    c.execute("INSERT INTO logs (ts,room,occupancy,temperature,light,time_period,actions,predicted_energy) VALUES (?,?,?,?,?,?,?,?)",
              (ts, room, occupancy, temperature, light, time_period, str(actions), predicted_energy))
    conn.commit()
    conn.close()

def fetch_latest(n=50):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT ts,room,occupancy,temperature,light,time_period,actions,predicted_energy FROM logs ORDER BY id DESC LIMIT ?", (n,))
    rows = c.fetchall()
    conn.close()
    return rows

# init DB on import
init_db()
