import json

from conftest import ASSESSMENT, CHECKED, GUESSES, PLAIN, READING, part

from damage_estimator.listing_source import from_folder
from damage_estimator.model import get_model
from damage_estimator.pipeline import run_one
from damage_estimator.possible import with_belts
from damage_estimator.report import named, to_markdown
from test_pipeline import sent


def inside(name, photo=1):
    return {"photo": photo, "sign": "left front wheel leans inward", "part": name, "position": "front left", "where": "hidden",
            "damage": "bent", "link": "the arm holds the wheel upright"}


def test_damage_inside_needs_a_sign_in_a_real_photo(gemini, make_car):
    gemini.answers = [READING, ASSESSMENT, {"parts": [inside("control arm"), inside("horn", photo=9)]}, READING, ASSESSMENT]
    a = run_one(from_folder(make_car()), get_model(), look_again=False)
    assert a["usage"]["calls"] == 3 and len(a["parts"]) == len(ASSESSMENT["parts"])
    assert [p["part"] for p in a["possible"]] == ["control arm"]  # the car has 2 photos, so photo 9 shows nothing
    text, n_photos = sent(gemini.requests[2])
    assert n_photos == 2 and "THE-ANSWER" not in text and "SALE-HISTORY" not in text
    seen, suspected = text.split("DAMAGE ALREADY SEEN")[1].split("FIRST SUSPICIONS\n")
    assert "front bumper cover" in seen and "front frame rail" not in seen
    assert "front frame rail" in suspected.split("PHOTO READING")[0]
    form = json.dumps(gemini.requests[2]["generationConfig"])
    assert form.index('"sign"') < form.index('"part"') and "chance" not in form
    assert "| control arm | front left | bent | left front wheel leans inward | 1 |" in to_markdown(a)
    plain = run_one(from_folder(make_car(name="other")), get_model(), **PLAIN)  # the old way stays as it was
    assert "possible" not in plain and plain["usage"]["calls"] == 2


def test_no_suspicions_is_said_plainly(gemini, make_car):
    gemini.answers = [READING, {**ASSESSMENT, "parts": [part("hood")]}, {"parts": []}]
    a = run_one(from_folder(make_car()), get_model(), look_again=False)
    assert a["possible"] == [] and "FIRST SUSPICIONS\nnone" in sent(gemini.requests[2])[0]
    assert "Probably broken inside" not in to_markdown(a)


def test_drawings_go_only_to_the_question_about_the_inside(gemini, make_car):
    folder = make_car()
    (folder / "drawings").mkdir()
    for n in (1, 2):
        (folder / "drawings" / f"{n}.jpg").write_bytes((folder / "photos" / "1.jpg").read_bytes())
    gemini.answers = [READING, ASSESSMENT, {"parts": [inside("control arm", photo=2), inside("horn", photo=3)]}]
    a = run_one(from_folder(folder), get_model(), look_again=False)
    assert [sent(r)[1] for r in gemini.requests] == [2, 2, 4]
    text = sent(gemini.requests[2])[0]
    assert "2 drawings of this model" in text and text.index("Photo 2:") < text.index("Drawing 1:")
    assert [p["part"] for p in a["possible"]] == ["control arm"]  # the first drawing is not photo 3


def test_a_fired_airbag_always_brings_the_seat_belts():
    def seen(name, result="keep"):
        return {**part(name, photos=(2,)), "second_look": {"result": result, "verdict": "", "sees": ""}}

    def guess(name):
        return {**inside(name), "second_look": {"result": "keep", "verdict": "sign_holds", "sees": ""}}

    arm, module = guess("control arm"), guess("airbag control module")
    found = with_belts([seen("left curtain airbag")], [arm])
    assert [g["part"] for g in found] == ["control arm", "seat belts"] and found[1]["photo"] == 2
    assert named({"parts": [], "possible": found}) == found  # the reader is told
    one = with_belts([seen("left curtain airbag")], [guess("driver seat belt"), arm])  # one entry instead of single belts
    assert [g["part"] for g in one] == ["control arm", "seat belts"] and "driver seat belt" in one[1]["link"]
    assert with_belts([], [guess("left curtain airbag")])[-1]["part"] == "seat belts"  # a guessed airbag counts too
    assert with_belts([seen("curtain airbag", "remove")], [arm]) == [arm]  # a crossed-out airbag did not fire
    assert with_belts([seen("hood")], [module]) == [module]  # the module is no airbag
    assert with_belts([seen("curtain airbag"), seen("driver seat belt")], [arm]) == [arm]  # already seen


def test_the_belt_rule_is_part_of_the_normal_way(gemini, make_car):
    listed = {**ASSESSMENT, "parts": [part("driver airbag"), part("left headlight")]}
    gemini.answers = [READING, listed, GUESSES, CHECKED]
    a = run_one(from_folder(make_car()), get_model())
    assert [p["part"] for p in a["possible"]] == ["control arm", "seat belts"] and a["usage"]["calls"] == 4
    assert "| seat belts | whole car | locked or fired | an airbag has fired | 1 |" in to_markdown(a)
