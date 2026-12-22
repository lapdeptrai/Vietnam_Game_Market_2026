
import sqlite3
from pathlib import Path


# ==================================
# 1. DEFINE DATABASE PATH
# ==================================

ROOT = Path(__file__).resolve().parents[1]

DB = ROOT / "database" / "game_market.db"


# ==================================
# 2. UPDATE SCHEMA
# ==================================

def update_schema():

    conn = sqlite3.connect(DB)

    try:

        with conn:

            # Create users if it does not exist
            conn.execute("""
                CREATE TABLE IF NOT EXISTS users (

                    user_id INTEGER PRIMARY KEY AUTOINCREMENT,

                    username TEXT NOT NULL UNIQUE,

                    password_hash TEXT NOT NULL,

                    role TEXT NOT NULL DEFAULT 'viewer'
                    CHECK (role IN ('admin', 'viewer'))

                )
            """)

            # Check existing columns
            columns = conn.execute("""
                PRAGMA table_info(users)
            """).fetchall()

            column_names = [
                col["name"]
                for col in columns
            ] if conn.row_factory else [
                col[1] for col in columns
            ]

            # Add role if it does not exist
            if "role" not in column_names:

                conn.execute("""
                    ALTER TABLE users
                    ADD COLUMN role TEXT NOT NULL
                    DEFAULT 'viewer'
                    CHECK (role IN ('admin', 'viewer'))
                """)

                print("Added role column!")

            else:

                print("Role column already exists!")

        print("\nSchema update successful!")

        # Verify structure
        columns = conn.execute("""
            PRAGMA table_info(users)
        """).fetchall()

        print("\nUsers table structure:")

        for col in columns:
            print(col[1], col[2])

    except Exception as e:

        print(f"Update failed: {e}")
        raise

    finally:

        conn.close()


# ==================================
# 3. RUN
# ==================================

if __name__ == "__main__":

    update_schema()
