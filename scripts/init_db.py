
import sqlite3
from pathlib import Path


# 1. Define paths
ROOT = Path(__file__).resolve().parents[1]

DB = ROOT / "database" / "game_market.db"

SCHEMA = ROOT / "database" / "schema.sql"


# 2. Create database and execute schema
def init_db():

    conn = sqlite3.connect(DB)

    try:
        conn.execute("PRAGMA foreign_keys = ON")

        with open(SCHEMA, "r", encoding="utf-8") as f:
            schema_sql = f.read()

        conn.executescript(schema_sql)

        print("Database created successfully!")

        # Check tables
        tables = conn.execute("""
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
              AND name NOT LIKE 'sqlite_%'
        """).fetchall()

        print("\nTables created:")

        for table in tables:
            print("-", table[0])

    finally:
        conn.close()


if __name__ == "__main__":
    init_db()
