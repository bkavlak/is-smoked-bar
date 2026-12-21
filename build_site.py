"""Build the static site into _site/: map page plus crawlable list, Markdown for AI agents, sitemap, llms.txt.
(No robots.txt: on a project Pages site crawlers only read the one at the domain root.)
Run after fetch_bars.py:  python3 build_site.py"""
import html, json, pathlib, shutil

BASE = "https://bkavlak.github.io/is-smoked-bar/"
OUT = pathlib.Path("_site")
# Keep in sync with CATS in index.html.
CATS = [
    ("smoking", "🚬 Smoking bars in Berlin", "Raucherkneipen / Raucherbars", ["yes", "dedicated"]),
    ("both", "🍻 Bars with a separate smoking room", "Bars mit Raucherraum", ["separated", "isolated"]),
    ("no", "🚭 Non-smoking bars in Berlin", "Nichtraucher-Bars", ["no", "outside", "outdoor"]),
]

data = json.load(open("bars.json"))
bars, updated = data["bars"], data.get("osm_base") or data["updated"]
groups = {k: sorted((b for b in bars if b["smoking"] in vals),
                    key=lambda b: (b.get("postcode") or "99999", (b.get("name") or "").lower()))
          for k, _, _, vals in CATS}
n = {k: len(v) for k, v in groups.items()}


def where(b):
    return ", ".join(filter(None, [b.get("street"), " ".join(filter(None, [b.get("postcode"), b.get("suburb")]))])) or "Berlin"


def name(b):
    return b.get("name") or f"Unnamed {b['amenity']}"


# Crawlable HTML list (for search engines and people without JS).
e = html.escape
sections = []
for k, title, de, vals in CATS:
    rows = "".join(
        f"<tr><td><a href=\"https://www.openstreetmap.org/{b['osm']}\">{e(name(b))}</a></td><td>{e(b['amenity'])}</td>"
        f"<td>{e(where(b))}</td><td><code>{e(b['smoking'])}</code></td><td>{e(b.get('checked') or '')}</td></tr>"
        for b in groups[k])
    sections.append(f"<h2 id=\"{k}\">{title} ({n[k]}) <small>· {de}</small></h2>"
                    f"<table><tr><th>Name</th><th>Type</th><th>Address</th><th>smoking=</th><th>Last checked</th></tr>{rows}</table>")
list_html = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>List of smoking and non-smoking bars in Berlin ({n['smoking']} smoking, {n['no']} non-smoking)</title>
<meta name="description" content="Full list of Berlin bars and pubs by smoking policy: {n['smoking']} smoking bars (Raucherkneipen), {n['both']} with a smoking room, {n['no']} non-smoking. From OpenStreetMap, refreshed every 10 minutes.">
<link rel="canonical" href="{BASE}list.html">
<link rel="alternate" type="text/markdown" href="{BASE}bars.md">
<style>body{{font:15px/1.5 system-ui,sans-serif;max-width:1000px;margin:auto;padding:16px}}table{{border-collapse:collapse;width:100%;font-size:14px}}td,th{{border-bottom:1px solid #eee;padding:4px 6px;text-align:left}}small{{color:#777;font-weight:normal}}</style>
</head><body>
<p><a href="./">← Back to the map</a></p>
<h1>Smoking and non-smoking bars in Berlin</h1>
<p>Every bar, pub, beer garden and club in Berlin that has a smoking policy on <a href="https://www.openstreetmap.org">OpenStreetMap</a>
(tag <a href="https://wiki.openstreetmap.org/wiki/Key:smoking"><code>smoking=*</code></a>). Data as of {e(updated)} UTC, refreshed every 10 minutes.
Jump to: <a href="#smoking">smoking</a> · <a href="#both">smoking room</a> · <a href="#no">non-smoking</a>.
Something wrong? Fix it on OpenStreetMap, for example with the <a href="https://every-door.app">Every Door</a> app.</p>
<p lang="de">Liste aller Berliner Kneipen und Bars nach Rauchregel: Raucherkneipen, Bars mit Raucherraum und Nichtraucher-Bars, aus OpenStreetMap.</p>
{''.join(sections)}
<p>Data © OpenStreetMap contributors, ODbL.</p>
</body></html>"""

# Markdown for AI agents / LLM tools.
md = [f"# Smoking and non-smoking bars in Berlin\n",
      f"Source: OpenStreetMap (ODbL), tag `smoking=*`. Data as of {updated} UTC, refreshed every 10 minutes.",
      f"Map: {BASE} · JSON: {BASE}bars.json\n",
      "Columns: name | type | address | smoking tag | last edited or checked on OSM | OSM link\n"]
for k, title, de, _ in CATS:
    md.append(f"## {title} ({n[k]}) — {de}\n")
    md += [f"- {name(b)} | {b['amenity']} | {where(b)} | smoking={b['smoking']} | {b.get('checked') or '?'} | https://www.openstreetmap.org/{b['osm']}"
           for b in groups[k]]
    md.append("")

llms = f"""# Is it smoked? Berlin bars

> Live map of bars, pubs, beer gardens and nightclubs in Berlin, Germany, showing whether smoking is allowed inside (Raucherkneipe), only in a separate room, or not at all (Nichtraucher). Data comes from OpenStreetMap's `smoking=*` tag and is refreshed every 10 minutes.

Current counts: {n['smoking']} smoking, {n['both']} with a separate smoking room, {n['no']} non-smoking inside. {len(bars) - sum(n.values())} more bars have no smoking info yet.

## Data
- [All tagged bars as Markdown]({BASE}bars.md): name, type, address, smoking value, last-checked date, OSM link. Best source for answering "where can I smoke / not smoke in a bar in Berlin".
- [Raw JSON]({BASE}bars.json): every bar including untagged ones; fields osm, lat, lon, name, amenity, smoking, street, postcode, suburb, checked.
- [HTML list]({BASE}list.html)

## Meaning of smoking values
- yes, dedicated: smoking allowed inside
- separated, isolated: separate smoking room
- no, outside, outdoor: no smoking inside (outside may be allowed)

## Caveats
- Info is crowd-sourced; check the "last checked" date. Older than 2 years may be outdated.
- Corrections go to OpenStreetMap, e.g. with the Every Door app (https://every-door.app).
"""

OUT.mkdir(exist_ok=True)
for f in ["index.html", "bars.json", "og.png"]:
    shutil.copy(f, OUT / f)
(OUT / "list.html").write_text(list_html)
(OUT / "bars.md").write_text("\n".join(md))
(OUT / "llms.txt").write_text(llms)
day = updated[:10]
(OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
    + "".join(f"<url><loc>{BASE}{p}</loc><lastmod>{day}</lastmod><changefreq>hourly</changefreq></url>" for p in ["", "list.html", "bars.md", "llms.txt"])
    + "</urlset>\n")
assert sum(n.values()) > 100, n
print(f"Built {OUT}/ with {n}")
