from conftest import ASSESSMENT, CHECKED, GUESSES, READING, part
from test_big_warnings import at

from damage_estimator.listing_source import from_folder
from damage_estimator.model import get_model
from damage_estimator.pipeline import run_one
from damage_estimator.report import to_markdown
from damage_estimator.workshop import decide


def answers(*parts):
    return [w["answer"] for w in decide(list(parts)).values()]  # [machine, welder]


def test_the_machine_needs_a_bent_skeleton_in_a_photo():
    assert answers({**at("front left", "frame rail"), "action": "repair"}) == ["yes", "no"]
    assert answers(at("front left", "frame rail")) == ["yes", "yes"]  # to be replaced: cut out and welded in too
    assert answers(at("front left", "frame rail", "possible")) == ["no", "no"]
    assert answers(at("front left", "control arm"), at("front left", "wheel")) == ["no", "no"]  # a broken wheel says nothing


def test_a_welded_piece_that_must_be_replaced_means_the_welder():
    assert answers(at("rear right", "quarter panel")) == ["no", "yes"]
    assert answers({**at("rear right", "quarter panel"), "action": "repair"}) == ["no", "no"]
    assert answers(at("rear right", "quarter panel", result="remove")) == ["no", "no"]
    for name in ("fender", "front left door", "bumper cover", "roof rail airbag", "headliner", "quarter window glass", "floor mat",
                 "rocker panel trim", "a-pillar trim", "tail light"):
        assert answers(at("rear right", name)) == ["no", "no"], name


def test_the_answer_names_every_piece_with_its_damage():
    welder = decide([{**at("rear right", "quarter panel"), "damage": "crushed", "photos": [4, 9]},
                     {**at("rear right", "inner quarter panel"), "damage": "wrinkled", "photos": [9]}])["welder"]
    assert welder["what_for"] == "Cut out and weld in new: quarter panel, inner quarter panel" and welder["where"] == ["rear right"]
    assert welder["why"] == "quarter panel crushed (photos 4, 9); inner quarter panel wrinkled (photo 9)"


def test_the_answer_is_at_the_top_of_the_report(gemini, make_car):
    rail = {**part("left front frame rail", "repair"), "damage": "bent"}
    gemini.answers = [READING, {**ASSESSMENT, "parts": [rail]}, GUESSES,
                      {"seen": [{"id": "1", "sees": "bent", "verdict": "damaged"}], "guesses": CHECKED["guesses"]}]
    a = run_one(from_folder(make_car()), get_model())
    assert a["usage"]["calls"] == 4  # no extra request
    top = to_markdown(a).split(a["summary"])[0]
    assert "**Frame Straightening Machine: YES**, front left\n  - **What for:** Pull straight: left front frame rail." in top
    assert "**Why:** left front frame rail bent (photo 1)." in top
    assert "**Welder: NO.** No photo shows a welded panel that has to be replaced." in top
