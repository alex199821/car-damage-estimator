from conftest import ASSESSMENT, CHECKED, GUESSES, READING, part

from damage_estimator.big_warnings import find
from damage_estimator.listing_source import from_folder
from damage_estimator.model import get_model
from damage_estimator.pipeline import run_one
from damage_estimator.report import to_markdown


def at(position, name, confidence="seen", where="hidden", result=None):
    p = {**part(name, confidence=confidence), "position": position, "where": where}
    return {**p, "second_look": {"result": result}} if result else p


def test_a_wheel_warning_needs_a_strong_suspicion_or_damage_at_that_corner():
    arm = at("rear right", "trailing arm", "possible")
    assert find([arm]) == {}
    assert find([arm, at("front left", "fender", where="external_visible")]) == {}  # damage at another corner
    assert find([arm, at("rear right", "seat side airbag", where="cabin_visible")]) == {}  # not a hit from outside
    found = find([arm, at("rear", "right quarter panel", where="external_visible")])
    assert found["wheels"]["where"] == ["rear right"] and found["wheels"]["parts"] == ["trailing arm"]
    assert "wheels" in find([at("front left", "steering knuckle", "likely")])


def test_a_frame_warning_needs_more_than_a_weak_suspicion():
    assert find([at("front", "front subframe", "possible"), at("front", "bumper cover")]) == {}
    assert find([at("rear", "rear body panel")])["frame"]["where"] == ["rear"]
    assert find([at("front", "radiator support", result="remove")]) == {}  # crossed out in the second look


def test_other_parts_bring_no_warning():
    for name in ("abs wheel speed sensor", "tailgate strut", "b-pillar trim", "front bumper reinforcement bar", "floor mat",
                 "seat frame rail", "wheel", "wheel arch molding"):
        assert find([at("rear right", name)]) == {}, name


def test_the_warnings_are_part_of_the_normal_way(gemini, make_car):
    gemini.answers = [READING, ASSESSMENT, GUESSES, CHECKED]  # the guess is a control arm at the front left
    a = run_one(from_folder(make_car()), get_model())
    assert list(a["big_warnings"]) == ["wheels"] and a["usage"]["calls"] == 4  # no extra request
    page = to_markdown(a)
    assert "## Big warnings" in page and "front left" in page.split("## Big warnings")[1].split("##")[0]
