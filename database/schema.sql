
-- =====================================
-- 1. ENABLE FOREIGN KEYS
-- =====================================

PRAGMA foreign_keys = ON;


-- =====================================
-- 2. DROP OLD TABLES
-- =====================================

DROP TABLE IF EXISTS game_sales;
DROP TABLE IF EXISTS sales;
DROP TABLE IF EXISTS games;
DROP TABLE IF EXISTS platforms;
DROP TABLE IF EXISTS publishers;


-- =====================================
-- 3. CREATE PUBLISHERS
-- =====================================

CREATE TABLE publishers (
    publisher_id INTEGER PRIMARY KEY AUTOINCREMENT,
    publisher_name TEXT NOT NULL UNIQUE
);


-- =====================================
-- 4. CREATE PLATFORMS
-- =====================================

CREATE TABLE platforms (
    platform_id INTEGER PRIMARY KEY AUTOINCREMENT,
    platform_name TEXT NOT NULL UNIQUE
);


-- =====================================
-- 5. CREATE GAMES
-- =====================================

CREATE TABLE games (
    game_id INTEGER PRIMARY KEY AUTOINCREMENT,
    game_name TEXT NOT NULL,
    release_year INTEGER,
    genre TEXT,
    publisher_id INTEGER,

    FOREIGN KEY (publisher_id)
        REFERENCES publishers(publisher_id),

    UNIQUE (
        game_name,
        release_year,
        publisher_id
    )
);


-- =====================================
-- 6. CREATE GAME SALES
-- =====================================

CREATE TABLE game_sales (
    game_id INTEGER NOT NULL,
    platform_id INTEGER NOT NULL,

    na_sales_m REAL NOT NULL DEFAULT 0,
    eu_sales_m REAL NOT NULL DEFAULT 0,
    jp_sales_m REAL NOT NULL DEFAULT 0,
    other_sales_m REAL NOT NULL DEFAULT 0,
    global_sales_m REAL NOT NULL DEFAULT 0,

    PRIMARY KEY (game_id, platform_id),

    FOREIGN KEY (game_id)
        REFERENCES games(game_id),

    FOREIGN KEY (platform_id)
        REFERENCES platforms(platform_id)
);


-- =====================================
-- 7. CREATE INDEXES
-- =====================================

CREATE INDEX idx_games_year
ON games(release_year);

CREATE INDEX idx_games_genre
ON games(genre);

CREATE INDEX idx_games_publisher
ON games(publisher_id);

CREATE INDEX idx_game_sales_platform
ON game_sales(platform_id);
