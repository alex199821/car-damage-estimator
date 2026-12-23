"""Two big warnings for the buyer: the frame is probably bent, the parts behind a wheel are probably broken.

No AI and no cost: they come from what the AI already wrote (23 Dec 2026). On the 8 test cars 15 of the 19 parts missed under
the metal belong to the frame or to a wheel. The AI had suspected most of these places in its first list, but could not
name the right part, so the suspicion never reached the reader. A warning needs only the place. What it means for the workshop:
workshop.py.
"""
import re

from damage_estimator.report import looked

WHEEL = re.compile(r"\barms?\b|knuckle|\bstruts?\b|shock absorber|tie rod|suspension|\baxle|sway bar|steering rack|"
                   r"wheel hub|hub (and )?bearing|wheel bearing", re.I)
NOT_WHEEL = re.compile(r"sensor|tower|airbag|tailgate|liftgate|hood|trunk|armrest", re.I)
FRAME = re.compile(r"\brails?\b|subframe|crossmember|\bapron|(strut|shock) tower|inner (\w+ )?(quarter|structure)|"
                   r"rear (body|end|lower) panel|(radiator|core) support|floor|unibody|pillar", re.I)
NOT_FRAME = re.compile(r"trim|liner|molding|mat\b|carpet|cover|insulation|roof rail|airbag|door|seat|track|bumper", re.I)


def corner(p):
    """Where a part sits: ("front", "rear" or None, "left", "right" or None)."""
    text = f"{p['position']} {p['part']}".lower()
    end = next((e for e in ("front", "rear") if e in p["position"]), None) or next((e for e in ("front", "rear") if e in text), None)
    return end, next((s for s in ("left", "right") if s in text), None)


def near(a, b):
    """Two corners that can be the same place."""
    return a[0] == b[0] and (a[1] == b[1] or None in (a[1], b[1]))


def find(parts, guesses=()):
    """{"frame": ..., "wheels": ...}, only the ones that apply, each {"where": [...], "parts": [...]}.
    parts, guesses: dicts as in assessment.json. What the second look crossed out does not count."""
    parts = [p for p in parts if looked(p) != "remove"]
    sure = [p for p in parts if p["confidence"] != "possible"] + [g for g in guesses if looked(g) != "remove"]
    weak = [p for p in parts if p["confidence"] == "possible"]
    hit = [corner(p) for p in parts if p["confidence"] == "seen" and p["where"] != "cabin_visible"]

    def of(items, words, never):
        return [p for p in items if words.search(p["part"]) and not never.search(p["part"])]

    # a weak suspicion about a wheel counts only when the photos show damage at that corner
    wheels = of(sure, WHEEL, NOT_WHEEL) or [p for p in of(weak, WHEEL, NOT_WHEEL) if any(near(corner(p), h) for h in hit)]
    found = {"frame": of(sure, FRAME, NOT_FRAME), "wheels": wheels}
    return {name: {"where": sorted({" ".join(filter(None, corner(p))) for p in items} - {""}) or ["place not clear"],
                   "parts": list(dict.fromkeys(p["part"] for p in items))}
            for name, items in found.items() if items}
