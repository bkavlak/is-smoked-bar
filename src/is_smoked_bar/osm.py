"""Download Berlin bars and their smoking policy from OpenStreetMap into data/bars.json.

Bar list comes from Overpass. For tagged bars we also want the date the smoking tag got its
current value, which only the OSM edit history knows. History lookups are cached per element
version in data/smoking_dates.json, so a run only looks up bars edited since the last run.
"""

import json
import os
import sys
import time
import urllib.parse
import urllib.request
from typing import Any, TypedDict

from . import BARS_FILE, DATA_DIR

# The main server often 502s or times out; a mirror keeps the 10-minute refresh from serving stale data.
OVERPASS_URLS = [
    "https://overpass-api.de/api/interpreter",
    "https://overpass.kumi.systems/api/interpreter",
    "https://overpass.private.coffee/api/interpreter",
]
HISTORY_URL = "https://api.openstreetmap.org/api/0.6/{key}/history.json"
QUERY = """[out:json][timeout:90];
area["name"="Berlin"]["admin_level"="4"]->.b;
nwr["amenity"~"^(bar|pub|biergarten|nightclub)$"](area.b);
out tags center meta;"""
CACHE_FILE = DATA_DIR / "smoking_dates.json"
USER_AGENT = "is-smoked-bar/0.1 (+https://github.com/bkavlak/is-smoked-bar)"
# Keeps each 10-minute run short and gentle on the OSM API; leftovers are looked up next run.
MAX_LOOKUPS = int(os.environ.get("MAX_LOOKUPS", 150))

Cache = dict[str, list[Any]]  # "node/123" -> [element version, smoking_since date or None]


class Bar(TypedDict):
    osm: str  # "node/123"
    lat: float
    lon: float
    name: str | None
    amenity: str
    smoking: str | None
    smoking_since: str | None  # YYYY-MM-DD the smoking tag got its current value
    checked: str | None  # newest sign the smoking info is right; see freshest_check()
    street: str | None
    postcode: str | None
    suburb: str | None


def get_json(url: str, form: dict[str, str] | None = None, attempts: int = 4) -> Any:
    """GET (or POST form) and parse JSON, retrying with backoff; Overpass often answers 502."""
    body = urllib.parse.urlencode(form).encode() if form else None
    for attempt in range(attempts):
        try:
            req = urllib.request.Request(url, body, {"User-Agent": USER_AGENT})
            with urllib.request.urlopen(req, timeout=120) as r:
                return json.load(r)
        except Exception as e:
            print(f"{url}: {e}", file=sys.stderr)
            if attempt < attempts - 1:
                time.sleep(5 * (attempt + 1))
    raise RuntimeError(f"giving up on {url}")


def smoking_since(versions: list[dict[str, Any]], value: str) -> str | None:
    """Date of the oldest version in the unbroken run of latest versions where smoking == value."""
    since = None
    for v in sorted(versions, key=lambda v: v["version"], reverse=True):
        if v.get("tags", {}).get("smoking") != value:  # deleted versions have no tags
            break
        since = v["timestamp"][:10]
    return since


def freshest_check(since: str | None, last_edit: str, tags: dict[str, str]) -> str | None:
    """Newest sign the smoking info is right: the tag's last change or a recorded check date.
    Falls back to the place's last edit while the tag's history is not looked up yet."""
    dates = [since or last_edit, tags.get("check_date:smoking"), tags.get("check_date"), tags.get("survey:date")]
    return max(filter(None, dates), default=None)


class TagDates:
    """smoking_since per element, answered from the cache or the OSM history API."""

    def __init__(self, cache: Cache, max_lookups: int):
        self.cache, self.lookups_left = cache, max_lookups

    def get(self, el: dict[str, Any]) -> str | None:
        key = f"{el['type']}/{el['id']}"
        hit = self.cache.get(key)
        if hit and hit[0] == el["version"]:
            return hit[1]
        if self.lookups_left <= 0:
            return None
        self.lookups_left -= 1
        try:
            versions = get_json(HISTORY_URL.format(key=key), attempts=2)["elements"]
        except RuntimeError:
            return None  # retried on a later run
        since = smoking_since(versions, el["tags"]["smoking"])
        self.cache[key] = [el["version"], since]
        time.sleep(0.3)
        return since


def to_bar(el: dict[str, Any], tag_dates: TagDates) -> Bar | None:
    pos, t = el.get("center", el), el.get("tags", {})
    if "lat" not in pos:
        return None
    since = tag_dates.get(el) if t.get("smoking") else None
    return {
        "osm": f"{el['type']}/{el['id']}",
        "lat": round(pos["lat"], 6),
        "lon": round(pos["lon"], 6),
        "name": t.get("name"),
        "amenity": t["amenity"],
        "smoking": t.get("smoking"),
        "smoking_since": since,
        "checked": freshest_check(since, el.get("timestamp", "")[:10], t),
        "street": " ".join(filter(None, [t.get("addr:street"), t.get("addr:housenumber")])) or None,
        "postcode": t.get("addr:postcode"),
        "suburb": t.get("addr:suburb"),
    }


def main() -> None:
    cache: Cache = json.loads(CACHE_FILE.read_text()) if CACHE_FILE.exists() else {}
    tag_dates = TagDates(cache, MAX_LOOKUPS)
    for url in OVERPASS_URLS:
        try:
            data = get_json(url, {"data": QUERY}, attempts=2)
            break
        except RuntimeError:
            continue
    else:
        sys.exit("all Overpass servers failed")
    bars = [b for el in data["elements"] if (b := to_bar(el, tag_dates))]
    if len(bars) < 500:
        sys.exit(f"only {len(bars)} bars, refusing to overwrite {BARS_FILE}")
    DATA_DIR.mkdir(exist_ok=True)
    snapshot = {
        "updated": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "osm_base": data.get("osm3s", {}).get("timestamp_osm_base"),
        "bars": bars,
    }
    BARS_FILE.write_text(json.dumps(snapshot, separators=(",", ":"), ensure_ascii=False))
    CACHE_FILE.write_text(json.dumps(cache, separators=(",", ":")))
    missing = sum(1 for b in bars if b["smoking"] and not b["smoking_since"])
    print(
        f"Wrote {len(bars)} bars, {MAX_LOOKUPS - tag_dates.lookups_left} history lookups, {missing} tag dates missing"
    )
