
import csv
import json
import os
from pathlib import Path

import chess
import chess.pgn
from dotenv import load_dotenv


load_dotenv()

PROJECT_ROOT = Path(__file__).resolve().parent.parent

INPUT_PATH = PROJECT_ROOT / os.getenv(
    "PGN_JSON_OUTPUT", "data/processed/games.json"
)

OUTPUT_PATH = PROJECT_ROOT / os.getenv(
    "PGN_ENRICHED_OUTPUT", "data/processed/games_enriched.json"
)

OPENINGS_DIR = PROJECT_ROOT / "data/reference/openings"


def load_openings():
    """Build a lookup of board positions to opening metadata."""
    openings = {}

    for tsv_file in sorted(OPENINGS_DIR.glob("*.tsv")):
        with tsv_file.open("r", encoding="utf-8") as file:
            reader = csv.DictReader(file, delimiter="\t")

            for row in reader:
                board = chess.Board()

                try:
                    game = chess.pgn.read_game(
                        __import__("io").StringIO(
                            '[Event "Opening"]\n\n' + row["pgn"]
                        )
                    )

                    if game is None:
                        continue

                    for move in game.mainline_moves():
                        board.push(move)

                    position_key = board.fen()

                    openings[position_key] = {
                        "eco": row["eco"],
                        "name": row["name"],
                    }

                except (ValueError, KeyError):
                    continue

    return openings


def identify_game_opening(game_data, openings):
    """Find the deepest matching opening position in a game."""
    headers = game_data.get("headers", {})
    moves = game_data.get("moves_san", [])

    board = chess.Board()
    matched_opening = None

    for san in moves:
        try:
            move = board.parse_san(san)
            board.push(move)
        except ValueError:
            break

        opening = openings.get(board.fen())

        if opening:
            matched_opening = opening

    if matched_opening:
        headers["ECO"] = matched_opening["eco"]
        headers["Opening"] = matched_opening["name"]

    return game_data


def main():
    print("Loading opening database...")
    openings = load_openings()
    print(f"Loaded {len(openings)} opening positions.")

    print(f"Reading games from {INPUT_PATH}...")
    with INPUT_PATH.open("r", encoding="utf-8") as file:
        games = json.load(file)

    matched = 0

    for game in games:
        original_headers = game.get("headers", {})
        identify_game_opening(game, openings)

        if game.get("headers", {}).get("ECO"):
            matched += 1

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

    with OUTPUT_PATH.open("w", encoding="utf-8") as file:
        json.dump(games, file, indent=2, ensure_ascii=False)

    print(f"Processed {len(games)} games.")
    print(f"Matched openings: {matched}")
    print(f"Unmatched games: {len(games) - matched}")
    print(f"Saved enriched games to {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
