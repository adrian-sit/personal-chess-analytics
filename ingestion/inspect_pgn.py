"""Inspect raw PGN header values without normalizing or cleaning them."""

import argparse
from collections import Counter
from pathlib import Path

import chess.pgn

try:
    from .settings import PGN_DATA_DIR, PGN_ENCODING
except ImportError:  # Support running this file directly as a script.
    from settings import PGN_DATA_DIR, PGN_ENCODING

DEFAULT_COLUMNS = (
    "Event",
    "Date",
    "EndDate",
    "Result",
    "WhiteElo",
    "BlackElo",
    "TimeControl",
    "Termination",
    "GameId",
    "UTCDate",
    "UTCTime",
    "WhiteRatingDiff",
    "BlackRatingDiff",
    "Variant",
    "WhiteTitle",
    "BlackTitle",
    "Round",
)


def discover_pgn_files(paths: list[str]) -> list[Path]:
    candidates = [Path(path) for path in paths] if paths else [PGN_DATA_DIR]
    files = []
    for candidate in candidates:
        if candidate.is_dir():
            files.extend(candidate.rglob("*.pgn"))
        elif candidate.is_file() and candidate.suffix.lower() == ".pgn":
            files.append(candidate)
        else:
            raise FileNotFoundError(f"PGN file or directory not found: {candidate}")
    return sorted(set(files))


def inspect_file(
    file_path: Path,
    columns: list[str] | None = None,
    all_columns: bool = False,
) -> None:
    """Print each selected raw PGN header value and how often it occurs."""
    value_counts: dict[str, Counter[str]] = {}
    header_columns = set()
    game_count = 0

    with file_path.open(encoding=PGN_ENCODING) as pgn_file:
        while (game := chess.pgn.read_game(pgn_file)) is not None:
            game_count += 1
            headers = dict(game.headers)
            header_columns.update(headers)
            selected = columns if columns is not None else (
                headers.keys() if all_columns else DEFAULT_COLUMNS
            )
            for column in selected:
                if column in headers:
                    value_counts.setdefault(column, Counter())[headers[column]] += 1

    print(f"\n{file_path} ({game_count} games)")
    selected = columns if columns is not None else (
        sorted(header_columns) if all_columns else DEFAULT_COLUMNS
    )
    for column in selected:
        counts = value_counts.get(column)
        if not counts:
            print(f"  {column}: <not present>")
            continue
        print(f"  {column} ({len(counts)} unique value(s)):")
        for value, count in sorted(counts.items()):
            print(f"    {value!r}: {count}")

    if columns is None and not all_columns:
        additional = sorted(header_columns - set(DEFAULT_COLUMNS))
        if additional:
            print("  Other header columns (use --column to inspect values):")
            print("    " + ", ".join(additional))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "paths", nargs="*", help="PGN files or directories (defaults to data/raw)"
    )
    parser.add_argument(
        "--column", action="append", dest="columns",
        help="inspect a raw PGN header column; can be repeated (for example --column White)",
    )
    parser.add_argument(
        "--all-columns", action="store_true",
        help="print values for every PGN header column, including player names and site URLs",
    )
    args = parser.parse_args()
    for file_path in discover_pgn_files(args.paths):
        inspect_file(file_path, args.columns, args.all_columns)


if __name__ == "__main__":
    main()
