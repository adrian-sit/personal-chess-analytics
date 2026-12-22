"""Load parsed game JSON records into an existing PostgreSQL JSONB column."""

import argparse
import json
import re
from pathlib import Path

try:
    from .settings import (
        PGN_JSON_OUTPUT,
        POSTGRES_DSN,
        POSTGRES_JSON_COLUMN,
        POSTGRES_TABLE,
    )
except ImportError:  # Support running this file directly as a script.
    from settings import PGN_JSON_OUTPUT, POSTGRES_DSN, POSTGRES_JSON_COLUMN, POSTGRES_TABLE


IDENTIFIER_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


def quote_identifier(identifier: str) -> str:
    """Safely quote one SQL identifier after restricting its syntax."""
    if not IDENTIFIER_RE.fullmatch(identifier):
        raise ValueError(f"Invalid SQL identifier: {identifier!r}")
    return f'"{identifier}"'


def qualified_table_name(table_name: str) -> str:
    parts = table_name.split(".")
    if len(parts) not in {1, 2}:
        raise ValueError("POSTGRES_TABLE must be table or schema.table")
    return ".".join(quote_identifier(part) for part in parts)


def load_json(input_path: Path) -> list[dict]:
    with input_path.open(encoding="utf-8") as input_file:
        games = json.load(input_file)
    if not isinstance(games, list) or any(not isinstance(game, dict) for game in games):
        raise ValueError("Input JSON must be an array of game objects")
    return games


def load_games(input_path: Path, dsn: str, table: str, column: str) -> int:
    """Replace existing table records with JSON objects from the input file."""
    games = load_json(input_path)
    table_sql = qualified_table_name(table)
    column_sql = quote_identifier(column)

    insert_sql = f"INSERT INTO {table_sql} ({column_sql}) VALUES (%s::jsonb)"
    truncate_sql = f"TRUNCATE TABLE {table_sql} RESTART IDENTITY"

    try:
        import psycopg
    except ImportError as error:
        raise RuntimeError(
            "PostgreSQL driver is missing. Install dependencies with: "
            "python -m pip install -r requirements.txt"
        ) from error

    with psycopg.connect(dsn) as connection:
        with connection.cursor() as cursor:
            cursor.execute(truncate_sql)

            for game in games:
                cursor.execute(insert_sql, (json.dumps(game, ensure_ascii=False),))

    return len(games)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--input", type=Path, default=PGN_JSON_OUTPUT,
        help=f"parsed JSON file (default: {PGN_JSON_OUTPUT})",
    )
    parser.add_argument("--table", default=POSTGRES_TABLE, help="existing table name")
    parser.add_argument(
        "--column", default=POSTGRES_JSON_COLUMN,
        help="existing JSONB column name",
    )
    args = parser.parse_args()

    if not POSTGRES_DSN:
        parser.error("Set POSTGRES_DSN in .env before loading games")
    if not args.input.is_file():
        parser.error(f"Input JSON file not found: {args.input}")

    count = load_games(args.input, POSTGRES_DSN, args.table, args.column)
    print(f"Loaded {count} game record(s) from {args.input} into {args.table}")


if __name__ == "__main__":
    main()
