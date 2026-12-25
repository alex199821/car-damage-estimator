"""Our own model: is the car's skeleton damaged (UK category S) or not (N)? Learned from auction photos.

    uv run python -m damage_estimator.skeleton_model check       # which cars it may learn from, and what is missing. Free
    uv run python -m damage_estimator.skeleton_model download --copart-said-yes    # the photos of those cars, slowly
    uv run --with torch --with transformers python -m damage_estimator.skeleton_model numbers --copart-said-yes
    uv run python -m damage_estimator.skeleton_model learn --copart-said-yes
    uv run --with torch --with transformers python -m damage_estimator.skeleton_model judge <car folder>

numbers: DINOv2 (made by Meta, Apache 2.0, never changed here) turns every photo into a row of numbers (an embedding).
         --model tipsv2 uses Google's TIPSv2 instead, in every step; its numbers and results are kept apart.
learn:   a small last step learns S or N from those rows, all photos of one car together. Its score comes from cars it has
         not seen: the cars are cut into 5 parts, and each part is judged by a model that learned from the other 4. The
         strength and the border between S and N are chosen inside those 4 parts, never on the part being judged.

The 46 locked UK cars are never read (owner, 24 Dec 2026). Copart UK signed a permission on 24 Dec 2026: train a test version,
download the photos, at most 15,000 cars. Selling the model or putting it into a paid product needs their separate written
yes. If the permission ends or they say no to selling, delete all photos within 30 days. --copart-said-yes means: that
permission still holds. Photos: data/skeleton_model/cars/<lot>/photos/, or the
practice cars in data/frame_signs/. Everything runs on this Mac and costs nothing. Not part of the normal way.
"""
import argparse
import json
import re
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import httpx
import numpy as np
from PIL import Image, ImageOps

from damage_estimator.listing_source import ENGINE, NotAssessable, photos_only

HOME = ENGINE / "data" / "skeleton_model"
UK = ENGINE / "data" / "frame_signs" / "uk_cars_2026-12-24"
LISTS = ENGINE.parent / "good_cars_json"
EDGE = 518  # pixels. The size DINOv2 was trained on; the whole photo is fitted in, nothing is cut off
MODELS = {  # both about the same size and both Apache 2.0 (business use allowed). Never changed here
    # where it is, how its colors are prepared (its own settings), rows before the small areas of the photo, folder and file
    "dinov2": {"from": "facebook/dinov2-base", "middle": (0.485, 0.456, 0.406), "spread": (0.229, 0.224, 0.225), "first": 1,
               "numbers": "numbers", "saved": "model", "result": "result"},
    # by Google, 2026. On the Desktop because the owner wants to be able to delete it easily (24 Dec 2026)
    "tipsv2": {"from": str(Path.home() / "Desktop" / "tipsv2-b14"), "middle": (0, 0, 0), "spread": (1, 1, 1), "first": 2,
               "numbers": "numbers-tipsv2", "saved": "model-tipsv2", "result": "result-tipsv2"},
}
NOT_A_CRASH = {"Stripped", "Vandalism", "Missing/altered Vin", "Water/flood", "Burn"}
STRENGTHS = (0.001, 0.01, 0.1, 1.0, 10.0)  # how hard the last step is held back; a larger number means simpler
PARTS = 5
OWN_PHOTO = "/ids-c-prod-lpp/"  # in the address of a lot's own photos; other pictures on the page belong to other cars


def read(path):
    return json.loads(path.read_text())


def answers(path):
    marks = read(path)["body_bent"]
    return {lot: letter for letter, key in (("S", "yes"), ("N", "no")) for lot in marks[key]}


def cars():
    """({lot: {"letter", "place", "folder"}}, {reason: [lots]}): the cars it may learn from, and those left out."""
    locked = set(answers(UK / "locked_answers.json"))
    little, writing = set(read(LISTS / "left_out.json")), set(read(LISTS / "writing_on_paint.json")["lots"])
    found = {lot: {"letter": letter, "place": "not noted"} for lot, letter in answers(UK / "answers.json").items()}
    for name, letter in (("structural_good.json", "S"), ("nonstructural_good.json", "N")):
        for entry in read(LISTS / name):
            lot = re.search(r"/lot/(\d+)", entry["url"]).group(1)
            if found.get(lot, {}).get("letter", letter) != letter:
                raise SystemExit(f"Lot {lot} is marked both S and N. Clear that up first.")
            found[lot] = {"letter": letter, "place": entry["lot_details"].get("primary_damage") or "not noted",
                          "links": [u for u in entry["images_hrs"] if OWN_PHOTO in u]}
    use, out = {}, {}
    for lot, car in sorted(found.items()):
        reason = ("locked for the final test" if lot in locked else "little or no damage" if lot in little
                  else "writing on the paint" if lot in writing else "not a crash" if car["place"] in NOT_A_CRASH else None)
        if reason:
            out.setdefault(reason, []).append(lot)
        else:
            folders = (HOME / "cars" / lot, UK / "cars" / lot)
            use[lot] = {**car, "folder": next((f for f in folders if (f / "photos").is_dir()), None)}
    return use, out


def load(name):
    """A function: photos in, one row of numbers per photo out."""
    import torch
    from transformers import AutoModel, Tipsv2VisionModel

    how = MODELS[name]
    if name == "tipsv2" and not Path(how["from"]).is_dir():
        raise SystemExit(f"TIPSv2 is not in {how['from']}. It may have been deleted.")
    device = "mps" if torch.backends.mps.is_available() else "cpu"
    kind = Tipsv2VisionModel if name == "tipsv2" else AutoModel  # of TIPSv2 only the half that sees, not the one that reads
    model = kind.from_pretrained(how["from"]).eval().to(device)
    middle, spread = np.array(how["middle"]), np.array(how["spread"])

    def rows(images):
        found = []
        for image in images:  # one by one: a car has 3 to 25 photos, and this never runs out of memory
            pixels = ((np.asarray(image) / 255 - middle) / spread).transpose(2, 0, 1)[None].astype("float32")
            with torch.no_grad():
                seen = model(pixel_values=torch.from_numpy(pixels).to(device)).last_hidden_state[0]
            # the whole photo, and its small areas on average
            found.append(torch.cat([seen[0], seen[how["first"]:].mean(0)]).cpu().numpy())
        return np.stack(found)
    return rows


def photo_rows(folder, encoder):
    images = []
    for path in photos_only(folder)["photos"]:
        with Image.open(path) as image:
            images.append(ImageOps.pad(ImageOps.exif_transpose(image).convert("RGB"), (EDGE, EDGE)))
    return encoder(images)


def car_row(rows):
    """One row per car: the average photo, and the strongest sign in any photo (one photo may show what the others do not)."""
    return np.concatenate([rows.mean(0), rows.max(0)])


def fit(x, y, strength):
    """Logistic regression, S and N counted equally. Returns what score() needs."""
    middle, spread = x.mean(0), x.std(0) + 1e-6
    z = (x - middle) / spread / np.sqrt(x.shape[1])
    u, s, turn = np.linalg.svd(z, full_matrices=False)  # fewer cars than numbers: work in as many directions as cars
    a = np.column_stack([u * s, np.ones(len(y))])
    share = np.where(y == 1, 0.5 / max(y.sum(), 1), 0.5 / max((1 - y).sum(), 1)) * len(y)
    hold = np.full(a.shape[1], strength)
    hold[-1] = 1e-6
    w = np.zeros(a.shape[1])

    def loss(w):
        t = a @ w
        return (share * (np.logaddexp(0, t) - y * t)).sum() + 0.5 * (hold * w * w).sum()

    for _ in range(100):
        p = 1 / (1 + np.exp(-np.clip(a @ w, -30, 30)))
        slope = a.T @ (share * (p - y)) + hold * w
        step = np.linalg.solve((a * (share * p * (1 - p))[:, None]).T @ a + np.diag(hold), slope)
        size = 1.0
        while loss(w - size * step) > loss(w) and size > 1e-6:
            size /= 2
        w = w - size * step
        if np.abs(size * step).max() < 1e-7:
            break
    return {"middle": middle, "spread": spread, "weights": turn.T @ w[:-1] / np.sqrt(x.shape[1]), "start": w[-1]}


def score(model, x):
    return (x - model["middle"]) / model["spread"] @ model["weights"] + model["start"]


def parts(y, seed):
    """A part number for every car, with S and N spread evenly."""
    which, chance = np.empty(len(y), int), np.random.default_rng(seed)
    for letter in (0, 1):
        own = chance.permutation(np.flatnonzero(y == letter))
        which[own] = np.arange(len(own)) % PARTS
    return which


def unseen(x, y, strength, seed):
    """Every car's score from a model that did not learn from it."""
    which, found = parts(y, seed), np.empty(len(y))
    for part in range(PARTS):
        test = which == part
        found[test] = score(fit(x[~test], y[~test], strength), x[test])
    return found


def border(scores, y):
    """The border with the most cars right, S and N counted equally."""
    edges = np.unique(scores)
    edges = np.concatenate([[edges[0] - 1], (edges[1:] + edges[:-1]) / 2, [edges[-1] + 1]])
    return edges[np.argmax([(scores[y == 1] > e).mean() + (scores[y == 0] <= e).mean() for e in edges])]


def choose(x, y, seed=1):
    """The strength and the border, from these cars only."""
    tried = []
    for strength in STRENGTHS:
        found = unseen(x, y, strength, seed)
        edge = border(found, y)
        tried.append(((found[y == 1] > edge).mean() + (found[y == 0] <= edge).mean(), strength, edge))
    _, strength, edge = max(tried)
    return strength, edge


def fair_test(x, y, seed=0):
    """S (True) or N for every car, from a model that never saw it: not while learning and not while choosing."""
    which, says = parts(y, seed), np.empty(len(y), bool)
    for part in range(PARTS):
        test = which == part
        strength, edge = choose(x[~test], y[~test])
        says[test] = score(fit(x[~test], y[~test], strength), x[test]) > edge
    return says


def place_only(places, y, seed=0):
    """The simple rule to beat: say the letter that is more common for this place of the hit, without any photo."""
    which, says = parts(y, seed), np.empty(len(y), bool)
    for part in range(PARTS):
        test = which == part
        for i in np.flatnonzero(test):
            same = ~test & (places == places[i])
            share = (y[same & (y == 1)].size / max((~test & (y == 1)).sum(), 1),
                     (same & (y == 0)).sum() / max((~test & (y == 0)).sum(), 1))
            says[i] = share[0] > share[1]
    return says


def count(says, y):
    return (f"S found {int((says & (y == 1)).sum())} of {int(y.sum())}, N right {int((~says & (y == 0)).sum())} of "
            f"{int((1 - y).sum())}, false alarms {int((says & (y == 0)).sum())}")


def check():
    use, out = cars()
    for letter in "SN":
        own = [c for c in use.values() if c["letter"] == letter]
        print(f"{letter}: {len(own)} cars, photos on this Mac for {sum(c['folder'] is not None for c in own)}")
        print("   " + ", ".join(f"{place} {n}" for place, n in Counter(c["place"] for c in own).most_common()))
    for reason, lots in out.items():
        print(f"left out, {reason}: {len(lots)}")


def download(limit=None, pause=0.15, client=None):
    """Saves the photos of the cars that have none here, car by car, 4 photos at once. Stops at the first refusal by the website."""
    use, _ = cars()
    todo = [(lot, c["links"]) for lot, c in use.items() if not c["folder"] and c.get("links")][:limit]
    client = client or httpx.Client(timeout=30)
    for i, (lot, links) in enumerate(todo, 1):
        half = HOME / "cars" / lot / "half"  # renamed to photos/ when all are there, so a stopped car is done again
        half.mkdir(parents=True, exist_ok=True)
        wanted = {half / f"{k:02}.jpg": link for k, link in enumerate(links, 1)}
        wanted = {path: link for path, link in wanted.items() if not path.exists()}
        with ThreadPoolExecutor(4) as pool:
            got = dict(zip(wanted, pool.map(client.get, wanted.values())))
        for path, answer in got.items():
            if answer.status_code == 200 and answer.headers.get("content-type", "").startswith("image/"):
                path.write_bytes(answer.content)
            elif answer.status_code != 404:
                raise SystemExit(f"Lot {lot}, {path.name}: the website answered {answer.status_code}. Stopped, nothing more asked.")
        gone = sum(answer.status_code == 404 for answer in got.values())
        time.sleep(pause)
        if any(half.iterdir()):
            half.rename(half.with_name("photos"))
        print(f"{i} of {len(todo)}: {lot}, {len(links) - gone} photos" + (f", {gone} gone" if gone else ""), flush=True)


def numbers(encoder=None, name="dinov2"):
    use, _ = cars()
    home = HOME / MODELS[name]["numbers"]
    todo = {lot: c["folder"] for lot, c in use.items() if c["folder"] and not (home / f"{lot}.npy").exists()}
    encoder = encoder or (load(name) if todo else None)
    home.mkdir(parents=True, exist_ok=True)
    for i, (lot, folder) in enumerate(todo.items(), 1):
        np.save(home / f"{lot}.npy", photo_rows(folder, encoder))
        print(f"{i} of {len(todo)}: {lot}", flush=True)
    print(f"{sum(c['folder'] is None for c in use.values())} cars have no photos on this Mac.")


def learn(name="dinov2"):
    use, _ = cars()
    home = HOME / MODELS[name]["numbers"]
    ready = {lot: c for lot, c in use.items() if (home / f"{lot}.npy").exists()}
    y = np.array([c["letter"] == "S" for c in ready.values()], int)
    if min(y.sum(), len(y) - y.sum()) < 4 * PARTS:
        raise SystemExit(f"Too few cars with numbers: {int(y.sum())} S and {int(len(y) - y.sum())} N. Run numbers first.")
    x = np.stack([car_row(np.load(home / f"{lot}.npy")) for lot in ready])
    places = np.array([c["place"] for c in ready.values()])
    says = fair_test(x, y)
    print("Cars it had not seen:   " + count(says, y))
    print("Place of the hit only:  " + count(place_only(places, y), y))
    for place, n in Counter(places).most_common():
        if n >= 10:
            print(f"   {place}: " + count(says[places == place], y[places == place]))
    strength, edge = choose(x, y)
    np.savez(HOME / f"{MODELS[name]['saved']}.npz", **fit(x, y, strength), border=edge)
    result = {"counts": count(says, y), "strength": strength,
              "wrong": sorted(lot for lot, s, t in zip(ready, says, y) if s != t), "cars": sorted(ready)}
    (HOME / f"{MODELS[name]['result']}.json").write_text(json.dumps(result, indent=1))
    print(f"Saved in {HOME}: {MODELS[name]['saved']}.npz, and the wrong cars in {MODELS[name]['result']}.json")


def judge(folder, encoder=None, name="dinov2"):
    if Path(folder).resolve().name in answers(UK / "locked_answers.json"):
        raise NotAssessable(f"{Path(folder).name} is locked for the final test.")
    model = np.load(HOME / f"{MODELS[name]['saved']}.npz")
    row = car_row(photo_rows(folder, encoder or load(name)))
    return "S" if score(model, row) > model["border"] else "N"


def main(argv=None):
    parser = argparse.ArgumentParser(description="Our own model: skeleton damaged (S) or not (N)?")
    parser.add_argument("step", choices=["check", "download", "numbers", "learn", "judge"])
    parser.add_argument("folder", nargs="?", help="for judge: a car folder with photos/")
    parser.add_argument("--model", choices=list(MODELS), default="dinov2")
    parser.add_argument("--limit", type=int, help="for download: only so many cars")
    parser.add_argument("--copart-said-yes", action="store_true", help="Copart allowed training on its photos, in writing")
    args = parser.parse_args(argv)
    if args.step in ("download", "numbers", "learn") and not args.copart_said_yes:
        raise SystemExit("Using Copart's photos needs their written yes. Ask the owner, then add --copart-said-yes.")
    if args.step == "judge":
        if not args.folder:
            parser.error("judge needs a car folder")
        print(judge(args.folder, name=args.model))
    elif args.step == "download":
        download(args.limit)
    elif args.step == "check":
        check()
    else:
        {"numbers": numbers, "learn": learn}[args.step](name=args.model)


if __name__ == "__main__":
    main()
