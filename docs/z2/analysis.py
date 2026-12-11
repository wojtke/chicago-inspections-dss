"""Extra numbers for the Z2 report: weight sensitivity, a worked example day, a results check.

    uv run python docs/z2/analysis.py            # sensitivity + example -> docs/z2/data/
    uv run python docs/z2/analysis.py --check    # also re-run one replay window against results/

Sensitivity: the same replay as `insp evaluate` (five 60-day windows, full team), ordering the
routine visits by AHP priority alone (no balancing, no routing, so it is fast and isolates the
weights). Each weight profile is compared with the default one.
"""
import argparse
import re
from pathlib import Path

import numpy as np
import pandas as pd

from inspections.city import get_city
from inspections.data import load, load_socio
from inspections.evaluation import (DAYS, WINDOWS, assign, daily_load, evaluate_window, load_results, metrics,
                                    pool, routine_capacity)
from inspections.model import load_model
from inspections.pl import facility_pl, title_case
from inspections.planning import plan_day
from inspections.preferences import Preferences, preferences, priority
from inspections.routing import RoutingConfig

OUT = Path(__file__).parent / "data"
EXAMPLE_DAY = "2026-10-20"
EXAMPLE_TEAM = 13
FIRST_DAYS = 5  # "the first week" of a window: overlap = share of the default plan's places a profile keeps


def profiles() -> dict[str, dict[str, float]]:
    d = preferences().criteria
    return {
        "domyślne (AHP)": d,
        "tylko ryzyko": {"risk": 1.0, "vulnerability": 0.0, "overdue": 0.0},
        "równe wagi": {"risk": 1 / 3, "vulnerability": 1 / 3, "overdue": 1 / 3},
        "wrażliwość najważniejsza": {"risk": d["vulnerability"], "vulnerability": d["risk"], "overdue": d["overdue"]},
        "zaległość najważniejsza": {"risk": d["overdue"], "vulnerability": d["vulnerability"], "overdue": d["risk"]},
    }


def sensitivity(df, model, socio) -> pd.DataFrame:
    groups = preferences().groups
    out = []
    for start in WINDOWS:
        rows = pool(df, start, DAYS)
        rows["p_fail"] = model.predict_proba(rows)[:, 1]
        cap = routine_capacity(daily_load(df, rows, start, DAYS), 1.0)
        base = None
        for name, w in profiles().items():
            r = priority(rows, Preferences(w, groups, 0.0, 0.0))
            day = assign(np.argsort(-r["priority"].to_numpy(), kind="stable"), cap)
            first = set(np.flatnonzero(day < FIRST_DAYS))
            base = first if base is None else base
            out.append({"window": start, "profile": name, **{f"w_{k}": v for k, v in w.items()},
                        **metrics(r, [day], DAYS), "overlap": len(first & base) / max(len(base), 1)})
        print(f"sensitivity {start}: done", flush=True)
    return pd.DataFrame(out)


def example(df, model, city, socio) -> tuple[pd.DataFrame, dict]:
    p = plan_day(df, model, city, EXAMPLE_DAY, EXAMPLE_TEAM, socio=socio)
    r = p.routes
    # The inspector whose route best shows the mix: requests, routine visits, a vulnerable group.
    score = r.groupby("inspector").apply(lambda g: (g["kind"].nunique() > 1) * 2
                                         + g["facility_group"].isin(["children", "healthcare"]).any())
    who = int(score.idxmax())
    route = r[r["inspector"] == who][["seq", "eta", "kind", "name", "facility_type", "p_fail", "priority", "why",
                                      "km_from_prev"]]
    stats = {"due": len(p.due), "requests": len(p.queue), "stops": len(r), "routine": int((r["kind"] == "rutynowa").sum()),
             "km": p.km, "unassigned": len(p.unassigned), "inspector": who}
    return route, stats


def check(df, model, city, socio) -> None:
    stored = load_results(city)["summary"]
    start = WINDOWS[2]
    new = pd.DataFrame(evaluate_window(df, model, city, start, 1.0, preferences(), socio, RoutingConfig())["summary"])
    old = stored[(stored["window"] == start) & (stored["multiplier"] == 1.0)]
    cols = ["policy", "days_sooner", "high_impact_days_sooner", "fails_first_half", "km_per_visit"]
    print(old[cols].merge(new[cols], on="policy", suffixes=("_stored", "_now")).round(2).to_string(index=False))


def clean_name(s) -> str:
    s = " ".join(title_case(s).split())
    return re.sub(r"\bLlc\b", "LLC", s)


def latex(s) -> str:
    s = str(s)
    for a, b in [("\\", r"\textbackslash{}"), ("&", r"\&"), ("%", r"\%"), ("#", r"\#"), ("_", r"\_"), ("$", r"\$")]:
        s = s.replace(a, b)
    return s


def tex_number(x: float, digits: int = 1) -> str:
    return f"{x:.{digits}f}".replace(".", ",")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    city = get_city()
    df, model, socio = load(city), load_model(city), load_socio(city)
    OUT.mkdir(parents=True, exist_ok=True)
    if args.check:
        check(df, model, city, socio)

    sens = sensitivity(df, model, socio)
    sens.to_csv(OUT / "sensitivity_windows.csv", index=False)
    mean = sens.groupby("profile", sort=False).mean(numeric_only=True).reset_index()
    mean.to_csv(OUT / "sensitivity.csv", index=False)
    print(mean.round(3).to_string(index=False))

    route, st = example(df, model, city, socio)
    route.to_csv(OUT / "example_route.csv", index=False)
    print(st)
    print(route.to_string(index=False))

    m = mean.set_index("profile")
    lines = ["% Generated by docs/z2/analysis.py; do not edit by hand.",
             rf"\newcommand{{\ExDay}}{{{pd.Timestamp(EXAMPLE_DAY):%d.%m.%Y}}}",
             rf"\newcommand{{\ExTeam}}{{{EXAMPLE_TEAM}}}",
             rf"\newcommand{{\ExDue}}{{{st['due']:,}}}".replace(",", "\\,"),
             rf"\newcommand{{\ExRequests}}{{{st['requests']}}}",
             rf"\newcommand{{\ExStops}}{{{st['stops']}}}",
             rf"\newcommand{{\ExRoutine}}{{{st['routine']}}}",
             rf"\newcommand{{\ExKm}}{{{st['km']:.0f}}}",
             rf"\newcommand{{\ExUnassigned}}{{{st['unassigned']}}}",
             rf"\newcommand{{\ExInspector}}{{{st['inspector']}}}"]
    risk, default = m.loc["tylko ryzyko"], m.loc["domyślne (AHP)"]
    lines += [rf"\newcommand{{\SensLossDays}}{{{tex_number(risk.days_sooner - default.days_sooner)}}}",
              rf"\newcommand{{\SensGainHigh}}{{{tex_number(default.high_impact_days_sooner - risk.high_impact_days_sooner)}}}"]
    for key, name in [("Def", "domyślne (AHP)"), ("Risk", "tylko ryzyko"), ("Equal", "równe wagi"),
                      ("Vuln", "wrażliwość najważniejsza"), ("Over", "zaległość najważniejsza")]:
        lines += [rf"\newcommand{{\Sens{key}Days}}{{{tex_number(m.loc[name, 'days_sooner'])}}}",
                  rf"\newcommand{{\Sens{key}High}}{{{tex_number(m.loc[name, 'high_impact_days_sooner'])}}}",
                  rf"\newcommand{{\Sens{key}Overlap}}{{{m.loc[name, 'overlap'] * 100:.0f}}}"]
    (OUT / "z2numbers.tex").write_text("\n".join(lines) + "\n")

    rows = [f"{name} & {tex_number(r.w_risk, 2)} & {tex_number(r.w_vulnerability, 2)} & {tex_number(r.w_overdue, 2)} & "
            f"{tex_number(r.days_sooner)} & {tex_number(r.high_impact_days_sooner)} & {r.overlap * 100:.0f}\\% \\\\"
            for name, r in m.iterrows()]
    (OUT / "sensitivity_rows.tex").write_text("\n".join(rows) + "\n")
    kind = {"zgłoszenie": "obowiązkowa", "rutynowa": "rutynowa"}
    ex = [f"{r.eta} & {kind.get(r.kind, r.kind)} & {latex(clean_name(r.name))} ({latex(facility_pl(r.facility_type))}) & "
          f"{latex(r.why)} \\\\" for r in route.itertuples()]
    (OUT / "example_rows.tex").write_text("\n".join(ex) + "\n")
    print(f"-> {OUT}")


if __name__ == "__main__":
    main()
