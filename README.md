# is-smoked-bar

A map of bars showing whether each one allows smoking or is smoke-free.

## Use

Open it through any static server (browsers block `fetch` from `file://`):

    python3 -m http.server 8000   # then open http://localhost:8000

The page uses Leaflet and OpenStreetMap tiles. It asks for your location and puts a blue dot where you are.

## Data

`bars.json` is a snapshot of Berlin `amenity=bar|pub|biergarten|nightclub` from OpenStreetMap (© OSM contributors, ODbL). Refresh it with:

    python3 fetch_bars.py

The OSM `smoking=*` tag decides each marker's colour:

| Colour | Meaning | `smoking=` values |
|---|---|---|
| Red | Smoking | `yes`, `dedicated` |
| Orange | Both (separate smoking room) | `separated`, `isolated` |
| Green | Non-smoking inside | `no`, `outside` |
| Grey (hidden by default) | Not tagged | none |

To fix a wrong bar, edit it on openstreetmap.org (each popup links there) and refresh the snapshot.
