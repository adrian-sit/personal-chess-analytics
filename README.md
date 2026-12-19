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
│   ├── raw/                 # Input PGNs (ignored by Git)
│   └── processed/           # Parsed JSON (ignored by Git)
├── ingestion/
│   ├── inspect_pgn.py       # Print distinct raw PGN values
│   ├── parse_pgn.py         # Parse PGNs to JSON without cleaning
│   ├── load_games.py        # Append JSON records to PostgreSQL JSONB
│   └── settings.py          # Load .env settings
├── .env                     # Local paths and connection settings (ignored)
├── requirements.txt
└── README.md
```

## Planned analytics

- Player performance and win rates.
- Opening popularity and performance.
- Performance across player rating ranges.
- Comparisons across time controls.
- Differences between Chess.com and Lichess data.

## Current status

- [x] Inspect Chess.com and Lichess PGN datasets.
- [x] Add PGN value inspection and raw JSON parsing scripts.
- [ ] Configure an existing PostgreSQL JSONB target and load game records.
- [ ] Build dbt staging, intermediate, and analytical models.
- [ ] Explore and document analytical findings.
