"""Assess cars from the terminal:

    uv run python -m damage_estimator.assess data/cars/my_car

The normal way adds guesses about damage inside and checks the finished list against the photos. To leave one out:
    --no-inside       no guesses about damage inside
    --no-second-look  nothing is crossed out

Other options:
    --split        ask for visible and hidden damage separately (being tried)
    --check-hidden answer for suspension, frame, engine and electronics first (being tried)
    --closer-look  also show the AI enlarged sections of each photo (being tried)
    --one-by-one   read each photo in a request of its own, then all together (being tried)
    --collage      add one picture with all photos side by side (being tried)
    --add-missing  look once more for damage outside and in the cabin that the list lacks (being tried)
    --blind-test   allow the cars in final_test_cars/ (the final test only)

Each car's result goes to data/assessments/<car>/: assessment.md to read, assessment.json as data.
"""
import argparse
import json
import sys

from google.auth.exceptions import GoogleAuthError

from damage_estimator.listing_source import ENGINE, NotAssessable, from_folder
from damage_estimator.model import get_model
from damage_estimator.pipeline import run_one
from damage_estimator.report import looked, to_markdown

RESULTS = ENGINE / "data" / "assessments"


def save(a):
    out = RESULTS / a["key"]
    out.mkdir(parents=True, exist_ok=True)
    (out / "assessment.json").write_text(json.dumps(a, ensure_ascii=False, indent=1))
    (out / "assessment.md").write_text(to_markdown(a))
    return out / "assessment.md"


def main(argv=None):
    ap = argparse.ArgumentParser(prog="damage_estimator.assess", description="First damage assessment of auction cars.")
    ap.add_argument("cars", nargs="+", help="car folders, each with listing.json and photos/")
    ap.add_argument("--blind-test", action="store_true", help="allow the test cars (the final test only)")
    ap.add_argument("--split", action="store_true", help="ask for visible and hidden damage separately")
    ap.add_argument("--check-hidden", action="store_true", help="answer for four hidden systems first")
    ap.add_argument("--closer-look", action="store_true", help="also show enlarged sections of each photo")
    ap.add_argument("--one-by-one", action="store_true", help="read each photo on its own first, then all together")
    ap.add_argument("--collage", action="store_true", help="add one picture with all photos side by side")
    ap.add_argument("--add-missing", action="store_true", help="look once more for damage that the list lacks")
    ap.add_argument("--inside", action=argparse.BooleanOptionalAction, default=True,
                    help="add a list of damage inside that a visible sign points to (normally on)")
    ap.add_argument("--second-look", action=argparse.BooleanOptionalAction, default=True,
                    help="cross out what the photos do not prove (normally on)")
    args = ap.parse_args(argv)
    failed = 0
    for folder in args.cars:
        try:
            car = from_folder(folder, blind_test=args.blind_test)
            print(f"{car['key']}: {len(car['photos'])} photos, assessing...", flush=True)
            a = run_one(car, get_model(), args.split, check_hidden=args.check_hidden,
                        closer_look=args.closer_look, each_photo_alone=args.one_by_one, with_collage=args.collage,
                        inside=args.inside, look_again=args.second_look, add_missing=args.add_missing)
        except NotAssessable as e:
            print(e, file=sys.stderr)
            failed += 1
            continue
        except GoogleAuthError as e:
            print(f"The Google login does not work: {e}\nRun `make login` in the car-checker folder.", file=sys.stderr)
            return 1
        except Exception as e:  # one car's failure does not stop the others
            print(f"{folder} failed: {type(e).__name__}: {e}", file=sys.stderr)
            failed += 1
            continue
        found = [p["confidence"] for p in a["parts"] if looked(p) == "keep"]
        rest = (f"{sum(looked(p) == 'keep' for p in a['possible'])} guessed" if "possible" in a else
                f"{found.count('likely')} likely, {found.count('possible')} possible")
        print(f"{a['key']}: {found.count('seen')} damaged parts seen, {rest} ({a['seconds']} s)\n  {save(a)}")
        for w in a["warnings"]:
            print(f"  Warning: {w}")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
