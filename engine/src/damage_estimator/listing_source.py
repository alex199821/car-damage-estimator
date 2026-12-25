"""A car to assess, from its folder: listing.json, photos/ and, if there is one, drawings/.

    car = from_folder("data/cars/my_car")

Nothing else in the folder is opened: in learning_cars/ and final_test_cars/ the report and transcript next to the listing
hold the real damage, which is the answer. The listing's sale history and source are dropped too, because a live lot
does not have them.
"""
import csv
import json
import re
from pathlib import Path

ENGINE = Path(__file__).resolve().parents[2]
TEST_INDEX = ENGINE.parent / "final_test_cars" / "index.csv"
SECTIONS = ("identity", "auction", "condition")
IMAGE_TYPES = {".webp": "image/webp", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png"}


class NotAssessable(Exception):
    """The folder cannot be assessed as it is. The message says what to fix."""


def test_vins():
    if not TEST_INDEX.exists():
        return set()
    with TEST_INDEX.open() as f:
        return {row["vin"].upper() for row in csv.DictReader(f)}


def _by_number(path):
    """2.jpg before 10.jpg."""
    return [int(t) if t.isdigit() else t for t in re.split(r"(\d+)", path.name.lower())]


def photos_only(folder):
    """{"key", "photos"} of a car that has photos and no listing, for the checks that use nothing but the photos.
    A blind-test car is refused by the VIN in the photo names (auction sites put it there)."""
    folder = Path(folder).resolve()
    found = sorted((p for p in (folder / "photos").glob("*") if p.suffix.lower() in IMAGE_TYPES), key=_by_number)
    if not found:
        raise NotAssessable(f"No photos in {folder / 'photos'}.")
    if any(vin in p.name.upper() for vin in test_vins() for p in found):
        raise NotAssessable(f"{folder.name} is a blind-test car. Keep it for the final test.")
    return {"key": folder.name, "photos": found}


def from_folder(folder, blind_test=False):
    """{"key", "vin", "listing", "photos", "drawings"}. blind_test: allow a test car (the final test only).
    drawings: pictures of the undamaged model from drawings/, for the question about damage inside. Usually empty."""
    folder = Path(folder).resolve()
    path = folder / "listing.json"
    if not path.exists():
        raise NotAssessable(f"{folder} has no listing.json. Copy data/cars/_template and fill it in.")
    try:
        raw = json.loads(path.read_text())
    except json.JSONDecodeError as e:
        raise NotAssessable(f"{path} is not valid JSON: {e}") from e
    listing = {name: raw.get(name) or {} for name in SECTIONS}
    if not any(v not in (None, "") for part in listing.values() for v in part.values()):
        raise NotAssessable(f"{path} is empty. Fill in what the auction page says.")

    vin = str(listing["identity"].get("vin") or "").strip().upper() or None
    listing["identity"]["vin"] = vin
    if vin in test_vins() and not blind_test:
        raise NotAssessable(f"{folder.name} is a blind-test car. Keep it for the final test, so the score stays "
                            "honest. To run the final test, add --blind-test.")

    found, drawings = (sorted((p for p in (folder / name).glob("*") if not p.name.startswith(".")), key=_by_number)
                       for name in ("photos", "drawings"))
    unusable = [p.name for p in found + drawings if p.suffix.lower() not in IMAGE_TYPES]
    if unusable:
        raise NotAssessable(f"Use JPG, PNG or WebP pictures. Not usable: {', '.join(unusable)}")
    if not found:  # no exceptions: without photos there is nothing to assess (the owner, 22 Dec 2026)
        raise NotAssessable(f"No photos in {folder / 'photos'}. Save the auction photos there: damage is judged from "
                            "photos.")
    return {"key": folder.name, "vin": vin, "listing": listing, "photos": found, "drawings": drawings}
