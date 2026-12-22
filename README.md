# Vietnam Game Market 2026 – Mini Starter (SQLite)

## Data provenance and limitation
The included data is a **50-row mini subset of the first 50 ranked observations** in Kaggle's *Video Game Sales* dataset (Gregory Smith; VGChartz scrape). It is real historical video-game sales data, but it is **not Vietnam-only data and not 2026 data**. The sales fields represent millions of copies, not money/revenue.

Kaggle dataset: https://www.kaggle.com/datasets/gregorut/videogamesales
CSV mirror used to verify the source rows: https://github.com/CodingwithO/VideoGameSales/blob/master/vgsales.csv

The source contains 16,598 observations with title, platform, release year, genre, publisher and regional/global sales. This project keeps the first 50 ranks for a small learning database.

## Files
- `data/publishers.csv`: publisher dimension
- `data/platforms.csv`: platform dimension
- `data/games.csv`: game/platform records
- `data/sales.csv`: regional and global sales
- `database/schema.sql`: SQLite schema and example queries
- `scripts/import_data.py`: imports CSV files into SQLite
- `database/game_market.db`: ready-made database

## Relationships
- publishers 1 -> many games
- platforms 1 -> many games
- games 1 -> 1 sales record

## Run on Windows / VS Code
1. Extract the ZIP and open the folder in VS Code.
2. Open Terminal > New Terminal.
3. Optional virtual environment:
   `python -m venv .venv`
   `.venv\Scripts\activate`
4. Import the CSVs:
   `python scripts/import_data.py`
5. SQLite database will be at `database/game_market.db`.

This starter uses only Python's standard library; no pip install is required.

## Check the database
Use the VS Code SQLite extension or DB Browser for SQLite. Example Python:

    import sqlite3
    conn = sqlite3.connect("database/game_market.db")
    result = conn.execute(
        "SELECT g.game_name, p.platform_name, s.global_sales_m "
        "FROM games g JOIN platforms p USING(platform_id) "
        "JOIN sales s USING(game_id) "
        "ORDER BY s.global_sales_m DESC LIMIT 10"
    ).fetchall()
    print(result)
    conn.close()

## Suggested next step
Once this database works, build a FastAPI server with endpoints `/api/games`, `/api/summary`, `/api/sales/by-genre`, and `/api/sales/by-platform`; then build a JavaScript client with Chart.js.

Do not create monthly 2026 time-series metrics from this source: it has no monthly observation field. For a genuine Vietnam 2026 market dashboard, a Vietnam-specific dataset/report with a defined measurement period and source will be needed.
