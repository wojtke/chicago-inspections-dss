"""Maps for the Z3 slides: SVG pictures with no text (the slides put their labels over them).

    uv run python docs/z3/maps.py      # -> docs/z3/maps/*.svg and facts.json

One projection everywhere (local km, north up). Full-slide maps ("plates", 1920x1080) put the
city on the left, so Lake Michigan fills the right half of the slide, where the text goes.
facts.json holds the numbers the slides quote and the pixel positions of their map labels.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import transform, unary_union

from inspections import fairness
from inspections.city import get_city
from inspections.data import load, load_areas, load_socio
from inspections.evaluation import (DAYS, assign, daily_load, load_results, pool, route_days, routine_capacity,
                                    score)
from inspections.model import load_model
from inspections.planning import plan_day
from inspections.preferences import Preferences, preferences, priority
from inspections.routing import RoutingConfig, xy_km

sys.path.insert(0, str(Path(__file__).parents[1] / "z2"))
from analysis import EXAMPLE_DAY, EXAMPLE_TEAM, profiles  # noqa: E402

OUT = Path(__file__).parent / "maps"
WINDOW, FIRST_DAYS = "2025-09-01", 14  # replay window and how many of its first days the value slide shows
WEIGHT_DAYS = 5                        # weights slide: places a ranking puts in the window's first days
LAT0, LON0 = 41.84, -87.68
KX, KY = 111.32 * math.cos(math.radians(LAT0)), 110.57
MILE_LAT, MILE_LON = 1.60934 / KY, 1.60934 / KX
STATE_MADISON = (-87.6278, 41.8819)  # origin of Chicago's address grid
# Lake shore east of the city (Indiana), roughly: the city's own boundary gives the rest.
SHORE_SOUTH = [(-87.524, 41.708), (-87.47, 41.685), (-87.43, 41.675), (-87.33, 41.615), (-87.15, 41.635),
               (-86.90, 41.68)]
COL = {"land": "#E8E6E0", "city": "#FBFAF7", "edge": "#D3D6DA", "outline": "#B9BEC4", "lake": "#BFE0F1",
       "ink": "#14293D", "grey": "#9DA6B0", "blue": "#1C6DB5", "red": "#D62839", "white": "#FFFFFF",
       "street": "#E3E1DA", "slate": "#45698A"}
QUINT = {1: "#6E4319", 2: "#A06A37", 3: "#C99A66", 4: "#E6C9A0", 5: "#F6EAD7"}  # income quintile, 1 = poorest
VULNERABLE = ["children", "healthcare"]
STREETS_W = {1: "Halsted St", 2: "Ashland Ave", 3: "Western Ave", 4: "Kedzie Ave", 5: "Pulaski Rd", 6: "Cicero Ave",
             7: "Central Ave", 8: "Narragansett Ave", 9: "Harlem Ave"}
STREETS_S = {1: "Roosevelt Rd", 2: "Cermak Rd", 3: "31st St", 4: "Pershing Rd", 5: "47th St", 6: "55th St",
             7: "63rd St", 8: "71st St", 9: "79th St", 10: "87th St", 11: "95th St"}
STREETS_N = {1: "Chicago Ave", 2: "North Ave", 3: "Fullerton Ave", 4: "Belmont Ave", 5: "Irving Park Rd",
             6: "Lawrence Ave", 8: "Devon Ave"}


class Frame:
    """lon/lat -> pixels: `bounds` (lon0, lat0, lon1, lat1) fitted into `box` (x, y, w, h)."""

    def __init__(self, bounds, box_, canvas):
        lon0, lat0, lon1, lat1 = bounds
        x0, x1 = (lon0 - LON0) * KX, (lon1 - LON0) * KX
        y0, y1 = (LAT0 - lat1) * KY, (LAT0 - lat0) * KY
        bx, by, bw, bh = box_
        self.s = min(bw / (x1 - x0), bh / (y1 - y0))
        self.ox = bx + (bw - self.s * (x1 - x0)) / 2 - self.s * x0
        self.oy = by + (bh - self.s * (y1 - y0)) / 2 - self.s * y0
        self.w, self.h = canvas

    def xy(self, lon, lat):
        return (self.ox + self.s * (np.asarray(lon, float) - LON0) * KX,
                self.oy + self.s * (LAT0 - np.asarray(lat, float)) * KY)

    def geom(self, g):
        return transform(lambda x, y: self.xy(x, y), g)


def path(g, tol=0.4) -> str:
    g = g.simplify(tol)
    out = []
    for p in getattr(g, "geoms", [g]):
        if p.is_empty or p.geom_type != "Polygon":
            continue
        for ring in [p.exterior, *p.interiors]:
            c = np.asarray(ring.coords)[:-1]
            out.append("M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in c) + "Z")
    return "".join(out)


def lines(g) -> str:
    out = []
    for ln in getattr(g, "geoms", [g]):
        if ln.is_empty or ln.geom_type != "LineString":
            continue
        out.append("M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in np.asarray(ln.coords)))
    return "".join(out)


def lake(f: Frame, city_px, clip=None) -> str:
    """Water east of the city: the city's eastern edge row by row, then the Indiana shore."""
    south_y = float(f.xy(*SHORE_SOUTH[0])[1])
    pts = []
    for y in np.arange(-10.0, south_y, 2.0):
        hit = city_px.intersection(LineString([(-1e4, y), (1e5, y)]))
        if not hit.is_empty:
            pts.append((hit.bounds[2], float(y)))
    shore = [tuple(float(v) for v in f.xy(lon, lat)) for lon, lat in SHORE_SOUTH]
    ring = [(f.w + 50, -50.0), (pts[0][0], -50.0), *pts, *shore, (f.w + 50, shore[-1][1])]
    water = Polygon(ring).buffer(0).intersection(box(*(clip or (-5, -5, f.w + 5, f.h + 5))))
    return path(water, 0.3)


def svg(w, h, parts) -> str:
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
            + "".join(parts) + "</svg>\n")


class City:
    def __init__(self, city):
        self.areas = load_areas(city)
        self.union = unary_union([a["geometry"] for a in self.areas])
        self.bounds = self.union.bounds

    def base(self, f: Frame, fills=None, water=True, edge=None, clip=None) -> list[str]:
        city_px = f.geom(self.union)
        parts = [f'<rect x="0" y="0" width="{f.w}" height="{f.h}" fill="{COL["land"]}"/>']
        if water:
            parts.append(f'<path d="{lake(f, city_px, clip)}" fill="{COL["lake"]}"/>')
        edge = edge or COL["edge"]
        for a in self.areas:
            fill = (fills or {}).get(a["area"], COL["city"])
            parts.append(f'<path d="{path(f.geom(a["geometry"]))}" fill="{fill}" stroke="{edge}" '
                         f'stroke-width="1" stroke-linejoin="round"/>')
        parts.append(f'<path d="{path(city_px)}" fill="none" stroke="{COL["outline"]}" stroke-width="1.5" '
                     f'stroke-linejoin="round"/>')
        return parts

    def frame(self, box_, canvas) -> Frame:
        return Frame(self.bounds, box_, canvas)


def dots(f, lon, lat, r, fill, stroke=None, sw=0.0) -> str:
    x, y = f.xy(lon, lat)
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    return (f'<g fill="{fill}"{s}>' + "".join(f'<circle cx="{a:.1f}" cy="{b:.1f}" r="{r}"/>' for a, b in zip(x, y))
            + "</g>")


def grid_leg(x, y) -> str:
    """A route drawn along the street grid: east-west first, then north-south (the router's metric)."""
    d = f"M{x[0]:.1f} {y[0]:.1f}"
    for i in range(1, len(x)):
        d += f"L{x[i]:.1f} {y[i - 1]:.1f}L{x[i]:.1f} {y[i]:.1f}"
    return d


def routes_svg(f, routes, sw=3.0, r=6.0) -> list[str]:
    out = []
    for _, g in routes.sort_values(["inspector", "seq"]).groupby("inspector"):
        x, y = f.xy(g["lon"], g["lat"])
        out.append(f'<path d="{grid_leg(x, y)}" fill="none" stroke="{COL["ink"]}" stroke-width="{sw}" '
                   f'stroke-linejoin="round" stroke-linecap="round"/>')
    req = routes[routes["kind"] != "rutynowa"]
    rut = routes[routes["kind"] == "rutynowa"]
    vul = rut[rut["facility_group"].isin(VULNERABLE)]
    oth = rut[~rut["facility_group"].isin(VULNERABLE)]
    out.append(dots(f, oth["lon"], oth["lat"], r, COL["white"], COL["ink"], sw * 0.8))
    out.append(dots(f, vul["lon"], vul["lat"], r, COL["blue"], COL["white"], sw * 0.6))
    out.append(dots(f, req["lon"], req["lat"], r + 1, COL["red"], COL["white"], sw * 0.6))
    return out


def plate_frame(c: City) -> Frame:
    return c.frame((70, 44, 840, 992), (1920, 1080))


LANDMARKS = {"ohare": (-87.9048, 41.9786), "loop": (-87.6298, 41.8837), "midway": (-87.7522, 41.7868),
             "lake": (-87.54, 41.93)}


def plan_maps(c: City, df, model, city, socio, facts):
    f0 = plate_frame(c)
    facts["landmarks"] = {k: [round(float(v)) for v in f0.xy(*ll)] for k, ll in LANDMARKS.items()}
    p = plan_day(df, model, city, EXAMPLE_DAY, EXAMPLE_TEAM, socio=socio)
    r, due, q = p.routes, p.due, p.queue
    f = plate_frame(c)
    # Problem: the day's choice set.
    vul = due[due["facility_group"].isin(VULNERABLE)]
    oth = due[~due["facility_group"].isin(VULNERABLE)]
    parts = c.base(f) + [dots(f, oth["lon"], oth["lat"], 2.1, COL["grey"]),
                         dots(f, vul["lon"], vul["lat"], 2.6, COL["blue"]),
                         dots(f, q["lon"], q["lat"], 7, COL["red"], COL["white"], 2)]
    (OUT / "due.svg").write_text(svg(f.w, f.h, parts))
    # Case and cover: the proposed routes over the faint choice set.
    parts = c.base(f) + [dots(f, due["lon"], due["lat"], 1.8, "#C9CED4")] + routes_svg(f, r)
    (OUT / "routes.svg").write_text(svg(f.w, f.h, parts))
    facts["day"] = {"due": len(due), "due_vulnerable": len(vul), "requests": len(q), "stops": len(r),
                    "routine": int((r["kind"] == "rutynowa").sum()), "km": round(p.km, 1),
                    "unassigned": len(p.unassigned), "inspectors": int(r["inspector"].nunique()),
                    "routine_vulnerable": int(((r["kind"] == "rutynowa") & r["facility_group"].isin(VULNERABLE)).sum())}
    zoom_map(c, r, facts)


def zoom_map(c: City, r, facts):
    score_ = r.groupby("inspector").apply(lambda g: (g["kind"].nunique() > 1) * 2
                                          + g["facility_group"].isin(VULNERABLE).any())
    who = int(score_.idxmax())
    g = r[r["inspector"] == who].sort_values("seq")
    bounds = (g["lon"].min(), g["lat"].min(), g["lon"].max(), g["lat"].max())
    W, H = 960, 1080
    f = Frame(bounds, (110, 250, 740, 600), (W, H))
    # Widen the bounds to the whole canvas so the grid and areas fill it.
    lon_l = LON0 + (0 - f.ox) / f.s / KX
    lon_r = LON0 + (W - f.ox) / f.s / KX
    lat_t = LAT0 - (0 - f.oy) / f.s / KY
    lat_b = LAT0 - (H - f.oy) / f.s / KY
    parts = c.base(f, water=False, edge="#C9CDD2")
    city_px = f.geom(c.union)
    street, labels = [], []
    ox, oy = STATE_MADISON
    for k in range(-12, 4):
        lon = ox + k * MILE_LON
        if lon_l < lon < lon_r:
            x = float(f.xy(lon, LAT0)[0])
            street.append(LineString([(x, 0), (x, H)]))
            name = STREETS_W.get(-k)
            if name:
                labels.append({"text": name, "kind": "street_ns", "x": round(x), "y": 0})
    for k in range(-16, 10):
        lat = oy + k * MILE_LAT
        if lat_b < lat < lat_t:
            y = float(f.xy(LON0, lat)[1])
            street.append(LineString([(0, y), (W, y)]))
            name = STREETS_S.get(-k) if k < 0 else STREETS_N.get(k)
            if name:
                labels.append({"text": name, "kind": "street_ew", "x": 0, "y": round(y)})
    grid = unary_union(street).intersection(city_px)
    parts.append(f'<path d="{lines(grid)}" fill="none" stroke="{COL["street"]}" stroke-width="7"/>')
    view = box(0, 0, W, H)
    for a in c.areas:
        pt = f.geom(a["geometry"]).intersection(view)
        if pt.is_empty or pt.area < 8000:
            continue
        rp = pt.representative_point()
        has_stop = bool(np.any([a["geometry"].contains(Point(lo, la)) for lo, la in zip(g["lon"], g["lat"])]))
        labels.append({"text": a["name"], "kind": "area", "x": round(rp.x), "y": round(rp.y), "has_stop": has_stop})
    x, y = f.xy(g["lon"], g["lat"])
    parts.append(f'<path d="{grid_leg(x, y)}" fill="none" stroke="{COL["ink"]}" stroke-width="5" '
                 f'stroke-linejoin="round" stroke-linecap="round"/>')
    stops, drawn = [], {}
    for (_, s), sx, sy in zip(g.iterrows(), x, y):
        fill = COL["red"] if s["kind"] != "rutynowa" else (COL["blue"] if s["facility_group"] in VULNERABLE else COL["ink"])
        drawn.setdefault((round(sx), round(sy)), []).append(fill)
        stops.append({"seq": int(s["seq"]), "x": round(float(sx)), "y": round(float(sy)), "eta": s["eta"],
                      "kind": s["kind"], "name": s["name"], "facility_type": s["facility_type"],
                      "group": s["facility_group"], "p_fail": None if pd.isna(s["p_fail"]) else round(float(s["p_fail"]), 3),
                      "priority": None if pd.isna(s["priority"]) else round(float(s["priority"]), 3),
                      "why": s["why"], "km_from_prev": round(float(s["km_from_prev"]), 1)})
    for (sx, sy), fills in drawn.items():
        r = 22 if len(fills) == 1 else 30
        parts.append(f'<circle cx="{sx}" cy="{sy}" r="{r}" fill="{fills[0]}" stroke="{COL["white"]}" stroke-width="4"/>')
    (OUT / "zoom.svg").write_text(svg(W, H, parts))
    facts["zoom"] = {"inspector": who, "size": [W, H], "stops": stops, "labels": labels,
                     "px_per_km": round(f.s, 1)}


def value_map(c: City, df, model, city, socio, facts):
    """Replay window: the routine visits of its first days in the city's order and in the system's."""
    rows = fairness.with_quintile(score(model, pool(df, WINDOW, DAYS), preferences()), socio)
    cap = routine_capacity(daily_load(df, rows, WINDOW, DAYS), 1.0)
    xy = xy_km(rows["lon"], rows["lat"], city.center_lat)
    balanced = fairness.balanced_order(rows["priority"].to_numpy(), rows["p_fail"].to_numpy(),
                                       rows["income_quintile"].to_numpy())
    days = {"city": assign(np.argsort(rows["actual_day"].to_numpy(), kind="stable"), cap),
            "system": route_days(rows, cap, RoutingConfig(), xy, balanced)}
    W, H, gap = 1000, 540, 40
    bw = (W - gap) / 2
    parts = []  # one panel per frame; the gaps stay transparent
    out = {}
    fail = rows["fail"].to_numpy() == 1
    vul = rows["facility_group"].isin(VULNERABLE).to_numpy()
    for i, (name, d) in enumerate(days.items()):
        x0 = i * (bw + gap)
        f = c.frame((x0, 0, bw, H), (W, H))
        parts.append(f'<rect x="{x0:.1f}" y="0" width="{bw:.1f}" height="{H}" fill="{COL["land"]}"/>')
        parts += c.base(f, clip=(x0, 0, x0 + bw, H))[1:]
        seen = d < FIRST_DAYS
        ok, bad, bad_v = rows[seen & ~fail], rows[seen & fail & ~vul], rows[seen & fail & vul]
        parts += [dots(f, ok["lon"], ok["lat"], 2.8, COL["grey"]),
                  dots(f, bad["lon"], bad["lat"], 4.6, COL["red"], COL["white"], 1.2),
                  dots(f, bad_v["lon"], bad_v["lat"], 4.6, COL["blue"], COL["white"], 1.2)]
        out[name] = {"visits": int(seen.sum()), "fails": int((seen & fail).sum()),
                     "fails_vulnerable": int((seen & fail & vul).sum())}
    (OUT / "value.svg").write_text(svg(W, H, parts))
    facts["value"] = {"window": WINDOW, "first_days": FIRST_DAYS, "capacity_first_days": int(cap[:FIRST_DAYS].sum()),
                      "window_fails": int(fail.sum()), **out, "size": [W, H], "gap": gap}


def weights_map(c: City, df, model, facts):
    rows = score(model, pool(df, WINDOW, DAYS))
    cap = routine_capacity(daily_load(df, rows, WINDOW, DAYS), 1.0)
    groups = preferences().groups
    show = {"tylko ryzyko": "risk", "domyślne (AHP)": "default", "wrażliwość najważniejsza": "vulnerability"}
    W, H, gap = 1664, 440, 48
    bw = (W - 2 * gap) / 3
    parts = []  # one panel per frame; the gaps stay transparent
    sens = pd.read_csv(Path(__file__).parents[1] / "z2" / "data" / "sensitivity.csv").set_index("profile")
    out = {}
    vul_all = rows["facility_group"].isin(VULNERABLE).to_numpy()
    for i, (name, key) in enumerate(show.items()):
        r = priority(rows, Preferences(profiles()[name], groups, 0.0, 0.0))
        day = assign(np.argsort(-r["priority"].to_numpy(), kind="stable"), cap)
        first = day < WEIGHT_DAYS
        x0 = i * (bw + gap)
        f = c.frame((x0, 0, bw, H), (W, H))
        parts.append(f'<rect x="{x0:.1f}" y="0" width="{bw:.1f}" height="{H}" fill="{COL["land"]}"/>')
        parts += c.base(f, clip=(x0, 0, x0 + bw, H))[1:]
        a, b = rows[first & ~vul_all], rows[first & vul_all]
        parts += [dots(f, a["lon"], a["lat"], 3.6, COL["ink"]), dots(f, b["lon"], b["lat"], 4.6, COL["blue"], COL["white"], 1.2)]
        out[key] = {"profile": name, "places": int(first.sum()), "vulnerable": int((first & vul_all).sum()),
                    "days_sooner": round(float(sens.loc[name, "days_sooner"]), 1),
                    "vulnerable_days_sooner": round(float(sens.loc[name, "high_impact_days_sooner"]), 1),
                    "weights": profiles()[name]}
    (OUT / "weights.svg").write_text(svg(W, H, parts))
    facts["weights"] = {"window": WINDOW, "first_days": WEIGHT_DAYS, **out, "size": [W, H], "gap": gap}


def income_map(c: City, socio, city, facts):
    q = dict(zip(socio["area"], socio["income_quintile"]))
    f = plate_frame(c)
    parts = c.base(f, fills={a: QUINT[int(v)] for a, v in q.items()}, edge=COL["white"])
    (OUT / "income.svg").write_text(svg(f.w, f.h, parts))
    res = load_results(city)["quintiles"]
    res = res[res["multiplier"] == 1.0]
    burden = res.groupby(["policy", "income_quintile"])["burden_ratio"].mean().unstack().round(2)
    facts["income"] = {"burden": {p: burden.loc[p].tolist() for p in burden.index},
                       "areas_per_quintile": pd.Series(q).value_counts().sort_index().tolist()}


def pilot_map(c: City, socio, facts):
    """An example of a stratified pilot: within each income quintile, half the areas get the system."""
    rng = np.random.default_rng(2026)
    pilot = {}
    for _, g in socio.groupby("income_quintile"):
        areas = rng.permutation(g["area"].to_numpy())
        for i, a in enumerate(areas):
            pilot[int(a)] = i % 2 == 0
    f = plate_frame(c)
    parts = c.base(f, fills={a: (COL["slate"] if v else COL["city"]) for a, v in pilot.items()})
    (OUT / "pilot.svg").write_text(svg(f.w, f.h, parts))
    facts["pilot"] = {"system": sum(pilot.values()), "control": len(pilot) - sum(pilot.values())}


def main() -> None:
    city = get_city()
    df, model, socio = load(city), load_model(city), load_socio(city)
    OUT.mkdir(parents=True, exist_ok=True)
    c = City(city)
    facts = {}
    plan_maps(c, df, model, city, socio, facts)
    print("plan maps done", flush=True)
    income_map(c, socio, city, facts)
    pilot_map(c, socio, facts)
    weights_map(c, df, model, facts)
    print("weights done", flush=True)
    value_map(c, df, model, city, socio, facts)
    (OUT / "facts.json").write_text(json.dumps(facts, ensure_ascii=False, indent=1, default=str))
    for p in sorted(OUT.glob("*.svg")):
        print(f"{p.name}: {p.stat().st_size / 1024:.0f} KB")


if __name__ == "__main__":
    main()
