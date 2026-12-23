"""What usually breaks behind a wheel that was hit, for the wheel warning (big_warnings.py). No AI and no cost.

    uv run python -m damage_estimator.behind_wheel     # writes data/behind_wheel.json from learning_cars

The owner's idea (23 Dec 2026): "something behind this wheel is broken" cannot be priced, "usually 2 of these 5 parts" can.
Counted from the damage reports of learning cars whose whole repair was filmed. The 8 test cars are left out, or the test
would check the list against its own source. Being tried: not part of the normal way yet.
"""
import csv
import json
import re

from damage_estimator.listing_source import ENGINE
from damage_estimator.score import LEARNING

FILE = ENGINE / "data" / "behind_wheel.json"
TEST_CARS = ("car_118", "car_188", "car_197", "car_249", "car_253", "car_262", "car_274", "car_355",
             "car_355b")  # filmed in the same videos as car_355
KINDS = {"drive shaft": r"\baxle", "arm": r"\barms?\b", "spring or shock": r"\bstrut|shock absorber|\bshock\b|\bsprings?\b",
         "hub part": r"knuckle|\bhub\b|wheel bearing", "steering rod": r"tie rod|steering rack"}
NOT_THESE = re.compile(r"sensor|wiring|tower|bracket|hood|tailgate|trunk|gas|armrest", re.I)
DRIVEN = {"front": ("front",), "rear": ("rear",), "all": ("front", "rear"), "4": ("front", "rear"), "four": ("front", "rear")}


def kinds_of(name):
    """The kinds of part a name stands for: "control arm and tie rod" is two."""
    return set() if NOT_THESE.search(name) else {k for k, words in KINDS.items() if re.search(words, name, re.I)}


def broken_in(report):
    """The kinds that a crash really broke on a car."""
    return {k for p in report["hidden_damage"] if p["certainty"] == "confirmed" and p["cause"] == "collision"
            for k in kinds_of(p["part"])}


def build(left_out=TEST_CARS):
    with (LEARNING / "index.csv").open() as f:
        rows = [r for r in csv.DictReader(f) if r["car_id"] not in left_out and r["coverage"] == "full"]
    found = {r["car_id"]: broken_in(json.loads((LEARNING / r["folder"] / "report.json").read_text())) for r in rows}
    found = {car: kinds for car, kinds in found.items() if kinds}  # a wheel hit without damage behind it is not counted
    return {"cars": len(found), "broken": {k: sum(k in kinds for kinds in found.values()) for k in KINDS},
            "cars_used": sorted(found), "cars_left_out": list(left_out)}


def usual(where, drive, counts):
    """{"about": 2, "parts": [...]} for one place of a wheel warning ("front right"), the most frequent part first.
    drive: the listing's word ("Front wheel drive") or None. A part that this wheel does not have is left out."""
    end = next((e for e in ("front", "rear") if e in where), None)
    driven = next((ends for word, ends in DRIVEN.items() if (drive or "").lower().startswith(word)), ("front", "rear"))
    has = [k for k in KINDS if not (end and k == "drive shaft" and end not in driven) and not (end == "rear" and k == "steering rod")]
    has = sorted((k for k in has if counts["broken"][k]), key=lambda k: -counts["broken"][k])
    return {"about": max(1, round(sum(counts["broken"][k] for k in has) / counts["cars"])), "parts": has}


if __name__ == "__main__":
    made = build()
    FILE.write_text(json.dumps(made, indent=1))
    print(json.dumps(made, indent=1))
