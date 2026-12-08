"""Paths and settings of the project, read from config.toml."""

import logging
import os
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SETTINGS = tomllib.loads((ROOT / "config.toml").read_text(encoding="utf-8"))

DATA = Path(os.environ.get("PROJECT_DATA", ROOT / SETTINGS["data"]["folder"]))
RAW = DATA / "raw"
PROCESSED = DATA / "processed"
LOGS = ROOT / "logs"


def start_logging(step: str) -> logging.Logger:
    """Log to the screen and to logs/<step>.log."""
    LOGS.mkdir(exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler(LOGS / f"{step}.log", mode="w", encoding="utf-8"),
        ],
        force=True,
    )
    return logging.getLogger(step)
