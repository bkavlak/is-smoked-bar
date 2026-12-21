# is-smoked-bar

A map of bars showing whether each one allows smoking or is smoke-free.

## Use

Open it through any static server (browsers block `fetch` from `file://`):

    python3 -m http.server 8000   # then open http://localhost:8000

The page uses Leaflet. It asks for your location and puts a blue dot where you are. The layers button (top left) switches between Standard, Dark, Humanitarian and Satellite base maps, and "Help fix the map" explains how to add or correct `smoking=*` on OpenStreetMap, featuring the [Every Door](https://every-door.app) phone app. Each bar shows when it was last edited or checked on OSM; ones older than 2 years are faded with ⏳ and can be hidden.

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

## Hosting and refresh

The site is served by GitHub Pages. `.github/workflows/refresh.yml` runs every 10 minutes (GitHub may delay scheduled runs when busy), fetches fresh OSM data with `fetch_bars.py` and redeploys. If Overpass is down, it keeps the data already live. The app shows how old the data is under the legend.

## Search and AI discoverability

`build_site.py` builds the deployed site: the map (with meta tags, Open Graph image, schema.org JSON-LD and an FAQ), a crawlable `list.html` of every tagged bar with address, `bars.md` and `llms.txt` for AI agents, and `sitemap.xml`. Submit the sitemap in Google Search Console and Bing Webmaster Tools to get indexed faster.
