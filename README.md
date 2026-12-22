# is-smoked-bar

A map of Berlin bars showing whether each one allows smoking or is smoke-free, built from OpenStreetMap.
Live at https://bkavlak.github.io/is-smoked-bar/.

## Layout

| Path | What it is |
|---|---|
| `src/is_smoked_bar/osm.py` | `uv run fetch-bars`: downloads bars from Overpass and the date each `smoking` tag got its value (OSM history API) into `data/` |
| `src/is_smoked_bar/build.py` | `uv run build-site`: renders `_site/` (map, `list.html`, `bars.md`, `llms.txt`, `sitemap.xml`) |
| `web/` | Static map page (Leaflet) and `categories.json`, the single source for how `smoking=*` values map to categories |
| `data/` | `bars.json` snapshot and `smoking_dates.json` history cache |
| `tests/` | pytest |

## Develop

    uv sync
    uv run pre-commit install          # ruff lint + format, ty type check, pytest on every commit
    uv run fetch-bars                  # optional: refresh data/ (first run without cache looks up ~730 histories)
    uv run build-site
    python3 -m http.server -d _site 8000   # open http://localhost:8000

## Data

Berlin `amenity=bar|pub|biergarten|nightclub` from OpenStreetMap (© OSM contributors, ODbL). Categories:

| Colour | Meaning | `smoking=` values |
|---|---|---|
| Red | Smoking | `yes`, `dedicated` |
| Orange | Both (separate smoking room) | `separated`, `isolated` |
| Green | Non-smoking inside | `no`, `outside`, `outdoor` |
| Grey (hidden by default) | Not tagged | none |

Each bar shows when its `smoking` tag got its current value, or a newer `check_date:smoking`, `check_date` or `survey:date`. Older than 2 years is faded with ⏳ and can be hidden. Fixes go to OpenStreetMap, ideally with the [Every Door](https://every-door.app) app.

## Hosting and refresh

`.github/workflows/refresh.yml` runs every 10 minutes (GitHub may delay scheduled runs): tests, restores the history cache from the live site, fetches fresh data, builds and deploys to GitHub Pages. If Overpass is down it keeps the live data. Submit `sitemap.xml` in Google Search Console and Bing Webmaster Tools for faster indexing.
