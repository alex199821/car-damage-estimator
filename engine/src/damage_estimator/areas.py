"""Parts put together into areas of the car, so that two damage lists can be compared.

One list says "front end panels", another names the bumper cover, both grilles and six brackets. Counted part by part the
second looks far worse. Both go through the same grouping here before they are counted or compared.
"""
import re

# The first pattern that fits wins, so the narrow ones come first. {end} becomes front or rear.
AREAS = [(name, re.compile(pattern, re.I)) for name, pattern in (
    ("airbag module", r"(airbag|srs|restraint).*(module|computer|unit)|clock ?spring"),
    ("crash sensors", r"(crash|impact) sensor"),
    ("airbags", r"airbag"),
    ("seat belts", r"seat ?belt|pretensioner"),
    ("driver aids", r"radar|blind spot|camera|parking sensor|distance sensor"),
    ("fuse box", r"\bfuses?\b"),
    ("wiring", r"wiring|harness|connector"),
    ("high voltage battery", r"high voltage|hv battery|battery pack|hybrid battery"),
    ("battery and keys", r"battery|\bkeys?\b(?! module)"),
    ("modules", r"module|computer|\becu\b"),
    ("grille shutter", r"shutter"),
    ("{end} crash bar", r"reinforcement bar|bumper reinforcement|crash bar|impact bar|bumper beam"),
    ("radiator support", r"radiator (core )?(support|frame)|core support|tie bar|front radiator support"),
    ("condenser", r"condenser"),
    ("extra radiators", r"(auxiliary|extra|inverter).*(radiator|cooler)"),
    ("hoses and pumps", r"hose|coolant (pipe|tank)|cooling pipe|water pump|a/?c .*lines?|refrigerant"),
    ("radiator and fans", r"radiator(?!.*(cover|shield))|cooling fan|fan (shroud|assembly)|intercooler|cooler"),
    ("trim", r"(frunk|trunk|cargo|luggage).*liner|apron cover|frunk .*apron"),  # carpet and plastic covers, not wheel liners or frame
    ("liners and shields", r"liner(?!.*head)(?<!headliner)|splash|undertray|sight shield|underbody (shield|aero)|under ?cover"),
    ("headliner", r"headliner"),
    ("trim", r"trim|molding|moulding|cladding|flare|bezel|garnish|applique|console|glove ?box|kick panel|speaker|scuff"
             r"|shroud|column|sun visor|engine cover|air (cleaner|filter)|air box|intake|skirt|weatherstrip"),
    ("headlights", r"head ?light|headlamp|running lamp"),
    ("tail lights", r"tail ?light"),
    ("mirrors", r"mirror"),
    ("wipers", r"wiper"),
    ("glass", r"windshield(?! (pillar|washer))|window (?!motor|regulator)|glass|sunroof"),
    ("tires", r"\btires?\b"),
    ("suspension", r"(control|trailing) arm|knuckle|strut(?! tower)|shock absorber|tie rod|suspension|ball joint|sway|toe link"
                   r"|radius rod|bearing|steering (rack|gear|linkage)"),
    ("axles", r"axle|driveshaft|differential"),
    ("wheels", r"(?<!steering )\bwheels?\b(?! (arch|liner|opening|speed))"),
    ("pillars", r"pillar"),
    ("frame", r"\bframe\b|\brails?\b|subframe|apron|strut tower|crossmember|cab mount"),
    ("rocker panel", r"rocker|door sill|side sill"),
    ("roof", r"\broof\b"),
    ("cab corner", r"cab corner"),
    ("floor", r"floor pan"),
    ("side and quarter panels", r"quarter|bed ?side|side panel|\bbed\b"),
    ("rear body panel", r"rear (inner )?(body )?panel"),
    ("fenders", r"fender"),
    ("hood", r"\bhood\b"),
    ("doors", r"\bdoors?\b|window (motor|regulator)"),
    ("trunk lid", r"tailgate|liftgate|trunk"),
    ("{end} bumper", r"bumper|grille|emblem|valance|fog light|license plate|front end"),
    ("seats", r"seat"),
    ("engine and gearbox", r"engine|transmission|gearbox|\boil\b"),
    ("trim", r"dash|panel|cover"),
    ("cabin", r"cabin|carpet|interior|floor mat"),
)]


def areas_of(part, position=""):
    """The areas one entry covers: "radiator, fan and condenser" is two. An unknown part is an area of its own."""
    end = "rear" if re.search(r"rear|back", f"{part} {position or ''}", re.I) else "front"
    found = []
    for piece in re.split(r",|\band\b", part):
        name = next((n for n, pattern in AREAS if pattern.search(piece)), None)
        if name:
            found.append(name.format(end=end))
    return list(dict.fromkeys(found)) or [part.strip().lower()]
