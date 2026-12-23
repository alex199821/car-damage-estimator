"""What the VIN says the car was built with, from the free US government decoder (NHTSA vPIC)."""
import json
import re
from pathlib import Path

import httpx

CACHE = Path(__file__).resolve().parents[2] / "data" / "vin_facts"  # a VIN is looked up once
URL = "https://vpic.nhtsa.dot.gov/api/vehicles/decodevinvalues/{}?format=json"
FIELDS = """Make Model ModelYear Trim Trim2 Series Series2 BodyClass Doors DriveType EngineModel EngineCylinders
DisplacementL EngineHP Turbo FuelTypePrimary FuelTypeSecondary ElectrificationLevel BatteryKWh TransmissionStyle
AirBagLocFront AirBagLocSide AirBagLocCurtain AirBagLocKnee AirBagLocSeatCushion Pretensioner AdaptiveCruiseControl
ForwardCollisionWarning CIB LaneKeepSystem BlindSpotMon RearCrossTrafficAlert ParkAssist RearVisibilitySystem
LowerBeamHeadlampLightSource AdaptiveDrivingBeam PlantCountry ErrorText""".split()


def usable(vin):
    """17 characters. A live Copart page hides the last ones: write them as * and the decoder still reads the rest."""
    return bool(re.fullmatch(r"[A-HJ-NPR-Z0-9*]{17}", vin or ""))


def decode(vin):
    """{"Make": "NISSAN", "AirBagLocKnee": ...}: the filled-in facts only."""
    saved = CACHE / f"{vin.replace('*', '_')}.json"
    if saved.exists():
        return json.loads(saved.read_text())
    r = httpx.get(URL.format(vin), timeout=20)
    r.raise_for_status()
    row = r.json()["Results"][0]
    facts = {k: row[k] for k in FIELDS if row.get(k) and row[k] != "Not Applicable"}
    CACHE.mkdir(parents=True, exist_ok=True)
    saved.write_text(json.dumps(facts, indent=1))
    return facts


def conflicts(listing, facts):
    """Where the listing and the VIN disagree: often a wrong VIN or a wrong listing."""
    car, found = listing["identity"], []
    if car.get("year") and facts.get("ModelYear") and facts["ModelYear"] != str(car["year"]):
        found.append(f"The listing says {car['year']}, the VIN says {facts['ModelYear']}.")
    title = str(car.get("title") or car.get("make") or "").lower()
    if title and facts.get("Make") and facts["Make"].lower() not in title:
        found.append(f"The listing says '{title}', the VIN says {facts['Make']}.")
    return found
