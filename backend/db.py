
import sqlite3
from pathlib import Path


# Define database path
ROOT = Path(__file__).resolve().parents[1]

DB = ROOT / "database" / "game_market.db"


# Database connection
def get_db():

    conn = sqlite3.connect(DB)

    conn.row_factory = sqlite3.Row # cho phép get dữ liệu theo tên cột

    conn.execute("PRAGMA foreign_keys = ON")

    return conn
