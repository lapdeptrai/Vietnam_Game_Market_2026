# Vietnam Game Market 2026

A mini web application for exploring and managing video game sales data, built with **Python Flask, SQLite, HTML, CSS, and JavaScript**.

## Project Overview

Vietnam Game Market 2026 is a learning project that demonstrates database design, backend API development, user authentication, and frontend integration.

The application uses a relational SQLite database to manage game information, platforms, publishers, and regional sales data.

**Data limitation:** The current dataset is a small subset of historical video game sales data. It is not Vietnam-specific data and does not represent actual 2026 market statistics. Sales figures represent millions of copies sold, not revenue.

## Features

- User registration and login
- Session-based authentication
- Role-based access control
- Game data dashboard
- Search and filter games
- Top 5 games overview
- REST API integration
- Game data management (CRUD)
- SQLite database integration
- Parameterized SQL queries for safer database operations

## Tech Stack

| Component | Technology |
|---|---|
| Backend | Python, Flask |
| Database | SQLite |
| Frontend | HTML, CSS, JavaScript |
| API | REST API |
| Authentication | Session-based authentication |
| Version Control | Git, GitHub |

## Project Structure

```text
Vietnam_Game_Market_2026/
│
├── backend/
│   ├── app.py
│   ├── auth.py
│   ├── db.py
│   └── games.py
│
├── database/
│   ├── schema.sql
│   └── game_market.db
│
├── data/
│   ├── game_market_raw_combined.csv
│   ├── games.csv
│   ├── platforms.csv
│   ├── publishers.csv
│   └── sales.csv
│
├── frontend/
│   └── index.html
│
├── scripts/
│   ├── clean_data.py
│   ├── import_data.py
│   ├── init_db.py
│   └── update_schema.py
│
├── .gitignore
├── README.md
└── requirements.txt
```

## Database Design

The database contains the following main tables:

- **users** – stores user accounts and roles.
- **games** – stores game information.
- **platforms** – stores gaming platforms.
- **publishers** – stores publisher information.
- **game_sales** – stores regional and global sales for each game-platform combination.

### Relationships

- One publisher can publish multiple games.
- One game can be available on multiple platforms.
- One platform can contain multiple games.
- Each game-platform combination has one sales record.

The `game_sales` table uses a composite primary key consisting of `game_id` and `platform_id`.

## Installation & Setup

### 1. Clone the repository

```bash
git clone https://github.com/lapdeptraI/Vietnam_Game_Market_2026.git
cd Vietnam_Game_Market_2026
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Initialize the database

Follow the database initialization and data import scripts in the `scripts/` directory.

Do not overwrite an existing database unless you intend to recreate its data.

### 5. Run the Flask application

```bash
python backend/app.py
```

Open the local application URL shown in the terminal.

## API Overview

The application provides API endpoints for authentication and game data management.

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/games/` | Retrieve game records |
| POST | `/api/games/` | Add a game-platform record |
| PUT | `/api/games/{game_id}/{platform_id}` | Update regional sales |
| Register | Authentication API | Create an account |
| Login | Authentication API | Authenticate a user |
| Logout | Authentication API | End a user session |

*Refer to the backend source code for the exact authentication endpoint paths and currently supported operations.*

## Security

The project applies basic security practices:

- Parameterized SQL queries to help prevent SQL injection.
- Input validation for API requests.
- Authentication and authorization checks.
- Password hashing.
- Session management.
- Sensitive configuration and local database files excluded from version control where appropriate.

## Future Improvements

- Complete and test all CRUD operations.
- Improve admin and user permission management.
- Add more dashboard visualizations.
- Improve API error handling and validation.
- Expand the dataset with reliable Vietnam-specific market data.