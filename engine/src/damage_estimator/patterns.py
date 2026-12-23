"""What was really found behind an impact on earlier cars, as hints for hidden damage. No model calls.

    uv run python -m damage_estimator.patterns     # writes data/damage_patterns.json from learning_cars

Counted from the damage reports of learning cars whose repair was filmed. The cars we test on are left out, or the AI
would be told their answers. Being tried (the owner's idea, 22 Dec 2026).
"""
import csv
import json
import re
from collections import Counter

from damage_estimator.areas import areas_of
from damage_estimator.listing_source import ENGINE
from damage_estimator.score import LEARNING, NO_AIRBAG, SECTIONS

FILE = ENGINE / "data" / "damage_patterns.json"
TESTED_ON = ("car_003", "car_007", "car_078", "car_176", "car_177",
             "car_118", "car_188", "car_197", "car_249", "car_253", "car_262", "car_270", "car_273", "car_274", "car_355",
             "car_355b")  # filmed in the same videos as car_355
MIN_CARS, MIN_SHARE = 3, 0.25

# What a buyer can see, and the areas that are no news once it is seen
SIGNS = {
    "the front was hit": {"front bumper", "headlights", "hood", "fenders"},
    "a side was hit": {"doors", "side and quarter panels", "fenders", "mirrors", "rocker panel"},
    "the rear was hit": {"rear bumper", "tail lights", "trunk lid", "side and quarter panels"},
    "a wheel or tire is damaged": {"wheels", "tires"},
    "an airbag deployed": {"airbags"},
}
OUTSIDE = set().union(*SIGNS.values()) | {"glass", "roof", "trim"}


def signs_of(report, areas):
    zones = " ".join(report["impact_zones"]).lower()
    bags = report["airbags"] or "unknown"
    found = {"the front was hit": "front" in zones, "a side was hit": bool(re.search(r"side|quarter|door", zones)),
             "the rear was hit": "rear" in zones, "a wheel or tire is damaged": bool(areas & {"wheels", "tires"}),
             "an airbag deployed": bool(re.search("deployed", bags, re.I)) and "airbags" in areas
             and not NO_AIRBAG.search(bags)}
    return [sign for sign, true in found.items() if true]


def build(left_out=TESTED_ON):
    cars, used = Counter(), []
    behind = {sign: Counter() for sign in SIGNS}
    with (LEARNING / "index.csv").open() as f:
        rows = [r for r in csv.DictReader(f) if r["car_id"] not in left_out and r["coverage"] in ("full", "partial")]
    for row in rows:
        report = json.loads((LEARNING / row["folder"] / "report.json").read_text())
        used.append(row["car_id"])
        if not re.search(r"collision|sideswipe|slid|hit", report["loss_type"], re.I):
            continue  # flood, theft and fire: too few cars to say anything
        areas = {a for s in SECTIONS for p in report[s] if p["certainty"] == "confirmed" and p["action"] != "none"
                 and p["cause"] in ("collision", "unknown") for a in areas_of(p["part"], p.get("position"))}
        for sign in signs_of(report, areas):
            cars[sign] += 1
            behind[sign].update(areas - OUTSIDE - SIGNS[sign])
    signs = [{"sign": sign, "cars": cars[sign], "also_damaged": {
        a: n for a, n in behind[sign].most_common() if n >= MIN_CARS and n / cars[sign] >= MIN_SHARE}} for sign in SIGNS]
    return {"cars_used": used, "cars_left_out": list(left_out), "signs": signs}


def as_text(patterns):
    """The patterns for the prompt."""
    return "\n".join(f"- When {s['sign']} ({s['cars']} cars): " + ", ".join(
        f"{area} {n} of {s['cars']}" for area, n in s["also_damaged"].items()) for s in patterns["signs"])


if __name__ == "__main__":
    made = build()
    FILE.write_text(json.dumps(made, indent=1))
    print(f"{len(made['cars_used'])} cars used, left out: {', '.join(made['cars_left_out'])}\n{as_text(made)}")
