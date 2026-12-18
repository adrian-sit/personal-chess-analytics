"""Parse PGN files into a shared Chess.com/Lichess game record format."""

import argparse
import json
import re
from datetime import date, datetime
from pathlib import Path
from typing import Iterator

import chess.pgn


DEFAULT_DATA_DIR = Path(__file__).resolve().parents[1] / "data" / "raw"
TIME_CONTROL_RE = re.compile(r"^(\d+)(?:\+(\d+))?$")


def _text(value: str | None) -> str | None:
    """Convert PGN placeholder values to None and trim usable text."""
    if value is None:
        return None
    value = value.strip()
    return None if value in {"", "-", "?"} else value


def _integer(value: str | None) -> int | None:
    value = _text(value)
    if value is None:
        return None
    try:
        return int(value)
    except ValueError:
        return None


def _game_date(headers: dict[str, str]) -> str | None:
    """Prefer Lichess's UTCDate, then use the PGN Date tag."""
    value = _text(headers.get("UTCDate")) or _text(headers.get("Date"))
    if value is None:
        return None
    try:
        return date.fromisoformat(value.replace(".", "-")).isoformat()
    except ValueError:
        return None


def _played_at_utc(headers: dict[str, str], game_date: str | None) -> str | None:
    # Chess.com EndTime records the end of a game, so it is not a start time.
    time = _text(headers.get("UTCTime"))
    if game_date is None or time is None:
        return None
    try:
        return datetime.fromisoformat(f"{game_date}T{time}").isoformat() + "Z"
    except ValueError:
        return None


def _time_control(value: str | None) -> tuple[int | None, int | None]:
    value = _text(value)
    match = TIME_CONTROL_RE.fullmatch(value or "")
    if match is None:
        return None, None
    return int(match.group(1)), int(match.group(2) or 0)


def _source(headers: dict[str, str], file_path: Path) -> str | None:
    site = (headers.get("Site") or "").lower()
    path = str(file_path).lower()
    if "lichess.org" in site or "lichess" in path:
        return "lichess"
    if "chess.com" in site or "chess_com" in path:
        return "chess.com"
    return None


def standardize_game(game: chess.pgn.Game, file_path: str | Path) -> dict:
    """Map one python-chess game to a consistent, JSON-serializable record."""
    headers = dict(game.headers)
    result = _text(headers.get("Result"))
    winner = {"1-0": "white", "0-1": "black", "1/2-1/2": "draw"}.get(result)
    base_seconds, increment_seconds = _time_control(headers.get("TimeControl"))
    game_date = _game_date(headers)
    # Walk the main line so SAN remains correct as the board position changes.
    board = game.board()
    moves_san = []
    for move in game.mainline_moves():
        moves_san.append(board.san(move))
        board.push(move)

    return {
        "source": _source(headers, Path(file_path)),
        "source_game_id": _text(headers.get("GameId")),
        "game_date": game_date,
        "played_at_utc": _played_at_utc(headers, game_date),
        "event": _text(headers.get("Event")),
        "white_player": _text(headers.get("White")),
        "black_player": _text(headers.get("Black")),
        "white_rating": _integer(headers.get("WhiteElo")),
        "black_rating": _integer(headers.get("BlackElo")),
        "white_rating_change": _integer(headers.get("WhiteRatingDiff")),
        "black_rating_change": _integer(headers.get("BlackRatingDiff")),
        "result": result,
        "winner": winner,
        "time_control": _text(headers.get("TimeControl")),
        "time_control_initial_seconds": base_seconds,
        "time_control_increment_seconds": increment_seconds,
        "termination": _text(headers.get("Termination")),
        "variant": _text(headers.get("Variant")) or "Standard",
        "move_count": len(moves_san),
        "moves_san": moves_san,
        "source_metadata": {
            key: value
            for key, value in headers.items()
            if key not in {
                "Event", "Site", "Date", "Round", "White", "Black", "Result",
                "WhiteElo", "BlackElo", "TimeControl", "Termination", "GameId",
                "UTCDate", "UTCTime", "WhiteRatingDiff", "BlackRatingDiff", "Variant",
            }
        },
        "parse_errors": [str(error) for error in game.errors],
        "source_file": str(file_path),
    }


def parse_pgn(file_path: str | Path) -> Iterator[dict]:
    """Yield standardized records for every game in a PGN file."""
    file_path = Path(file_path)
    with file_path.open(encoding="utf-8-sig") as pgn_file:
        while (game := chess.pgn.read_game(pgn_file)) is not None:
            yield standardize_game(game, file_path)


def discover_pgn_files(paths: list[str]) -> list[Path]:
    """Expand file and directory arguments; default to all project raw PGNs."""
    candidates = [Path(path) for path in paths] if paths else [DEFAULT_DATA_DIR]
    files = []
    for candidate in candidates:
        if candidate.is_dir():
            files.extend(candidate.rglob("*.pgn"))
        elif candidate.is_file() and candidate.suffix.lower() == ".pgn":
            files.append(candidate)
        else:
            raise FileNotFoundError(f"PGN file or directory not found: {candidate}")
    return sorted(set(files))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "paths", nargs="*", help="PGN files or directories (defaults to data/raw)"
    )
    parser.add_argument(
        "--limit", type=int, default=5,
        help="number of standardized records to preview per file (default: 5)",
    )
    parser.add_argument(
        "--output", type=Path,
        help="write every standardized game as JSON Lines to this path",
    )
    args = parser.parse_args()
    files = discover_pgn_files(args.paths)

    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        total = 0
        with args.output.open("w", encoding="utf-8") as output_file:
            for file_path in files:
                for record in parse_pgn(file_path):
                    output_file.write(json.dumps(record, ensure_ascii=False) + "\n")
                    total += 1
        print(f"Wrote {total} standardized games to {args.output}")
        return

    for file_path in files:
        print(f"\n{file_path}")
        for index, record in enumerate(parse_pgn(file_path)):
            if index >= args.limit:
                break
            print(json.dumps(record, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
