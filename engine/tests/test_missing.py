import json

from conftest import ASSESSMENT, CHECKED, GUESSES, NORMAL, READING

from damage_estimator.listing_source import from_folder
from damage_estimator.model import get_model
from damage_estimator.pipeline import run_one
from damage_estimator.report import named, to_markdown
from test_pipeline import sent


def look(place, verdict, on_list="", photos=(1,)):
    return {"place": place, "photos": list(photos), "sees": f"the {place} up close", "verdict": verdict, "on_list": on_list}


WALK = {"looks": [look("front bumper cover", "damaged", "1"), look("hood", "crooked"), look("left rear door", "damaged"),
                  look("left headlight", "damaged", "2"), look("right roof airbag", "damaged"), look("roof", "fine"),
                  look("rear window", "damaged", photos=(9,)), look("windshield", "not_shown", photos=()),
                  look("left rear door", "damaged")]}


def test_missing_damage_is_added_and_crooked_parts_are_only_to_be_checked(gemini, make_car):
    gemini.answers = [READING, ASSESSMENT, GUESSES, CHECKED, WALK]
    a = run_one(from_folder(make_car()), get_model(), add_missing=True)
    added = [p for p in a["parts"] if p.get("added")]
    # the second look crossed out entry 2, so it is not on the list any more; photo 9 does not exist; the door comes once
    assert [p["part"] for p in added] == ["hood", "left rear door", "left headlight", "right roof airbag"]
    assert [p["position"] for p in added] == ["front", "rear left", "front left", "cabin front"]
    assert "hood" not in [p["part"] for p in named(a)] and "left rear door" in [p["part"] for p in named(a)]
    assert a["possible"][-1]["part"] == "seat belts"  # an added airbag brings the belts too
    page = to_markdown(a)
    assert "| left rear door |" in page and "hood (front)" in page.split("## Looks crooked, check it")[1]
    text, n_photos = sent(gemini.requests[4])
    assert n_photos == 2 and "THE-ANSWER" not in text and "left headlight" not in text.split("THE LIST")[1]
    form = json.dumps(gemini.requests[4]["generationConfig"])
    assert form.index('"sees"') < form.index('"verdict"')


def test_it_is_off_unless_asked_for(gemini, make_car):
    gemini.answers = list(NORMAL)
    a = run_one(from_folder(make_car()), get_model())
    assert a["usage"]["calls"] == 4 and "walk" not in a  # nothing else changes
