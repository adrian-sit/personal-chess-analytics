"""Read project settings from the root .env file and process environment."""

import os
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
ENV_FILE = PROJECT_ROOT / ".env"


def _load_env_file() -> None:
    """Load simple KEY=VALUE entries without overriding shell environment values."""
    if not ENV_FILE.exists():
        return

    for line in ENV_FILE.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in {"'", '"'}:
            value = value[1:-1]
        if key:
            os.environ.setdefault(key, value)


def _project_path(value: str) -> Path:
    path = Path(value).expanduser()
    return path if path.is_absolute() else PROJECT_ROOT / path


_load_env_file()

PGN_DATA_DIR = _project_path(os.environ.get("PGN_DATA_DIR", "data/raw"))
PGN_JSON_OUTPUT = _project_path(
    os.environ.get("PGN_JSON_OUTPUT", "data/processed/games.json")
)
PGN_ENCODING = os.environ.get("PGN_ENCODING", "utf-8-sig")
POSTGRES_DSN = os.environ.get("POSTGRES_DSN", "")
POSTGRES_TABLE = os.environ.get("POSTGRES_TABLE", "public.games")
POSTGRES_JSON_COLUMN = os.environ.get("POSTGRES_JSON_COLUMN", "game_data")
