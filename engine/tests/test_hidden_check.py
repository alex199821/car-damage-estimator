import json

from conftest import ASSESSMENT, PLAIN, READING
from PIL import Image

from damage_estimator import photos
from damage_estimator.listing_source import from_folder
from damage_estimator.model import get_model
from damage_estimator.pipeline import run_one
from damage_estimator.report import to_markdown
from damage_estimator.score import SYSTEMS, systems
from test_pipeline import sent


def system(verdict):
    return {"reason": "the wheel leans", "verdict": verdict, "parts_at_risk": ["front subframe"], "how_to_check": "lift it"}


def test_four_systems_are_answered_before_the_parts(gemini, make_car):
    answer = {"systems": {n: system("likely_damaged" if n.startswith("frame") else "no_sign") for n in SYSTEMS}, **ASSESSMENT}
    gemini.answers = [READING, answer, READING, ASSESSMENT]
    a = run_one(from_folder(make_car()), get_model(), check_hidden=True, **PLAIN)
    assert a["usage"]["calls"] == 2 and a["systems"]["frame_and_body_structure"]["verdict"] == "likely_damaged"
    config = json.dumps(gemini.requests[1]["generationConfig"])
    assert config.index('"suspension_and_steering"') < config.index('"loss_type"') and '"const"' not in config
    assert list(answer) != list(ASSESSMENT) and "FOUR SYSTEMS FIRST" in sent(gemini.requests[1])[0]
    assert "| frame and body structure | **likely damaged** | front subframe |" in to_markdown(a)
    plain = run_one(from_folder(make_car(name="other")), get_model(), **PLAIN)  # the old way stays as it was
    assert "systems" not in plain and "FOUR SYSTEMS FIRST" not in sent(gemini.requests[3])[0]
    report = {"external_damage": [], "cabin_damage": [], "hidden_damage": [
        {"part": p, "certainty": "confirmed", "action": "replace", "cause": "collision"}
        for p in ("front subframe", "radiator support", "airbag control module")]}
    assert [n for n, (hurt, _) in systems(a, report).items() if hurt] == ["frame_and_body_structure"]


def test_closer_look_enlarges_large_photos_only(gemini, make_car):
    folder = make_car()
    Image.new("RGB", (2400, 1800), (0, 0, 200)).save(folder / "photos" / "2.jpg")
    gemini.answers = [READING, ASSESSMENT]
    run_one(from_folder(folder), get_model(), closer_look=True, **PLAIN)
    (reading, n_reading), (assessing, n_assessing) = map(sent, gemini.requests)
    assert n_reading == 6 and n_assessing == 2  # 2 photos + 4 sections of the large one; the assessment gets whole photos
    assert "Photo 2, enlarged, top left" in reading and "Photo 1, enlarged" not in reading and "enlarged" not in assessing
    assert photos.ENLARGE_FROM < photos.MAX_EDGE
