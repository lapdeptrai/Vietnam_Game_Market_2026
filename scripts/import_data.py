import csv
import sqlite3
from pathlib import Path
import pandas as pd

from clean_data import clean_data


ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "database" / "game_market.db"


# connect database
def connect_db():
    conn = sqlite3.connect(DB)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

#validate data
def validate_data(df):
    required_cols = [
        "game_name",
        "release_year",
        "genre",
        "platform_name",
        "publisher_name",
        "na_sales_m",
        "eu_sales_m",
        "jp_sales_m",
        "other_sales_m",
        "global_sales_m"
    ]
    missing_cols = [
        col for col in required_cols
        if col not in df.columns
    ]
    if missing_cols:
        raise ValueError(f"Missing columns:{missing_cols}")
    
    # these columns cannot be NUll
    not_null_cols = [
        "game_name",
        "platform_name",
        "publisher_name",
        "na_sales_m",
        "eu_sales_m",
        "jp_sales_m",
        "other_sales_m",
        "global_sales_m"
    ]
    for col in not_null_cols:
        if df[col].isna().any():
            raise ValueError(f"columns {col} contains null values!")
    print("Data validation passed!")

# convert python values for sqlite

def db_value(value):
    if pd.isna(value):
        return None
    # convert numpy scalar to native python type
    if hasattr(value,"item"):
        value = value.item()
    return value

# clear old data
def clear_old_data(conn):
    tables = [
        "game_sales",
        "games",
        "platforms",
        "publishers"
    ]
    
    for table in tables:
        conn.execute(f"DELETE FROM {table}")
        print(f"Cleared data on table: {table}")

# insert publisher

def insert_publishers(conn,df):
    publishers = (
        df["publisher_name"].drop_duplicates().tolist()
    )
    
    sql = """
        INSERT INTO publishers (publisher_name) VALUES (?)
    """
    records = [
        (db_value(name),) for name in publishers
    ]
    
    conn.executemany(sql,records)
    
    rows = conn.execute("""
                        SELECT publisher_id,publisher_name FROM publishers
                        """).fetchall()
    publisher_map = {
        name: publisher_id
        for publisher_id,name in rows
    }
    print(f"inserted publisher: {len(rows)}")
    return publisher_map

# insert platform

def insert_platforms(conn,df):
    platforms = (
        df["platform_name"].drop_duplicates().tolist()
    )
    
    sql = """
        INSERT INTO platforms (platform_name) VALUES (?)
    """
    records = [
        (db_value(name),)
        for name in platforms
    ]
    
    conn.executemany(sql,records)
    rows = conn.execute("""
                            SELECT platform_id,platform_name FROM platforms
                        """).fetchall()
    platform_map = {
        name: platform_id
        for platform_id,name in rows
    }
    
    print(f"inserted platforms: {len(rows)}")
    return platform_map

#insert games
def insert_games(conn,df,publisher_map):
    game_columns = [
        "game_name",
        "release_year",
        "genre",
        "publisher_name"
    ]
    
    #once game can appear multi platform
    # unique game information
    games = df[game_columns].drop_duplicates(
        subset=[
            "game_name",
            "release_year",
            "publisher_name"
        ]
    )
    
    sql = """
        INSERT INTO games (
            game_name,
            release_year,
            genre,
            publisher_id
        )
        VALUES (?,?,?,?)
    """
    records = []
    for row in games.itertuples(index=False):
        publisher_id = publisher_map[row.publisher_name]
        
        records.append((
            db_value(row.game_name),
            db_value(row.release_year),
            db_value(row.genre),
            publisher_id
        ))
    
    conn.executemany(sql,records)
    rows = conn.execute(
        """
            SELECT
                g.game_id,
                g.game_name,
                g.release_year,
                g.genre,
                p.publisher_name
            FROM games AS g
            JOIN publishers AS p
            ON g.publisher_id = p.publisher_id
        """
    ).fetchall()
    
    game_map = {
        (name, year, publisher): game_id
        for game_id, name, year, genre, publisher in rows
    }
    
    print(f"inserted game: {len(records)}")
    return game_map
    

# insert game sale

def insert_game_sales(conn,df,game_map,platform_map):
    sql = """
        INSERT INTO game_sales (
            game_id,
            platform_id,
            na_sales_m,
            eu_sales_m,
            jp_sales_m,
            other_sales_m,
            global_sales_m
        )
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """
    
    records = []
    for row in df.itertuples(index=False):
        game_key = (
            row.game_name,
            db_value(row.release_year),
            row.publisher_name
        )
        
        game_id = game_map[game_key]
        platform_id = platform_map[row.platform_name]
        
        records.append((
            game_id,
            platform_id,
            db_value(row.na_sales_m),
            db_value(row.eu_sales_m),
            db_value(row.jp_sales_m),
            db_value(row.other_sales_m),
            db_value(row.global_sales_m)
        )) 
    conn.executemany(sql,records)
    print(f"Inserted game sales: {len(records)}")
    

# verify database

def verify_database(conn):
    tables = [
        "publishers",
        "platforms",
        "games",
        "game_sales"
    ]
    print("\n===== DATABASE SUMMARY =====")
    for table in tables:
        count = conn.execute(
            f"SELECT COUNT(*) FROM {table}"
        ).fetchone()[0]
        print(f"{table}: {count} rows")
    
## main pipeline
def main():
    #load clean data
    df = clean_data()
    
    #validate before delete old data
    validate_data(df)
    
    conn = connect_db()
    try:
        #all database changes belong to one transaction
        with conn:
            print("\n===== START IMPORT =====")
            clear_old_data(conn)
            publisher_map = insert_publishers(conn, df)
            platform_map = insert_platforms(conn, df)
            game_map = insert_games(
                conn,
                df,
                publisher_map
            )
            insert_game_sales(
                conn,
                df,
                game_map,
                platform_map
            )
            verify_database(conn)
        print("\n===== IMPORT SUCCESS =====")
    except Exception as e:
        print(f"\nIMPORT FAILED: {e}")
        print("Database transaction rolled back.")
        
        raise
    finally:
        conn.close()

##########################################################3

if __name__ == "__main__":
    
    main()           

