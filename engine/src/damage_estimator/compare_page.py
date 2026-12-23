"""One HTML page that shows, car by car, the real damage next to what the AI said: caught, missed and extra.

    uv run python -m damage_estimator.compare_page data/hand_check/new10-hydrogen-old.json

The comparison itself is made by hand (the hand_check file), because names alone mislead: "mirror cover" and "interior
mirror" are not the same part. In a hand_check file a plain number is one of the assessment's parts, and P3 is number 3 on
its possible list (possible.py). "crossed" holds what the second look (second_look.py) took off the list, right or wrong. With such a list, only the parts marked "seen" count next to it. This only puts it together with the photos, the listing and the report. Learning cars only.
"""
import argparse
import base64
import io
import json
import re
from pathlib import Path

from PIL import Image, ImageOps

from damage_estimator.listing_source import ENGINE
from damage_estimator.report import looked
from damage_estimator.score import LEARNING, SECTIONS

TEMPLATE = Path(__file__).with_name("compare_page.html")
EDGE = 1100


def picture(path):
    """A photo as a data URL, small enough for a page with a hundred of them."""
    image = ImageOps.exif_transpose(Image.open(path)).convert("RGB")
    if max(image.size) <= EDGE:
        data = path.read_bytes()
    else:
        image.thumbnail((EDGE, EDGE))
        out = io.BytesIO()
        image.save(out, "JPEG", quality=72)
        data = out.getvalue()
    return "data:image/jpeg;base64," + base64.b64encode(data).decode()


def said(a, ref):
    """What the AI said about one part. ref: 3 or "3" for the assessment's third part, "P3" for its third possible part."""
    if not str(ref).startswith("P"):
        return {k: a["parts"][int(ref) - 1][k] for k in ("part", "position", "damage", "confidence", "photos", "reason")}
    p = a["possible"][int(ref[1:]) - 1]
    if "sign" in p:
        return {**{k: p[k] for k in ("part", "position", "damage", "sign", "link")}, "photos": [p["photo"]]}
    cited = re.findall(r"\d+", " ".join(re.findall(r"[Pp]hotos? ((?:\d+(?:, and |, | and )?)+)", p["reason"])))
    return {**{k: p[k] for k in ("part", "position", "damage", "chance", "settled_by", "reason")},
            "photos": sorted({int(n) for n in cited if n in a["photo_files"]})}


def place(a, ref):
    part = a["possible"][int(ref[1:]) - 1] if str(ref).startswith("P") else a["parts"][int(ref) - 1]
    return "internal" if part["where"] == "hidden" else "visible"


def big_warnings(folder, checked):
    """The warnings about the frame and the wheels, each with what was really there. folder: a result with big_warnings.py's
    warnings, or an older one of hidden_check.py."""
    a, out = json.loads((folder / "assessment.json").read_text()), []
    if "big_warnings" in a:
        systems = {long: {"verdict": "likely_damaged", "how_to_check": w.get("check", ""),
                          "reason": f"Place: {', '.join(w['where'])}. The AI suspected: {', '.join(w['parts'])}."}
                   if (w := a["big_warnings"].get(name)) else {"verdict": "no_sign", "how_to_check": "", "reason": ""}
                   for name, long in (("frame", "frame_and_body_structure"), ("wheels", "suspension_and_steering"))}
    else:
        systems = a["systems"]
    for name in ("frame_and_body_structure", "suspension_and_steering"):
        given = systems[name]["verdict"] == "likely_damaged"
        result, truth = checked.get(name, [None, None])
        if given != (result in ("right", "strong")):
            raise ValueError(f"{folder.name}: {name} is {systems[name]['verdict']}, but the hand check says {result}")
        if result:
            out.append({"area": name.split("_")[0], "result": result, "truth": truth,
                        **{k: systems[name][k] for k in ("reason", "how_to_check")}})
    return out


def car_data(folder, checked):
    a = json.loads((folder / "assessment.json").read_text())
    report = json.loads((LEARNING / a["key"] / "report.json").read_text())
    listing = json.loads((LEARNING / a["key"] / "listing.json").read_text())
    used, real, side = [], [], []
    parts = [(name, p) for section, name in SECTIONS.items() for p in report[section]]
    for n, (section, p) in enumerate(parts, 1):
        row = {"place": "internal" if section == "hidden" else "visible", "where": p.get("position"),
               **{k: p.get(k) for k in ("part", "damage", "action", "cause", "evidence_url", "timestamp")}}
        if p["certainty"] != "confirmed" or p["action"] == "none":  # nothing to be caught or missed
            matched = checked["side"].get(str(n), [])
            side.append({**row, "why": "only suspected" if p["certainty"] != "confirmed" else "no repair needed",
                         "ai": [said(a, i) for i in matched]})
        else:
            status, matched, note, *shown = checked["real"][str(n)]
            real.append({**row, "status": status, "note": note, "shown": shown[0] if shown else None,
                         "ai": [said(a, i) for i in matched]})
        used += map(str, matched)
    judged, wide = dict(checked["extra"]), "possible" in a
    crossed = checked.get("crossed", {})
    every = {**{str(n): p for n, p in enumerate(a["parts"], 1)}, **{f"P{n}": p for n, p in enumerate(a.get("possible", []), 1)}}
    if set(crossed) != {n for n, p in every.items() if looked(p) != "keep"} or set(crossed) & (set(used) | set(judged)):
        raise ValueError(f"{a['key']}: the crossed-out parts do not fit the second look")
    for n in range(1, len(a.get("possible", [])) + 1):  # these lists are long, so the file names only the settled ones
        if f"P{n}" not in used and f"P{n}" not in crossed:
            judged.setdefault(f"P{n}", ["unknown", ""])
    extra = [{**said(a, n), "place": place(a, n), "verdict": v, "note": note} for n, (v, note) in judged.items()]
    left = {str(n) for n, p in enumerate(a["parts"], 1) if not wide or p["confidence"] == "seen"} - set(used) - set(judged) - set(crossed)
    twice = set(used) & set(judged)
    if left or twice or len(real) != len(checked["real"]):
        raise ValueError(f"{a['key']}: AI parts without a verdict {sorted(left)}, with two {sorted(twice)}, "
                         f"real parts {len(real)} but {len(checked['real'])} checked")
    condition, auction = listing["condition"], listing["auction"]
    photos = ENGINE / "data" / "cars" / a["key"] / "photos"
    return {"key": a["key"], "name": report["vehicle"], "vin": a["vin"], "lot": auction["lot"], "auction": auction["source"],
            "sold": auction["sale_date"], "listed": [condition[k] for k in ("primary_damage", "secondary_damage") if condition[k]],
            "miles": condition["odometer_mi"], "estimate": condition["auction_repair_estimate_usd"],
            "listing_url": listing["provenance"]["source"], "story": report["summary"], "fine": report["confirmed_undamaged"],
            "ai_summary": a["summary"], "wide": wide, "possible": sum(looked(p) == "keep" for p in a.get("possible", [])),
            "signs": any("sign" in p for p in a.get("possible", [])),
            "right": len({r for r in used if r.startswith("P")} | {r for r, (v, _) in judged.items() if r[0] == "P" and v == "real"}), "ai_checks": a["check_before_bidding"], "real": real, "side": side, "extra": extra,
            "crossed": [{**said(a, n), "was": was, "note": note, "moved": looked(every[n]) == "check", "sees": every[n]["second_look"]["sees"]}
                        for n, (was, note) in crossed.items()],
            "photos": [picture(photos / name) for name in a["photo_files"].values()]}


def build(hand_check):
    check = json.loads(Path(hand_check).read_text())
    folders = {"_".join(f.name.split("_")[:2]): f for f in (ENGINE / check["results"]).iterdir() if f.is_dir()}
    cars = [car_data(folders[c], v) for c, v in check["cars"].items()]
    if warnings := check.get("warnings"):
        for car, (c, v) in zip(cars, warnings["cars"].items(), strict=True):
            if not car["key"].startswith(c + "_"):
                raise ValueError(f"the warnings are in another order than the cars: {c}")
            car["warnings"] = big_warnings(ENGINE / warnings["results"] / car["key"], v)
    return TEMPLATE.read_text().replace("/*DATA*/null", json.dumps(cars, ensure_ascii=False).replace("</", "<\\/")), cars


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("hand_check")
    ap.add_argument("--out", default=str(ENGINE / "data" / "damage_report.html"))
    args = ap.parse_args()
    page, cars = build(args.hand_check)
    Path(args.out).write_text(page)
    print(f"{args.out}: {len(cars)} cars, {len(page) // 1_000_000} MB")


if __name__ == "__main__":
    main()
