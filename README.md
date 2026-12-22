# Chess Analytics

A personal data engineering project for exploring chess games from Chess.com and Lichess. The current ingestion scripts inspect PGN headers, parse games into JSON while preserving the original header values, and can append JSON game records to an existing PostgreSQL JSONB column.

## Project goals

- Collect Chess.com and Lichess game data.
- Inspect source values before deciding how to clean or standardize them.
- Parse PGNs and preserve source metadata for analysis.
- Store processed game records in PostgreSQL.
- Explore player performance, opening strategies, and time controls.

## Setup

Run these commands from the project root in PowerShell:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Put PGN files under `data/raw/`. That directory and `data/processed/` are ignored by Git.

Create a root `.env` file to set paths and PostgreSQL connection details. The `.env` file is ignored by Git, so keep credentials there and do not commit it.

```dotenv
PGN_DATA_DIR=data/raw
PGN_JSON_OUTPUT=data/processed/games.json
PGN_ENCODING=utf-8-sig

POSTGRES_DSN=postgresql://USER:PASSWORD@localhost:5432/DATABASE
POSTGRES_TABLE=public.games
POSTGRES_JSON_COLUMN=game_data
```

Paths in `.env` can be relative to the project root or absolute. Shell environment variables with the same names take precedence over `.env` values. The scripts load settings automatically; there is no separate settings command.

## Inspect PGN values

The inspector prints each selected raw PGN header value and its count, separately for each file. It does not normalize or clean values. With no file or directory argument, it searches `PGN_DATA_DIR` recursively and prints the default metadata columns:

```powershell
.\.venv\Scripts\python.exe ingestion\inspect_pgn.py
```

To select columns, repeat `--column`:

```powershell
.\.venv\Scripts\python.exe ingestion\inspect_pgn.py --column Event --column TimeControl --column Result
```

Use `--all-columns` to include every PGN header, including player names and site URLs. You can also pass a PGN file or directory instead of using `PGN_DATA_DIR`:

```powershell
.\.venv\Scripts\python.exe ingestion\inspect_pgn.py data\raw\lichess
```

## Parse PGNs to JSON

The parser reads every PGN under `PGN_DATA_DIR` by default and writes a JSON array to `PGN_JSON_OUTPUT`:

```powershell
.\.venv\Scripts\python.exe ingestion\parse_pgn.py
```

The output contains one object per game, with the original PGN headers, the mainline moves in SAN, the source file path, and any parser errors. It does not apply cleaning or standardization rules. Override the source files or output location with positional paths and `--output`:

```powershell
.\.venv\Scripts\python.exe ingestion\parse_pgn.py data\raw\chess_com data\raw\lichess --output data\processed\games.json
```

## Load JSON into PostgreSQL

`load_games.py` appends each JSON object as one value in an existing PostgreSQL JSONB column. It does not create or alter database tables. Before loading, configure `POSTGRES_DSN`, `POSTGRES_TABLE`, and `POSTGRES_JSON_COLUMN` in `.env`, and make sure the table and JSONB column already exist.

```powershell
.\.venv\Scripts\python.exe ingestion\load_games.py
```

The loader reads `PGN_JSON_OUTPUT` and uses the configured table and column by default. Override them when needed:

```powershell
.\.venv\Scripts\python.exe ingestion\load_games.py --input data\processed\games.json --table public.games --column game_data
```

Loading appends rows. Running the loader again will append the same games again; it does not deduplicate records.

## Project structure

```text
.
├── data/
│   ├── raw/                     # Input PGNs (ignored by Git)
│   └── processed/               # Parsed JSON (ignored by Git)
├── ingestion/
│   ├── inspect_pgn.py           # Print distinct raw PGN values
│   ├── parse_pgn.py             # Parse PGNs to JSON without cleaning
│   ├── load_games.py            # Append JSON records to PostgreSQL JSONB
│   └── settings.py              # Load .env settings
├── models/
│   ├── staging/
│   │   ├── sources.yml          # Define PostgreSQL source tables
│   │   ├── schema.yml           # Staging model tests and descriptions
│   │   └── stg_games.sql        # Extract and standardize game records
│   ├── intermediate/
│   │   ├── schema.yml           # Intermediate model tests and descriptions
│   │   └── int_player_games.sql # Create one record per player per game
│   └── marts/
│       └── mart_player_performance.sql # Aggregate player performance metrics
├── macros/                      # Reusable dbt SQL macros
├── seeds/                       # Static reference data
├── snapshots/                   # dbt snapshot definitions
├── tests/                       # Custom data quality tests
├── dbt_project.yml              # dbt project configuration
├── .env                         # Local paths and connection settings (ignored)
├── requirements.txt
└── README.md
```

## Data Transformation with dbt

### Data Pipeline

The project uses a layered dbt structure to organize transformations:

```text
PostgreSQL (public.games)
        |
        v
   Staging Layer
    stg_games
        |
        v
 Intermediate Layer
  int_player_games
        |
        v
     Marts Layer
 mart_player_performance
 ```

### dbt Models

| Layer | Model | Description |
|---|---|---|
| Staging | `stg_games` | Extracts game information from JSONB records and converts fields into structured columns. Handles missing or invalid player ratings. |
| Intermediate | `int_player_games` | Converts each game into two player-centric records, one for White and one for Black. Calculates each player's outcome from their perspective. |
| Marts | `mart_player_performance` | Aggregates player-game records into player performance statistics for analysis. |

### Player Performance Analysis

The first analytical model, `mart_player_performance`, summarizes performance for each player.

It includes:
- **Games played:** Total recorded games.
- **Wins, losses, and draws:** Breakdown of game outcomes.
- **Unknown results:** Games with unavailable or unrecognized results.
- **Average rating:** Average recorded player rating.
- **Win rate:** Percentage of games won.
- **Score rate:** Percentage of points earned, with wins counting as 1 point and draws as 0.5.

The model provides a foundation for further analysis, such as opening performance, time-control comparisons, and differences between Chess.com and Lichess games.

### Running dbt Transformations

Run the following commands from the directory containing `dbt_project.yml`:

```bash
# Verify database connection and configuration
dbt debug

# Execute models
dbt run

# Run data quality tests
dbt test
```

dbt models and tests are defined in the `models/` directory. Generated analytical tables are stored in the configured PostgreSQL target schema.

## Planned analytics

- Player performance and win rates.
- Opening popularity and performance.
- Performance across player rating ranges.
- Comparisons across time controls.
- Differences between Chess.com and Lichess data.

## Current status

- [x] Inspect Chess.com and Lichess PGN datasets.
- [x] Add PGN value inspection and raw JSON parsing scripts.
- [x] Configure an existing PostgreSQL JSONB target and load game records.
- [x] Build dbt staging, intermediate, and analytical models.
- [ ] Explore and document analytical findings.
