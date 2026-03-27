from __future__ import annotations

import os
from pathlib import Path


def ensure_data_dir(path: str) -> None:
    Path(path).mkdir(parents=True, exist_ok=True)


def load_dotenv(dotenv_path: str = ".env") -> None:
    """Minimal .env loader to keep dependencies optional."""
    if not os.path.exists(dotenv_path):
        return

    with open(dotenv_path, "r", encoding="utf-8") as f:
        for line in f:
            stripped = line.strip()
            if not stripped or stripped.startswith("#") or "=" not in stripped:
                continue
            key, value = stripped.split("=", 1)
            key = key.strip()
            value = value.strip().strip('"').strip("'")
            if key and key not in os.environ:
                os.environ[key] = value
