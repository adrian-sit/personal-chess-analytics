# Chess Analytics

A personal data engineering project for exploring chess games from Chess.com and Lichess. The current ingestion scripts inspect PGN headers, parse games into JSON while preserving the original header values, and can append JSON game records to an existing PostgreSQL JSONB column.

## Project goals

- Collect Chess.com and Lichess game data.
- Inspect source values before deciding how to clean or standardize them.
- Parse PGNs and preserve source metadata for analysis.
- Store processed game records in PostgreSQL.
- Explore player performance, opening strategies, and time controls.

## Setup

Run from the project root in PowerShell:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Place PGN files under `data/raw/`. Parsed JSON is saved under `data/processed/`. Both directories are ignored by Git.

Create a root `.env` file with your local paths and PostgreSQL connection settings:

```dotenv
PGN_DATA_DIR=data/raw
PGN_JSON_OUTPUT=data/processed/games.json
PGN_ENCODING=utf-8-sig

POSTGRES_DSN=postgresql://USER:PASSWORD@localhost:5432/DATABASE
POSTGRES_TABLE=public.games
POSTGRES_JSON_COLUMN=game_data
```

Paths can be relative to the project root or absolute. Shell environment variables take precedence over `.env` values. Keep `.env` private and do not commit it.

## Inspect PGN Values

Inspect distinct PGN header values and their counts by file:

```powershell
.\.venv\Scripts\python.exe ingestion\inspect_pgn.py
```

Select specific headers with `--column`, or inspect all headers with `--all-columns`:

```powershell
.\.venv\Scripts\python.exe ingestion\inspect_pgn.py --column Event --column TimeControl --column Result
.\.venv\Scripts\python.exe ingestion\inspect_pgn.py --all-columns
```

A PGN file or directory can also be passed as an argument instead of using `PGN_DATA_DIR`.

## Parse PGNs to JSON

Parse PGN files into a JSON array containing each game's original headers, mainline SAN moves, source file path, and parser errors:

```powershell
.\.venv\Scripts\python.exe ingestion\parse_pgn.py
```

By default, the parser reads from `PGN_DATA_DIR` and writes to `PGN_JSON_OUTPUT`. Override the input paths and output location when needed:

```powershell
.\.venv\Scripts\python.exe ingestion\parse_pgn.py data\raw\chess_com data\raw\lichess --output data\processed\games.json
```

Parsing preserves the original metadata and does not apply cleaning or standardization rules.

## Identify Openings

Opening information is enriched using the [Lichess Openings dataset](https://github.com/lichess-org/chess-openings).

Place the five TSV reference files (`a.tsv` through `e.tsv`) under `data/reference/openings/`.

Run the opening identification script:

```powershell
.\.venv\Scripts\python.exe ingestion\identify_openings.py
```

The script matches game positions against the opening database and adds the corresponding ECO code and opening name to each game's headers. The enriched records are saved to `PGN_ENRICHED_OUTPUT`, leaving the original parsed JSON unchanged.

## Load JSON into PostgreSQL

Load enriched game records into an existing PostgreSQL JSONB column:

```powershell
.\.venv\Scripts\python.exe ingestion\load_games.py --input data\processed\games_enriched.json
```

The loader uses `POSTGRES_TABLE` and `POSTGRES_JSON_COLUMN` by default. The target table and JSONB column must already exist; the loader does not create or modify database tables.

Override the input file, table, or column when needed:

```powershell
.\.venv\Scripts\python.exe ingestion\load_games.py --input data\processed\games_enriched.json --table public.games --column game_data
```

**Note:** Loading appends records without deduplication. Running the loader multiple times on the same file will insert duplicate games.

## Project structure

```text
.
├── data/
│   ├── raw/                     # Input PGNs (ignored by Git)
│   └── processed/               # Parsed JSON (ignored by Git)
│   └── reference/
│       └── openings/ # Lichess opening database (a.tsv to e.tsv)
├── ingestion/
│   ├── inspect_pgn.py           # Print distinct raw PGN values
│   ├── parse_pgn.py             # Parse PGNs to JSON without cleaning
│   ├── identify_openings.py     # Process openings and append to JSON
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
│       ├── mart_player_performance.sql # Aggregate player performance metrics
│       ├── mart_opening_performance.sql # Opening popularity and results
│       └── mart_platform_comparison.sql # Platform-level activity and ratings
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

### Opening Popularity and Performance Analysis

The `mart_opening_performance` model analyzes opening popularity and game outcomes using ECO codes and opening names identified from the Lichess opening database.

It includes:
- **Games played:** Total games associated with each opening.
- **Popularity:** Percentage of games using each opening.
- **Win, loss, and draw counts:** Outcome breakdown for each opening.
- **Win rates:** Percentage of games won by White or Black.
- **Score rates:** Percentage of points earned by each side, with wins counting as 1 point and draws as 0.5.

Unknown results are excluded from performance rate calculations but remain included in popularity counts.

The model provides a foundation for comparing opening preferences and performance across different positions and player groups.

### Platform Comparison

`mart_platform_comparison` compares Chess.com and Lichess datasets using platform-level metrics, including:

- Total games collected
- Time-control distribution (Bullet, Blitz, Rapid, and Classical)
- Average and median player ratings

Rating statistics are calculated separately for each platform, since Chess.com and Lichess use different rating systems.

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

### Viewing Analysis Results

After running the dbt transformations, you can view the generated analytical tables directly in pgAdmin.

Open the Query Tool for your `chess_analytics` database and execute the following queries.

**Player Performance**
```sql
SELECT *
FROM analytics.mart_player_performance
ORDER BY games_played DESC;
```

**Player Performance**
```sql
SELECT *
FROM analytics.mart_opening_performance
ORDER BY games_played DESC;
```

**Player Performance**
```sql
SELECT *
FROM analytics.mart_platform_comparison
ORDER BY site;
```


## Current status

- [x] Inspect Chess.com and Lichess PGN datasets.
- [x] Add PGN value inspection and raw JSON parsing scripts.
- [x] Configure an existing PostgreSQL JSONB target and load game records.
- [x] Build dbt staging, intermediate, and analytical models.
- [x] Explore and document analytical findings.
