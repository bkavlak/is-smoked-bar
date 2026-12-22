"""Render the static site into _site/ from web/ and data/bars.json.

Besides the map (web/index.html) it writes pages for search engines and AI agents:
list.html (crawlable list), bars.md and llms.txt (plain text for agents) and sitemap.xml.
No robots.txt: on a project Pages site crawlers only read the one at the domain root.
"""

import json
import shutil
from html import escape

from . import BARS_FILE, DATA_DIR, SITE_DIR, SITE_URL, WEB_DIR, Category, load_categories
from .osm import CACHE_FILE, Bar


def address(b: Bar) -> str:
    town = " ".join(filter(None, [b["postcode"], b["suburb"]]))
    return ", ".join(filter(None, [b["street"], town])) or "Berlin"


def display_name(b: Bar) -> str:
    return b["name"] or f"Unnamed {b['amenity']}"


def group_bars(bars: list[Bar], cats: list[Category]) -> dict[str, list[Bar]]:
    """Tagged bars per category key, sorted by postcode then name (untagged bars are left out)."""
    return {
        c["key"]: sorted(
            (b for b in bars if b["smoking"] in c["values"]),
            key=lambda b: (b["postcode"] or "99999", display_name(b).lower()),
        )
        for c in cats
        if c["values"]
    }


def list_page(groups: dict[str, list[Bar]], cats: list[Category], updated: str) -> str:
    n = {k: len(v) for k, v in groups.items()}
    sections = []
    for c in cats:
        if not c["values"]:
            continue
        rows = "".join(
            f'<tr><td><a href="https://www.openstreetmap.org/{b["osm"]}">{escape(display_name(b))}</a></td>'
            f"<td>{escape(b['amenity'])}</td><td>{escape(address(b))}</td>"
            f"<td><code>{escape(b['smoking'] or '')}</code></td><td>{escape(b['checked'] or '')}</td></tr>"
            for b in groups[c["key"]]
        )
        sections.append(
            f'<h2 id="{c["key"]}">{c["heading"]} ({n[c["key"]]}) <small>· {c["heading_de"]}</small></h2>'
            "<table><tr><th>Name</th><th>Type</th><th>Address</th><th>smoking=</th>"
            f"<th>Smoking tag changed / confirmed</th></tr>{rows}</table>"
        )
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>List of smoking and non-smoking bars in Berlin ({n["smoking"]} smoking, {n["no"]} non-smoking)</title>
<meta name="description" content="Full list of Berlin bars and pubs by smoking policy: {n["smoking"]} smoking bars (Raucherkneipen), {n["both"]} with a smoking room, {n["no"]} non-smoking. From OpenStreetMap, refreshed every 10 minutes.">
<link rel="canonical" href="{SITE_URL}list.html">
<link rel="alternate" type="text/markdown" href="{SITE_URL}bars.md">
<style>body{{font:15px/1.5 system-ui,sans-serif;max-width:1000px;margin:auto;padding:16px}}table{{border-collapse:collapse;width:100%;font-size:14px}}td,th{{border-bottom:1px solid #eee;padding:4px 6px;text-align:left}}small{{color:#777;font-weight:normal}}</style>
</head><body>
<p><a href="./">← Back to the map</a></p>
<h1>Smoking and non-smoking bars in Berlin</h1>
<p>Every bar, pub, beer garden and club in Berlin that has a smoking policy on <a href="https://www.openstreetmap.org">OpenStreetMap</a>
(tag <a href="https://wiki.openstreetmap.org/wiki/Key:smoking"><code>smoking=*</code></a>). Data as of {escape(updated)} UTC, refreshed every 10 minutes.
Jump to: <a href="#smoking">smoking</a> · <a href="#both">smoking room</a> · <a href="#no">non-smoking</a>.
Something wrong? Fix it on OpenStreetMap, for example with the <a href="https://every-door.app">Every Door</a> app.</p>
<p lang="de">Liste aller Berliner Kneipen und Bars nach Rauchregel: Raucherkneipen, Bars mit Raucherraum und Nichtraucher-Bars, aus OpenStreetMap.</p>
{"".join(sections)}
<p>Data © OpenStreetMap contributors, ODbL.</p>
</body></html>"""


def bars_markdown(groups: dict[str, list[Bar]], cats: list[Category], updated: str) -> str:
    lines = [
        "# Smoking and non-smoking bars in Berlin\n",
        f"Source: OpenStreetMap (ODbL), tag `smoking=*`. Data as of {updated} UTC, refreshed every 10 minutes.",
        f"Map: {SITE_URL} · JSON: {SITE_URL}bars.json\n",
        "Columns: name | type | address | smoking tag | smoking tag last changed or confirmed | OSM link\n",
    ]
    for c in cats:
        if not c["values"]:
            continue
        lines.append(f"## {c['heading']} ({len(groups[c['key']])}) — {c['heading_de']}\n")
        lines += [
            f"- {display_name(b)} | {b['amenity']} | {address(b)} | smoking={b['smoking']} | {b['checked'] or '?'}"
            f" | https://www.openstreetmap.org/{b['osm']}"
            for b in groups[c["key"]]
        ]
        lines.append("")
    return "\n".join(lines)


def llms_txt(groups: dict[str, list[Bar]], cats: list[Category], total: int) -> str:
    n = {k: len(v) for k, v in groups.items()}
    meanings = "\n".join(f"- {', '.join(c['values'])}: {c['meaning']}" for c in cats if c["values"])
    return f"""# Is it smoked? Berlin bars

> Live map of bars, pubs, beer gardens and nightclubs in Berlin, Germany, showing whether smoking is allowed inside (Raucherkneipe), only in a separate room, or not at all (Nichtraucher). Data comes from OpenStreetMap's `smoking=*` tag and is refreshed every 10 minutes.

Current counts: {n["smoking"]} smoking, {n["both"]} with a separate smoking room, {n["no"]} non-smoking inside. {total - sum(n.values())} more bars have no smoking info yet.

## Data
- [All tagged bars as Markdown]({SITE_URL}bars.md): name, type, address, smoking value, date the smoking tag was last changed or confirmed, OSM link. Best source for answering "where can I smoke / not smoke in a bar in Berlin".
- [Raw JSON]({SITE_URL}bars.json): every bar including untagged ones; fields osm, lat, lon, name, amenity, smoking, smoking_since (date the tag got its current value), street, postcode, suburb, checked (newest of smoking_since and check dates).
- [HTML list]({SITE_URL}list.html)

## Meaning of smoking values
{meanings}

## Caveats
- Info is crowd-sourced; check the "last checked" date. Older than 2 years may be outdated.
- Corrections go to OpenStreetMap, e.g. with the Every Door app (https://every-door.app).
"""


def sitemap(day: str) -> str:
    urls = "".join(
        f"<url><loc>{SITE_URL}{p}</loc><lastmod>{day}</lastmod><changefreq>hourly</changefreq></url>"
        for p in ["", "list.html", "bars.md", "llms.txt"]
    )
    return f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>\n'


def main() -> None:
    snapshot = json.loads(BARS_FILE.read_text())
    bars: list[Bar] = snapshot["bars"]
    updated: str = snapshot.get("osm_base") or snapshot["updated"]
    cats = load_categories()
    groups = group_bars(bars, cats)
    if sum(map(len, groups.values())) < 100:
        raise SystemExit(f"suspiciously few tagged bars: { {k: len(v) for k, v in groups.items()} }")

    shutil.rmtree(SITE_DIR, ignore_errors=True)
    shutil.copytree(WEB_DIR, SITE_DIR)
    for f in [BARS_FILE, CACHE_FILE]:  # the cache rides along so the next run can restore it
        shutil.copy(f, SITE_DIR / f.relative_to(DATA_DIR))
    (SITE_DIR / "list.html").write_text(list_page(groups, cats, updated))
    (SITE_DIR / "bars.md").write_text(bars_markdown(groups, cats, updated))
    (SITE_DIR / "llms.txt").write_text(llms_txt(groups, cats, len(bars)))
    (SITE_DIR / "sitemap.xml").write_text(sitemap(updated[:10]))
    print(f"Built {SITE_DIR}/ with { {k: len(v) for k, v in groups.items()} }")
