import json

from conftest import ASSESSMENT, PLAIN, READING, part
from damage_estimator.listing_source import from_folder
from damage_estimator.model import get_model
from damage_estimator.pipeline import run_one
from test_pipeline import sent


def test_visible_and_hidden_damage_are_asked_separately(gemini, make_car):
    hidden = [{**part(n, confidence="likely", photos=()), "follows_from": "crushed bumper"}
              for n in ("radiator", "Front bumper cover")]
    seen = {k: v for k, v in part("front bumper cover").items() if k != "confidence"}
    gemini.answers = [READING, {"parts": [seen]}, {**ASSESSMENT, "parts": hidden}]
    a = run_one(from_folder(make_car()), get_model(), in_two_steps=True, **PLAIN)
    # Gemini ignores a field with one fixed value and writes its own: five paid runs were lost to that
    assert not any('"const"' in json.dumps(r["generationConfig"]) for r in gemini.requests)
    _, (visible, n_visible), (behind, n_behind) = map(sent, gemini.requests)
    assert n_visible == n_behind == 2  # both look at the photos
    assert "Front end" not in visible and "bumper torn off" in visible  # what is seen is judged without the listing
    assert "Front end" in behind and "front bumper cover" in behind
    assert [(p["part"], p["confidence"]) for p in a["parts"]] == [("front bumper cover", "seen"), ("radiator", "likely")]
    assert "crushed bumper" in a["parts"][1]["reason"] and a["usage"]["calls"] == 3
