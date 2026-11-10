"""Shared helpers: repository location and the user's out-of-repository configuration."""

from __future__ import annotations

import json
import os
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_CONFIG = Path("~/.config/bocchi-for-loop/config.json")


def config_path() -> Path:
    override = os.environ.get("BOCCHI_CONFIG")
    return Path(override).expanduser() if override else DEFAULT_CONFIG.expanduser()


def load_config(path: Path | None = None) -> dict:
    """Return the user's configuration, or an empty dict when none exists."""
    path = path or config_path()
    if not path.is_file():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def expand(value: str) -> Path:
    return Path(os.path.expandvars(value)).expanduser()


def is_inside(path: Path, root: Path) -> bool:
    try:
        path.resolve().relative_to(root.resolve())
    except ValueError:
        return False
    return True


def read_version() -> str:
    return (REPO_ROOT / "VERSION").read_text(encoding="utf-8").strip()
