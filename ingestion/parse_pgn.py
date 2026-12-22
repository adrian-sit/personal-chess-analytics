"""Parse PGN games and export their original headers and moves as JSON."""

import argparse
import json
from pathlib import Path

import chess.pgn

try:
    from .settings import PGN_DATA_DIR, PGN_ENCODING, PGN_JSON_OUTPUT
except ImportError:  # Support running this file directly as a script.
    from settings import PGN_DATA_DIR, PGN_ENCODING, PGN_JSON_OUTPUT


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


def parse_file(file_path: Path) -> list[dict]:
    """Return parsed games while preserving original PGN header values."""
    games = []
    with file_path.open(encoding=PGN_ENCODING) as pgn_file:
        while (game := chess.pgn.read_game(pgn_file)) is not None:
            board = game.board()
            moves_san = []
            for move in game.mainline_moves():
                moves_san.append(board.san(move))
                board.push(move)

            headers = dict(game.headers)
            site = headers.get("Site", "").lower()

            if "lichess.org" in site:
                headers["Site"] = "Lichess"
            elif "chess.com" in site:
                headers["Site"] = "Chess.com"

            games.append({
                "source_file": str(file_path),
                "headers": headers,
                "moves_san": moves_san,
                "parse_errors": [str(error) for error in game.errors],
            })
    return games


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "paths", nargs="*", help="PGN files or directories (defaults to data/raw)"
    )
    parser.add_argument(
        "--output", type=Path, default=PGN_JSON_OUTPUT,
        help=f"output path for the parsed JSON array (default: {PGN_JSON_OUTPUT})",
    )
    args = parser.parse_args()

    games = []
    files = discover_pgn_files(args.paths)
    for file_path in files:
        games.extend(parse_file(file_path))

    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", encoding="utf-8") as output_file:
        json.dump(games, output_file, ensure_ascii=False, indent=2)
        output_file.write("\n")
    print(f"Parsed {len(games)} games from {len(files)} PGN file(s) into {args.output}")


if __name__ == "__main__":
    main()
