"""Refresh bars.json from OpenStreetMap (Overpass API). Run: python3 fetch_bars.py"""
import json, sys, time, urllib.parse, urllib.request

QUERY = """[out:json][timeout:90];
area["name"="Berlin"]["admin_level"="4"]->.b;
nwr["amenity"~"^(bar|pub|biergarten|nightclub)$"](area.b);
out tags center meta;"""
SERVERS = ["https://overpass-api.de/api/interpreter"]


def fetch():
    body = urllib.parse.urlencode({"data": QUERY}).encode()
    for attempt in range(4):
        for url in SERVERS:
            try:
                req = urllib.request.Request(url, body, {"User-Agent": "is-smoked-bar/0.1"})
                with urllib.request.urlopen(req, timeout=120) as r:
                    return json.load(r)
            except Exception as e:
                print(f"{url}: {e}", file=sys.stderr)
        time.sleep(5 * (attempt + 1))
    sys.exit("All Overpass servers failed")


bars = []
data = fetch()
for el in data["elements"]:
    pos, t = el.get("center", el), el.get("tags", {})
    if "lat" not in pos:
        continue
    bars.append({"osm": f"{el['type']}/{el['id']}", "lat": round(pos["lat"], 6), "lon": round(pos["lon"], 6),
                 "name": t.get("name"), "amenity": t.get("amenity"), "smoking": t.get("smoking"),
                 "street": " ".join(filter(None, [t.get("addr:street"), t.get("addr:housenumber")])) or None,
                 "postcode": t.get("addr:postcode"), "suburb": t.get("addr:suburb"),
                 # Freshest of: last edit of the place, or a survey date someone recorded on it.
                 "checked": max(filter(None, [el.get("timestamp", "")[:10], t.get("check_date:smoking"),
                                              t.get("check_date"), t.get("survey:date")]), default=None)})

assert len(bars) > 500, f"only {len(bars)} bars, refusing to overwrite bars.json"
with open("bars.json", "w") as f:
    json.dump({"updated": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
               "osm_base": data.get("osm3s", {}).get("timestamp_osm_base"), "bars": bars}, f, separators=(",", ":"), ensure_ascii=False)
print(f"Wrote {len(bars)} bars")
