"""Absolute paths of the folders of the project."""

from pathlib import Path


SRC_DIR = Path(__file__).resolve().parent   # the "src" folder
ASSETS_DIR = SRC_DIR / "assets"             # sprites, fonts, palms, menu
PROJECT_DIR = SRC_DIR.parent                # where config.json lives
