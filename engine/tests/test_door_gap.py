import json

import pytest

from damage_estimator import door_gap, uk_letter
from damage_estimator.listing_source import NotAssessable
from conftest import TEST_VIN
from test_pipeline import sent

EVEN = {"photos": [1], "sees": "thin from top to bottom", "answer": "even"}


def test_asks_only_about_the_gap(gemini, make_car, monkeypatch, tmp_path):
    monkeypatch.setattr(door_gap, "SIGNS", tmp_path)
    gemini.answers = [{"left": {**EVEN, "answer": "uneven"}, "right": EVEN}]
    folder = make_car()
    (folder / "listing.json").unlink()
    door_gap.main([str(folder)])
    saved = json.loads((tmp_path / "results-door_gap-gemini-4-hydrogen" / "my_car.json").read_text())
    assert saved["uneven"] and saved["left"]["answer"] == "uneven" and saved["usage"]["calls"] == 1
    text, n_photos = sent(gemini.requests[0])
    assert n_photos == 2 and "front fender and the front door" in text
    assert not any(word in text.lower() for word in ("my_car", "accord", "insurance", "structur", "crash", "salvage"))


def test_a_blind_test_car_is_refused(gemini, make_car):
    with pytest.raises(NotAssessable):
        door_gap.main([str(make_car(vin_code=TEST_VIN))])
    assert gemini.requests == []


def test_the_rule_adds_uneven_gaps_to_the_letter(monkeypatch, tmp_path, capsys):
    monkeypatch.setattr(door_gap, "SIGNS", tmp_path)
    monkeypatch.setattr(uk_letter, "SIGNS", tmp_path)
    for car, letter, structural, uneven in (("a", "N", "N", True), ("b", "N", "S", False), ("c", "N", "N", False), ("d", "N", "N", True)):
        for folder, answer in ((uk_letter.results(door_gap.HYDROGEN), {"letter": letter}),
                               (uk_letter.results(door_gap.HYDROGEN, 1, "structural"), {"letter": structural}),
                               (door_gap.results(), {"uneven": uneven})):
            folder.mkdir(exist_ok=True)
            (folder / f"{car}.json").write_text(json.dumps(answer))
    truth = tmp_path / "answers.json"
    truth.write_text(json.dumps({"body_bent": {"yes": ["a", "b"], "no": ["c", "d", "not_run"]}}))
    door_gap.main(["--score", "--truth", str(truth)])
    out = capsys.readouterr().out
    assert "S/N says fine, gap uneven: 1 S, 1 N  S:a N:d" in out
    assert "before: S 1 of 2, N 2 of 2" in out and "rule: S 2 of 2, N 1 of 2" in out
