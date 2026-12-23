import json

from conftest import ASSESSMENT, PLAIN
from test_pipeline import sent

from damage_estimator import one_by_one
from damage_estimator.listing_source import from_folder
from damage_estimator.model import get_model
from damage_estimator.pipeline import run_one


def test_each_photo_alone_then_all_together(gemini, make_car, monkeypatch):
    monkeypatch.setattr(one_by_one, "AT_ONCE", 1)  # the stand-in answers in order of arrival
    alone = {"shows": "driver seat", "damage": ["white sheet over the seat"], "unclear": ["may be an airbag"],
             "looks_undamaged": ["dashboard"], "deployed_airbags": []}
    clean = {"shows": "rear", "damage": [], "unclear": [], "looks_undamaged": ["trunk"], "deployed_airbags": []}
    airbags = {"status": "deployed", "which": ["left curtain"], "photos": [1]}
    gemini.answers = [alone, clean, {**ASSESSMENT, "airbags": airbags}]
    a = run_one(from_folder(make_car()), get_model(), each_photo_alone=True, **PLAIN)
    texts = [sent(r) for r in gemini.requests]
    assert [n for _, n in texts] == [1, 1, 2]  # one photo each, then both
    assert all("Front end" not in t for t, _ in texts[:2]) and "Front end" in texts[2][0]
    assert "white sheet over the seat. Unclear: may be an airbag" in texts[2][0] and "HOW THE PHOTO READING" in texts[2][0]
    assert a["airbags"] == airbags  # the look at all photos decides, not the single notes
    assert [n["damage"] for n in a["photo_reading"]["notes"]][1] == "none visible"
    assert a["usage"] == {"calls": 3, "input_tokens": 300, "output_tokens": 30}
    assert '"const"' not in json.dumps([r["generationConfig"] for r in gemini.requests])
