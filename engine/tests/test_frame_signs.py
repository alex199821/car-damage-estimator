import json

import pytest

from damage_estimator import frame_signs
from damage_estimator.listing_source import NotAssessable, photos_only
from conftest import TEST_VIN
from test_pipeline import sent

QUESTIONS = frame_signs.load_questions()


def answers(*yes):
    return {frame_signs.field(q): {"sees": "gap", "other_side": "same", "photos": [1],
                                   "answer": "yes" if q["number"] in yes else "no"} for q in QUESTIONS}


def test_one_request_with_the_photos_and_all_questions_only(gemini, make_car, monkeypatch, tmp_path):
    monkeypatch.setattr(frame_signs, "RESULTS", tmp_path / "out")
    gemini.answers = [answers(11)]
    frame_signs.main([str(make_car())])
    saved = json.loads((tmp_path / "out" / "my_car.json").read_text())
    assert saved["bent"] and saved["strong"] == [11] and saved["usage"]["calls"] == 1 and len(saved["answers"]) == len(QUESTIONS)
    text, n_photos = sent(gemini.requests[0])
    assert n_photos == 2 and all(q["question"] in text for q in QUESTIONS)
    assert not any(word in text for word in ("Front end", "Accord", "THE-ANSWER", "SALE-HISTORY", "strong", "Strong"))
    asked = json.dumps(gemini.requests[0]["generationConfig"])
    assert all(frame_signs.field(q) in asked for q in QUESTIONS) and asked.index('"sees"') < asked.index('"answer"')


@pytest.mark.parametrize("yes, bent", [((), False), ((8,), False), ((8, 9), True), ((1,), True), ((10, 11), True)])
def test_one_strong_or_two_weak(yes, bent):
    given = [{"number": q["number"], "strong": q["strong"], "answer": "yes" if q["number"] in yes else "no"} for q in QUESTIONS]
    assert frame_signs.decide(given)["bent"] is bent


def test_a_place_no_photo_shows_is_no_sign():
    assert not frame_signs.decide([{"number": 1, "strong": True, "answer": "no_photo_shows_it"}])["bent"]


def test_a_blind_test_car_is_refused(gemini, make_car):
    with pytest.raises(NotAssessable):
        frame_signs.main([str(make_car(vin_code=TEST_VIN))])
    assert gemini.requests == []


def test_another_model_keeps_its_results_apart(gemini, make_car, monkeypatch, tmp_path):
    monkeypatch.setattr(frame_signs, "RESULTS", tmp_path / "out")
    gemini.answers = [answers()]
    frame_signs.main([str(make_car()), "--model", "google_genai:gemini-4-carbon"])
    saved = json.loads((tmp_path / "out-gemini-4-carbon" / "my_car.json").read_text())
    assert "gemini-4-carbon" in saved["model"] and not (tmp_path / "out").exists()


def test_another_list_of_questions_keeps_its_results_apart(gemini, make_car, monkeypatch, tmp_path):
    monkeypatch.setattr(frame_signs, "RESULTS", tmp_path / "out")
    path = frame_signs.SIGNS / "questions_2.json"
    new = frame_signs.load_questions(path)
    gemini.answers = [{frame_signs.field(q): {"sees": "pink line", "other_side": "none", "photos": [2],
                                              "answer": "yes" if q["number"] == 10 else "no"} for q in new}]
    frame_signs.main([str(make_car()), "--questions", str(path), "--model", "google_genai:gemini-3.5-flash-lite"])
    saved = json.loads((tmp_path / "out-questions_2-gemini-3.5-flash-lite" / "my_car.json").read_text())
    assert saved["strong"] == [10] and len(saved["answers"]) == len(new) == 14 and not (tmp_path / "out").exists()
    assert all(q["question"] in sent(gemini.requests[0])[0] for q in new)
    assert frame_signs.results(questions=path).name == "out-questions_2"


def test_a_car_with_photos_only_is_checked_and_a_blind_one_refused(gemini, make_car, monkeypatch, tmp_path):
    monkeypatch.setattr(frame_signs, "RESULTS", tmp_path / "out")
    car = make_car()
    (car / "listing.json").unlink()
    gemini.answers = [answers()]
    frame_signs.main([str(car)])
    assert json.loads((tmp_path / "out" / "my_car.json").read_text())["photos"] == [p.name for p in photos_only(car)["photos"]]
    photo = photos_only(car)["photos"][0]
    photo.rename(photo.with_name(f"2020-Some-Car-{TEST_VIN}-1{photo.suffix}"))
    with pytest.raises(NotAssessable):
        frame_signs.main([str(car)])
    assert len(gemini.requests) == 1


def test_the_collage_comes_after_the_separate_photos_and_keeps_its_results_apart(gemini, make_car, monkeypatch, tmp_path):
    monkeypatch.setattr(frame_signs, "RESULTS", tmp_path / "out")
    gemini.answers = [answers()]
    frame_signs.main([str(make_car()), "--collage"])
    text, n_photos = sent(gemini.requests[0])
    assert n_photos == 3 and "not further photos" in text  # 2 photos and the collage
    assert (tmp_path / "out-collage" / "my_car.json").exists() and not (tmp_path / "out").exists()


def test_a_crushed_hood_is_a_small_sign_that_needs_a_second_one():
    before, now = (frame_signs.load_questions(frame_signs.SIGNS / f"questions_{n}.json") for n in (3, 4))
    assert now[:-1] == before and now[-1]["name"] == "crushed_hood" and not now[-1]["strong"]

    def bent(*yes):
        return frame_signs.decide([{**q, "answer": "yes" if q["number"] in yes else "no"} for q in now])["bent"]
    assert not bent(16) and bent(13, 16)


def test_torn_and_cracked_metal_is_asked_in_three_questions_and_nothing_else_changed():
    before, now = (frame_signs.load_questions(frame_signs.SIGNS / f"questions_{n}.json") for n in (4, 5))
    assert [q["number"] for q, old in zip(now, before, strict=True) if q != old] == [5, 6, 7]
    assert all("torn, cracked" in q["question"] and {**q, "question": ""} == {**old, "question": ""}
               for q, old in zip(now[4:7], before[4:7]))
