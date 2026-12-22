<h1 align="center">🚬 Is it smoked? 🚭</h1>

<p align="center"><b>A live map of Berlin bars: can you smoke inside or not?</b><br>
Built from OpenStreetMap, refreshed every 10 minutes, fixable by anyone.</p>

<p align="center">
  <a href="https://bkavlak.github.io/is-smoked-bar/"><img alt="Open the map" src="https://img.shields.io/badge/🗺️_open_the_map-bkavlak.github.io-e4572e?style=for-the-badge"></a>
  <a href="https://github.com/bkavlak/is-smoked-bar/actions/workflows/refresh.yml"><img alt="Refresh and deploy" src="https://img.shields.io/github/actions/workflow/status/bkavlak/is-smoked-bar/refresh.yml?label=refresh%20every%2010%20min&style=for-the-badge"></a>
  <img alt="Data: ODbL" src="https://img.shields.io/badge/data-OpenStreetMap_(ODbL)-7ebc6f?style=for-the-badge">
</p>

<p align="center"><img src="docs/img/overview.jpg" alt="Berlin overview: bars grouped into bubbles whose coloured ring shows the smoking mix" width="900"></p>

## 🍻 What you see

| | Pin | Means | OSM tag |
|---|---|---|---|
| 🔴 | 🚬 | **Smoking** inside | `smoking=yes`, `dedicated` |
| 🟠 | 🍻 | **Both**: separate smoking room | `smoking=separated`, `isolated` |
| 🟢 | 🚭 | **Non-smoking** inside | `smoking=no`, `outside`, `outdoor` |
| ⚪ | ❔ | Not tagged yet (hidden by default) | no `smoking` tag |

Zoomed out, nearby bars merge into bubbles. The ring shows the mix, so you can spot a smoky neighbourhood at a glance. Zoom in and they split into pins.

## 📍 Near me

Allow location and the map jumps to you. Tap a pin to see the bar, when its `smoking` tag was set, and whether that info is still fresh.

<p align="center"><img src="docs/img/nearby.jpg" alt="Popup for a Kreuzberg pub showing smoking=yes, the date the tag was set and a green 'checked 2 months ago' badge" width="900"></p>

| Badge | Last change or check of the smoking info |
|---|---|
| ✅ | under 1 year: likely accurate |
| 🟡 | 1 to 2 years: probably still right |
| ⚠️ ⏳ | over 2 years: faded pin, please verify (can be hidden) |

## 🎨 Pick your style

| 🌙 Dark | 🛰️ Satellite | 📱 Phone |
|---|---|---|
| <img src="docs/img/dark.jpg" alt="Dark base map" width="320"> | <img src="docs/img/satellite.jpg" alt="Satellite base map" width="320"> | <img src="docs/img/mobile.jpg" alt="Map on a phone" width="160"> |

Also: Standard and Humanitarian. Your choice is remembered.

## ✏️ Wrong or missing? Fix it

<img src="docs/img/help.jpg" alt="About and help dialog with FAQ and the Every Door guide" width="480" align="right">

Everything comes from [OpenStreetMap](https://www.openstreetmap.org), so anyone can fix it:

1. [Sign up on OpenStreetMap](https://www.openstreetmap.org/user/new) (free).
2. Get **[Every Door](https://every-door.app)** for [iPhone](https://apps.apple.com/app/every-door/id1621945342) or [Android](https://play.google.com/store/apps/details?id=info.zverev.ilya.every_door).
3. Stand outside a bar, tap it, set **Smoking**. Done.

Your edit shows up on the map within about 10 to 20 minutes. Every popup also has an **Edit on OSM** button.

<br clear="right">

## ⚙️ How it works

```mermaid
flowchart LR
    OSM[("🗺️ OpenStreetMap")] -->|Overpass: bars + tags| F["fetch-bars<br/>osm.py"]
    OSM -->|history API:<br/>when did smoking= change?| F
    C[("smoking_dates.json<br/>cache")] <--> F
    F --> D["data/bars.json"]
    D --> B["build-site<br/>build.py"]
    W["web/<br/>index.html · categories.json"] --> B
    B --> S["🌐 GitHub Pages<br/>map · list.html · bars.md · llms.txt"]
    T(["⏰ GitHub Actions<br/>every 10 min"]) -.runs.-> F
```

The history cache is keyed by element version, so each run only looks up bars edited since the last one. If Overpass is down, the live data stays. Search engines get [`list.html`](https://bkavlak.github.io/is-smoked-bar/list.html) and the sitemap. AI agents get [`llms.txt`](https://bkavlak.github.io/is-smoked-bar/llms.txt) and [`bars.md`](https://bkavlak.github.io/is-smoked-bar/bars.md).

## 🛠️ Develop

```bash
uv sync
uv run pre-commit install        # ruff lint + format, ty type check, pytest on every commit
uv run fetch-bars                # refresh data/ (first run with no cache looks up ~730 histories)
uv run build-site
python3 -m http.server -d _site 8000   # open http://localhost:8000
```

| Path | What's inside |
|---|---|
| `src/is_smoked_bar/osm.py` | `fetch-bars`: Overpass download plus smoking-tag dates |
| `src/is_smoked_bar/build.py` | `build-site`: map, list page, Markdown, llms.txt, sitemap |
| `web/` | Leaflet map and `categories.json`, the one place smoking values map to pins |
| `data/` | `bars.json` snapshot and the history cache |
| `tests/` | pytest |
| `scripts/screenshots.py` | regenerates the images in this README |

<p align="center"><sub>Map data © OpenStreetMap contributors, ODbL · Tiles © OpenStreetMap, HOT, Esri</sub></p>
