"""Compare assessments with the real damage, for learning cars only. No model calls, no cost.

    uv run python -m damage_estimator.score                       # everything in data/assessments
    uv run python -m damage_estimator.score data/assessments_by_model/gemini-4-hydrogen

Both lists are first put together into areas (areas.py). A real list holds only what the video says or shows, so an area
that only the AI names is extra, not wrong. Extras were checked by eye against the photos (data/photo_check.json): really
damaged, wrong, or not to be settled. What the video calls fine is wrong too.
"""
import argparse
import csv
import json
import re
from pathlib import Path

from damage_estimator.areas import areas_of
from damage_estimator.listing_source import ENGINE
from damage_estimator.report import named as named_parts

LEARNING = ENGINE.parent / "learning_cars"
PHOTO_CHECK = ENGINE / "data" / "photo_check.json"
SECTIONS = {"external_damage": "outside", "cabin_damage": "cabin", "hidden_damage": "hidden"}
NO_AIRBAG = re.compile(r"^(not deployed|not mentioned|no deployment|none|no airbags|not checked)", re.I)


# The systems of hidden_check.py, as the words that report.json uses for their parts. Bolt-on radiator supports, trim and
# the airbag module are left out: they say nothing about the car underneath.
SYSTEMS = {
    "suspension_and_steering": r"control arm|knuckle|strut\b(?! wiring)|tie rod|suspension|axle|sway bar|alignment|leaf spring",
    "frame_and_body_structure": r"\bframe\b(?! \(|.*radiator)|\brails?\b|subframe|structure|rear panel|body metal|cab corner"
                                r"|apron|pillar(?!.* trim)|floor pan\b|rocker",
    "engine_and_gearbox": r"engine(?! bay)|valve cover|timing cover|transmission|gearbox|\boil\b",
    "electronics": r"wiring|connector|computer|(?<!airbag control )module|battery|fuse|center screen",
}


def systems(assessment, report):
    """{system: (really damaged, the AI's verdict)}, for an assessment made with hidden_check."""
    hurt = [p["part"] for s in SECTIONS for p in report[s]
            if p["certainty"] == "confirmed" and p["action"] != "none" and p["cause"] != "wear"]
    return {name: (any(re.search(words, part, re.I) and not re.search("airbag", part, re.I) for part in hurt),
                   assessment["systems"][name]["verdict"]) for name, words in SYSTEMS.items()}


def compare(assessment, report, checked=None):
    """What was found, missed and wrong. Suspected damage in the report is no answer to check against."""
    real = {}
    for section, name in SECTIONS.items():
        for p in report[section]:
            if p["certainty"] == "confirmed" and p["action"] != "none":
                for area in areas_of(p["part"], p.get("position")):
                    real.setdefault(area, name)
    doubted = {a for s in SECTIONS for p in report[s] for a in areas_of(p["part"], p.get("position"))} - set(real)
    named = {a for p in named_parts(assessment) if p.get("confidence") != "possible"
             for a in areas_of(p["part"], p["position"])}
    fine = {a: text for text in report.get("confirmed_undamaged") or []
            if "polarity" not in text.lower() for a in areas_of(text)}

    said, words = assessment["airbags"]["status"], report["airbags"] or "unknown"
    if words.lower().startswith("unknown"):
        airbags = "not known"
    elif said == "cannot_tell":
        airbags = "cannot tell"
    else:
        airbags = "right" if (said == "deployed") == (not NO_AIRBAG.search(words)) else "WRONG"
    extra, checked = named - set(real) - doubted - set(fine), checked or {}
    shown, wrong = extra & set(checked.get("real", [])), extra & set(checked.get("wrong", []))
    return {"real": real, "found": sorted(set(real) & named), "missed": sorted(set(real) - named),
            "extra": sorted(extra - shown - wrong), "real, seen in the photos": sorted(shown),
            "wrong, seen in the photos": sorted(wrong),
            "disproved": sorted(f"{a} (video: {fine[a]} fine)" for a in named & set(fine) - set(real)),
            "airbags": airbags}


def load(folder):
    """{car: its comparison}. A car outside learning_cars is skipped: test reports are never opened here."""
    with (LEARNING / "index.csv").open() as f:
        learning = {row["folder"] for row in csv.DictReader(f)}
    checks = json.loads(PHOTO_CHECK.read_text()) if PHOTO_CHECK.exists() else {}
    out = {}
    for path in sorted(Path(folder).glob("*/assessment.json")):
        a = json.loads(path.read_text())
        if a["key"] in learning:
            report = json.loads((LEARNING / a["key"] / "report.json").read_text())
            out[a["key"]] = compare(a, report, checks.get("_".join(a["key"].split("_")[:2])))
            out[a["key"]]["systems"] = systems(a, report) if a.get("systems") else {}
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(prog="damage_estimator.score", description="Compare assessments with the real damage.")
    ap.add_argument("folder", nargs="?", default=ENGINE / "data" / "assessments")
    cars = load(ap.parse_args(argv).folder)
    if not cars:
        print("No assessed learning cars there.")
        return 1
    for car, c in cars.items():
        print(f"\n{car}: found {len(c['found'])} of {len(c['real'])} areas, airbags {c['airbags']}")
        for name in ("missed", "real, seen in the photos", "wrong, seen in the photos", "disproved", "extra"):
            print(f"  {name}: {', '.join(c[name]) or '-'}")
        for name, (hurt, verdict) in c["systems"].items():
            print(f"  {name}: {verdict}, really {'DAMAGED' if hurt else 'nothing reported'}")
    rows = list(cars.values())
    print(f"\nALL {len(rows)} CARS")
    for name in SECTIONS.values():
        real = [(c, a) for c in rows for a, where in c["real"].items() if where == name]
        print(f"  {name}: {sum(a in c['found'] for c, a in real)} of {len(real)} areas found")
    print(f"  total: {sum(len(c['found']) for c in rows)} of {sum(len(c['real']) for c in rows)}")
    print(f"  airbags wrong: {sum(c['airbags'] == 'WRONG' for c in rows)}")
    n = {k: sum(len(c[k]) for c in rows) for k in ("found", "real, seen in the photos", "wrong, seen in the photos",
                                                    "disproved", "extra")}
    print(f"  of {sum(n.values())} areas named: {n['found'] + n['real, seen in the photos']} really damaged, "
          f"{n['disproved'] + n['wrong, seen in the photos']} wrong, {n['extra']} cannot be settled")
    for name in SYSTEMS if any(c["systems"] for c in rows) else ():
        said = {hurt: [c["systems"][name][1] for c in rows if c["systems"] and c["systems"][name][0] == hurt]
                for hurt in (True, False)}
        print(f"  {name}: damaged on {len(said[True])} cars: {said[True].count('likely_damaged')} likely, "
              f"{said[True].count('possible')} possible, {said[True].count('no_sign')} missed. Nothing reported on "
              f"{len(said[False])}: {said[False].count('likely_damaged')} false alarms")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
