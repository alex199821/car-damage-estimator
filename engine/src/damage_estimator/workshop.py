"""Before buying: does this car need the Frame Straightening Machine, a welder, or neither? Yes or no, what for and why.

The owner's rule (23 Dec 2026): "have it checked" is no answer. The buyer has to know before ordering, because the waiting
lines are months long. Asking Gemini directly did not help (body_metal.py). So Gemini names the damage it sees, as always,
and the rules here do the deciding. No request, no cost.

A crooked wheel says nothing about the machine. The owner doubted it, and the learning cars agree: the body was bent on 6 of 13
crash cars with broken parts behind a wheel, and on 6 of 14 without.
"""
import re

from damage_estimator.big_warnings import corner
from damage_estimator.report import looked

WELDED = re.compile(r"quarter|\brocker|\bsills?\b|\broof\b|pillar|\bfloor|rear (body|end|lower) panel|\brails?\b|\bapron|"
                    r"wheelhouse", re.I)
NOT_WELDED = re.compile(r"trim|liner|lining|headliner|molding|airbag|glass|window|\bmat\b|carpet|cover|roof rail|roof rack|seat|"
                        r"bumper|sensor|camera|vent|door|sunroof", re.I)
CARRIES = re.compile(r"\brails?\b|pillar|\bapron", re.I)  # the skeleton of the car: bent, it has to be pulled straight


def _unique(items):
    return list(dict.fromkeys(items))


def _place(p):
    return " ".join(filter(None, corner(p))) or p["position"]


def _damage(p):
    photos = f" (photo{'s' if len(p['photos']) > 1 else ''} {', '.join(map(str, p['photos']))})" if p["photos"] else ""
    return f"{p['part']} {p['damage']}{photos}"


def _answer(items, job, no):
    """no: the reason for a no."""
    names = _unique(p["part"] for p in items)
    return {"answer": "yes" if items else "no", "where": _unique(map(_place, items)), "parts": names,
            "what_for": f"{job}: {', '.join(names)}" if items else "", "why": "; ".join(map(_damage, items)) if items else no}


def decide(parts):
    """{"frame_straightening_machine": {...}, "welder": {...}}, each {"answer": "yes" or "no", "where", "parts", "what_for", "why"}.
    parts: dicts as in assessment.json. Only what a photo shows counts, and nothing that the second look doubted."""
    metal = [p for p in parts if p["confidence"] == "seen" and looked(p) == "keep" and WELDED.search(p["part"])
             and not NOT_WELDED.search(p["part"])]
    return {"frame_straightening_machine": _answer([p for p in metal if CARRIES.search(p["part"])], "Pull straight",
                                                   "No photo shows a bent frame rail, pillar or other part of the car's skeleton"),
            "welder": _answer([p for p in metal if p["action"] == "replace"], "Cut out and weld in new",
                              "No photo shows a welded panel that has to be replaced")}
