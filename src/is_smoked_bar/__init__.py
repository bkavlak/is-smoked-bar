"""Map of Berlin bars by smoking policy, built from OpenStreetMap.

Two commands, run from the repository root:
  uv run fetch-bars   download OSM data into data/   (is_smoked_bar.osm)
  uv run build-site   render the static site into _site/  (is_smoked_bar.build)
"""

import json
from pathlib import Path
from typing import TypedDict

DATA_DIR = Path("data")
WEB_DIR = Path("web")
SITE_DIR = Path("_site")
BARS_FILE = DATA_DIR / "bars.json"
SITE_URL = "https://bkavlak.github.io/is-smoked-bar/"


class Category(TypedDict, total=False):
    """One map category. web/categories.json is the single source, also read by the map page."""

    key: str
    label: str
    emoji: str
    color: str
    values: list[str]  # OSM smoking=* values in this category; empty for "unknown"
    heading: str
    heading_de: str
    meaning: str


def load_categories() -> list[Category]:
    return json.loads((WEB_DIR / "categories.json").read_text())
