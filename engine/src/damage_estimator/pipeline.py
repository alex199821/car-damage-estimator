"""One car at a time: the listing, VIN and photos in, the damage assessment out.

run_one(car, model): car from listing_source.from_folder, model from model.get_model. The normal way is four requests: read
the photos, list the damage, guess what is broken inside, check the finished list. The final blind test must run this same
function, so that it measures what a customer gets.
"""
import time

import httpx

from damage_estimator import assessor, big_warnings, hidden_check, missing, one_by_one, photos, possible, second_look, split, vin, workshop

FEW_PHOTOS = 8  # auction listings have 10 to 20


def vin_facts_of(car, warnings):
    if not vin.usable(car["vin"]):
        warnings.append("No usable 17-character VIN, so no factory facts were looked up.")
        return None
    try:
        facts = vin.decode(car["vin"])
    except (httpx.HTTPError, ValueError, KeyError, IndexError) as e:
        warnings.append(f"The VIN lookup failed ({type(e).__name__}), so no factory facts were used.")
        return None
    warnings += vin.conflicts(car["listing"], facts)
    return facts


def run_one(car, model, in_two_steps=False, patterns=None, check_hidden=False, closer_look=False,
            each_photo_alone=False, with_collage=False, inside=True, look_again=True, add_missing=False):
    """The normal way (since 23 Dec 2026):
    inside: a second list, damage inside that a visible sign points to, and the seat belts when an airbag has fired
    (possible.py).
    look_again: the finished list goes back with the photos, and wrong entries are crossed out (second_look.py).
    Being tried, off unless asked for:
    add_missing: go around the car once more for damage outside and in the cabin that the list lacks (missing.py).
    in_two_steps: ask for visible and hidden damage separately (split.py).
    patterns: hints from earlier cars (patterns.py).
    check_hidden: a clear answer for four systems first (hidden_check.py).
    closer_look: the photo reading also gets enlarged sections (photos.closer).
    each_photo_alone: one request per photo first, then all together (one_by_one.py).
    with_collage: the photos as always, plus all of them side by side in one picture (photos.collage)."""
    started, warnings, usage = time.time(), [], {}
    facts = vin_facts_of(car, warnings)
    images = photos.content(car["photos"]) + (photos.collage(car["photos"]) if with_collage else [])
    if len(car["photos"]) < FEW_PHOTOS:
        warnings.append(f"Only {len(car['photos'])} photos: damage they do not show can be missed.")
    if each_photo_alone:
        reading = one_by_one.read(car["photos"], model, usage)
    elif closer_look:
        reading = photos.read(photos.closer(car["photos"]), model, usage, enlarged=True)
    else:
        reading = photos.read(images, model, usage)
    if each_photo_alone:
        found = one_by_one.assess(car["listing"], facts, reading, images, model, usage)
    elif in_two_steps:
        found = split.assess(car["listing"], facts, reading, images, model, usage)
    elif check_hidden:
        found = hidden_check.assess(car["listing"], facts, reading, images, model, usage)
    else:
        found = assessor.assess(car["listing"], facts, reading, images, model, usage, patterns)

    numbers = set(range(1, len(car["photos"]) + 1))
    parts = [p.model_dump() for p in found.parts]
    second = {}
    if inside:
        second["possible"] = [p.model_dump() for p in possible.find(parts, car["listing"], facts, reading.model_dump(),
                                                                    images, model, usage, car["drawings"])]
    for p in parts:
        if set(p["photos"]) - numbers:
            warnings.append(f"{p['part']}: cites photos that do not exist {sorted(set(p['photos']) - numbers)}.")
            p["photos"] = [n for n in p["photos"] if n in numbers]
        p["certainty"] = "confirmed" if p["confidence"] == "seen" else "suspected"  # report.json's word
    if look_again:
        warnings += second_look.take(parts, second.get("possible", []), images, model, usage)
    if add_missing:
        added, second["walk"] = missing.find(parts, images, model, usage)
        parts += added
    if inside:
        second["possible"] = possible.with_belts(parts, second["possible"])
    skipped = numbers - {n.photo for n in reading.notes}
    if skipped:
        warnings.append(f"The AI wrote no note for photos {sorted(skipped)}.")

    return {"key": car["key"], "vin": car["vin"], "vehicle": car["listing"]["identity"].get("title"),
            "airbags": reading.airbags.model_dump(), **found.model_dump(), "parts": parts, **second,
            "workshop": workshop.decide(parts),
            "big_warnings": big_warnings.find(parts, second.get("possible", [])),
            "photo_reading": reading.model_dump(),
            "photo_files": {n: p.name for n, p in enumerate(car["photos"], 1)}, "warnings": warnings,
            "model": getattr(model, "model", None), "usage": usage, "seconds": round(time.time() - started)}
