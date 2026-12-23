"""An assessment as a page a person can read."""

WORKSHOP = {"frame_straightening_machine": "Frame Straightening Machine", "welder": "Welder"}
WARNINGS = {"frame": "Metal under the outer panels is probably bent", "wheels": "The parts that hold a wheel are probably broken"}
HEADINGS = {"seen": "Damage seen", "likely": "Probably damaged too (not visible)", "possible": "Possible, check it"}


def _cell(text):
    return str(text).replace("|", "/").replace("\n", " ")


def _list(title, items):
    return ["", f"## {title}", *(f"- {i}" for i in items)] if items else []


def looked(p):
    """What the second look (second_look.py) made of a part: keep, check or remove. Without one, everything stays."""
    return p.get("second_look", {}).get("result", "keep")


def named(a):
    """The damage an assessment tells its reader about: nothing crossed out, nothing that is only to be checked. With a list
    of guesses (possible.py), the first suspicions are left out: the ones that hold are on that list."""
    parts = a["parts"] if "possible" not in a else [p for p in a["parts"] if p["confidence"] == "seen"] + a["possible"]
    return [p for p in parts if looked(p) == "keep"]


def _workshop(answers):
    """Machine and welder for the top of the page (workshop.py)."""
    lines = []
    for name, w in answers.items():
        if w["answer"] == "no":
            lines.append(f"- **{WORKSHOP[name]}: NO.** {w['why']}.")
            continue
        lines += [f"- **{WORKSHOP[name]}: YES**, {', '.join(w['where'])}", f"  - **What for:** {w['what_for']}.",
                  f"  - **Why:** {w['why']}."]
    return lines


def to_markdown(a):
    bags, reading = a["airbags"], a["photo_reading"]
    which = f": {', '.join(bags['which'])}" if bags["which"] else ""
    lines = [f"# {a['vehicle'] or a['key']}", "",
             *_workshop(a.get("workshop", {})), "", a["summary"], "",
             f"- **VIN:** {a['vin'] or 'not given'}",
             f"- **Cause:** {a['loss_type']}",
             f"- **Hit areas:** {', '.join(a['impact_zones']) or 'none'}",
             f"- **Airbags:** {bags['status'].replace('_', ' ')}{which}",
             f"- **Photos match the listing:** {a['photos_match_listing'].replace('_', ' ')}"]
    lines += _list("Big warnings", [f"**{WARNINGS[name]}:** {', '.join(w['where'])}. (Suspected: "
                                    f"{', '.join(w['parts'])})" for name, w in a.get("big_warnings", {}).items()])
    lines += _list("Warnings", a["warnings"] + a["mismatches"])
    if a.get("systems"):
        lines += ["", "## Hidden systems", "", "| System | Verdict | Most at risk | Why | How to check |", "|---|---|---|---|---|"]
        lines += [f"| {name.replace('_', ' ')} | **{s['verdict'].replace('_', ' ')}** "
                  f"| {_cell(', '.join(s['parts_at_risk']) or '-')} | {_cell(s['reason'])} | {_cell(s['how_to_check'])} |"
                  for name, s in a["systems"].items()]
    # with a list of guesses, the first suspicions were checked again and the ones that hold are on the list of guesses
    for level, heading in HEADINGS.items() if "possible" not in a else [("seen", HEADINGS["seen"])]:
        parts = [p for p in a["parts"] if p["confidence"] == level and looked(p) == "keep"]
        if parts:
            lines += ["", f"## {heading} ({len(parts)})", "", "| Part | Where | Damage | Fix | Photos | Why |",
                      "|---|---|---|---|---|---|"]
            lines += [f"| {_cell(p['part'])} | {p['position']} | {_cell(p['damage'])} | {p['action']} "
                      f"| {', '.join(map(str, p['photos'])) or '-'} | {_cell(p['reason'])} |" for p in parts]
    guesses = [p for p in a.get("possible", []) if looked(p) == "keep"]
    if guesses:
        lines += ["", f"## Probably broken inside ({len(guesses)})", "", "| Part | Where | Damage | What shows it | Photo | Why |",
                  "|---|---|---|---|---|---|"]
        lines += [f"| {_cell(p['part'])} | {p['position']} | {_cell(p['damage'])} | {_cell(p['sign'])} | {p['photo'] or '-'} "
                  f"| {_cell(p['link'])} |" for p in guesses]
    every = a["parts"] + a.get("possible", [])
    lines += _list("Looks crooked, check it", [f"{p['part']} ({p['position']}): {p['second_look']['sees']}" for p in every
                                              if looked(p) == "check"])
    lines += _list("Check before bidding", a["check_before_bidding"])
    lines += _list("Not visible in the photos", reading["not_visible"])
    lines += _list("Looks undamaged", reading["looks_undamaged"])
    lines += _list("Crossed out in the second look", [f"{p['part']} ({p['position']}): {p['second_look']['sees']}"
                                                      for p in every if looked(p) == "remove"])
    return "\n".join([*lines, "", f"_First assessment by {a['model']} from {len(a['photo_files'])} photos. "
                                  "Not an inspection._", ""])
