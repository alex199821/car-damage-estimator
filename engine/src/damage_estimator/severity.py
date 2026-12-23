"""Light, moderate or heavy: the rule that sorted the 115 training and test cars.

Keep it unchanged, or the AI's severity can no longer be compared with the one in report.json.
"""
import re

STRUCTURE = re.compile(
    r"\b(frame|rails?|unibody|aprons?|strut tower|shock tower|pillars?|rocker panel|subframe|cradle|crossmember|"
    r"tub|inner structure|body structure|inner quarter|quarter panels?|roof(?: panel| inner structure| side section)?)\b",
    re.I)
NOT_STRUCTURE = re.compile(r"trim|molding|glass|cover|antenna|rack|clip|liner|cap|skirt|reinforcement", re.I)
POWERTRAIN = re.compile(r"\b(engine|motor|transmission|gearbox|transaxle|high voltage battery|hv battery|battery pack|"
                        r"differential|axle)\b", re.I)


def severity(parts, airbags, rollover):
    """parts: [{"part", "action"}], with "certainty" in the training and test reports."""
    replaced = sum(p["action"] == "replace" for p in parts)
    fixed = [p for p in parts if p["action"] in ("replace", "repair")]
    structural = any(STRUCTURE.search(p["part"]) and not NOT_STRUCTURE.search(p["part"])
                     and p.get("certainty", "confirmed") == "confirmed" for p in fixed)
    powertrain = any(POWERTRAIN.search(p["part"]) for p in fixed)
    if (structural and (airbags or replaced >= 8)) or replaced >= 12 or rollover:
        return "heavy"
    if replaced <= 5 and not (structural or airbags or powertrain):
        return "light"
    return "moderate"
