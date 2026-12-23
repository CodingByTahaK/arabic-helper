"""Optional settings from the environment or a .env file in the project root.

See .env.example. A small reader instead of python-dotenv keeps dependencies down
(research.md §3).
"""

import os
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def _read_env_file(path: Path) -> dict[str, str]:
    values: dict[str, str] = {}
    if not path.is_file():
        return values
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        values[key.strip()] = value.strip().strip("\"'")
    return values


def setting(name: str, default: str) -> str:
    """The environment wins over .env; .env wins over the default."""
    if name in os.environ:
        return os.environ[name]
    return _read_env_file(PROJECT_ROOT / ".env").get(name, default)


def model_dir() -> Path:
    """ARABIC_HELPER_MODEL_DIR, relative to the project root unless absolute."""
    path = Path(setting("ARABIC_HELPER_MODEL_DIR", "models"))
    return path if path.is_absolute() else PROJECT_ROOT / path


def port() -> int:
    return int(setting("ARABIC_HELPER_PORT", "8000"))
