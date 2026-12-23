import json

import pytest

from damage_estimator import body_metal
from damage_estimator.listing_source import NotAssessable
from conftest import TEST_VIN
from test_pipeline import sent

NO = {"why": "no sign", "answer": "not_needed", "where": [], "photos": [], "metal": []}
ANSWER = {"looks": [{"place": "rear right", "photos": [2], "sees": "panel folded", "means": "the panel is welded on"}],
          "welding": {"why": "folded", "answer": "needed", "where": ["rear right"], "photos": [2], "metal": ["right rear side panel"]},
          "bench": NO, "how_to_check": "Measure it."}


def test_one_request_with_the_photos_and_nothing_of_the_answer(gemini, make_car, monkeypatch, tmp_path):
    monkeypatch.setattr(body_metal, "RESULTS", tmp_path / "out")
    gemini.answers = [ANSWER]
    body_metal.main([str(make_car())])
    saved = json.loads((tmp_path / "out" / "my_car.json").read_text())
    assert saved["welding"]["answer"] == "needed" and saved["bench"]["answer"] == "not_needed" and saved["usage"]["calls"] == 1
    text, n_photos = sent(gemini.requests[0])
    assert n_photos == 2 and "Front end" in text and "THE-ANSWER" not in text and "SALE-HISTORY" not in text
    form = json.dumps(gemini.requests[0]["generationConfig"])
    assert form.index('"looks"') < form.index('"welding"')  # the look comes before the answer


def test_a_blind_test_car_is_refused(gemini, make_car):
    with pytest.raises(NotAssessable):
        body_metal.main([str(make_car(vin_code=TEST_VIN))])
    assert gemini.requests == []
