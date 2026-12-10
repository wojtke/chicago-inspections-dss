"""Map for slide 2: every overdue place on the demo day, and the routine visits the plan picked.

    uv run python docs/z3/overdue_map.py        # needs the data, the model and the demo database
"""
import json
import math
from pathlib import Path

import pandas as pd
from PIL import Image, ImageDraw

from inspections import planning
from inspections.city import get_city
from inspections.data import clean_path, load_socio
from inspections.model import load_model
from inspections.preferences import preferences
from inspections.store import Store

DAY, INSPECTORS = "2026-12-01", 11
HEIGHT, PAD = 3000, 40  # drawn large, saved at half size to smooth the edges

city = get_city()
store = Store(city)
df = planning.add_field_visits(pd.read_parquet(clean_path(city)), store.field_visits(DAY))
model, prefs = load_model(city), preferences()
due = planning.score_due(df, model, city, pd.Timestamp(DAY), prefs, load_socio(city), True)
carried = planning.pending_requests(df, DAY, store.served(DAY, planning.CARRY_DAYS))
routes = planning.plan_day(df, model, city, DAY, INSPECTORS, prefs, due=due, carried=carried).routes
picked = due[due["place_id"].isin(routes.loc[routes["kind"] == "rutynowa", "place_id"])]

polygons = []
for f in json.loads((clean_path(city).parent / "raw" / "areas.geojson").read_text())["features"]:
    g = f["geometry"]
    polygons += [p[0] for p in (g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]])]
lons, lats = zip(*[(x, y) for ring in polygons for x, y in ring])
west, north, kx = min(lons), max(lats), math.cos(math.radians(41.85))
scale = (HEIGHT - 2 * PAD) / (north - min(lats))


def px(lon, lat):
    return PAD + (lon - west) * kx * scale, PAD + (north - lat) * scale


img = Image.new("RGB", (int((max(lons) - west) * kx * scale) + 2 * PAD, HEIGHT), "#FAFAF7")
d = ImageDraw.Draw(img)
for ring in polygons:
    pts = [px(x, y) for x, y in ring]
    d.polygon(pts, fill="#E9EEF3")
    d.line(pts + pts[:1], fill="#FAFAF7", width=6)
for rows, r, fill, edge in [(due, 6, "#5F7F9F", None), (picked, 24, "#C8640F", "#FAFAF7")]:
    for lon, lat in rows[["lon", "lat"]].dropna().to_numpy():
        x, y = px(lon, lat)
        d.ellipse([x - r, y - r, x + r, y + r], fill=fill, outline=edge, width=5 if edge else 0)
out = Path(__file__).parent / "img" / "overdue.png"
img.resize((img.width // 2, img.height // 2), Image.LANCZOS).save(out, optimize=True)
print(f"{len(due)} overdue, {len(picked)} picked, {len(routes)} visits -> {out}")
