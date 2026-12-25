import json

import pytest

from damage_estimator import uk_letter
from damage_estimator.listing_source import NotAssessable
from conftest import TEST_VIN
from test_pipeline import sent

ANSWER = {"damage": "front hit", "structure": "none", "photos": [1], "why": "only screwed-on parts", "letter": "N"}


def test_one_request_with_the_photos_and_the_question_only(gemini, make_car, monkeypatch, tmp_path):
    monkeypatch.setattr(uk_letter, "SIGNS", tmp_path)
    gemini.answers = [ANSWER]
    folder = make_car()
    (folder / "listing.json").unlink()
    uk_letter.main([str(folder), "--model", "google_genai:gemini-4-carbon"])
    saved = json.loads((tmp_path / "results-uk_letter-gemini-4-carbon" / "my_car.json").read_text())
    assert saved["letter"] == "N" and saved["usage"]["calls"] == 1 and "gemini-4-carbon" in saved["model"]
    text, n_photos = sent(gemini.requests[0])
    assert n_photos == 2 and "S or N, and why?" in text
    assert not any(word in text for word in ("my_car", "Accord", "THE-ANSWER", "SALE-HISTORY"))
    asked = json.dumps(gemini.requests[0]["generationConfig"])
    assert asked.index('"why"') < asked.index('"letter"')


def test_a_blind_test_car_is_refused(gemini, make_car):
    with pytest.raises(NotAssessable):
        uk_letter.main([str(make_car(vin_code=TEST_VIN))])
    assert gemini.requests == []


def test_score_counts_both_letters(monkeypatch, tmp_path, capsys):
    monkeypatch.setattr(uk_letter, "SIGNS", tmp_path)
    (tmp_path / "results-uk_letter").mkdir()
    for car, letter in (("1", "S"), ("2", "N"), ("3", "N")):
        (tmp_path / "results-uk_letter" / f"{car}.json").write_text(json.dumps({"letter": letter}))
    truth = tmp_path / "answers.json"
    truth.write_text(json.dumps({"body_bent": {"yes": ["1", "2"], "no": ["3", "not_run"]}}))
    uk_letter.main(["--score", "--truth", str(truth)])
    assert "S cars found: 1 of 2, N cars right: 1 of 1" in capsys.readouterr().out


def test_two_of_three_runs_decide(monkeypatch, tmp_path, capsys):
    monkeypatch.setattr(uk_letter, "SIGNS", tmp_path)
    for run, letters in ((1, "NNN"), (2, "SNS"), (3, "S")):  # car c has no third run yet
        uk_letter.results(run_number=run).mkdir()
        for car, letter in zip("abc", letters):
            (uk_letter.results(run_number=run) / f"{car}.json").write_text(json.dumps({"letter": letter}))
    truth = tmp_path / "answers.json"
    truth.write_text(json.dumps({"body_bent": {"yes": ["a", "c"], "no": ["b"]}}))
    uk_letter.main(["--score", "--truth", str(truth)])
    out = capsys.readouterr().out
    assert "said: S right runs: NSS" in out and "said: split WRONG runs: NS" in out and "N cars right: 1 of 1" in out


def test_a_second_run_keeps_the_first(gemini, make_car, monkeypatch, tmp_path):
    monkeypatch.setattr(uk_letter, "SIGNS", tmp_path)
    gemini.answers = [ANSWER, {**ANSWER, "letter": "S"}]
    folder = str(make_car())
    uk_letter.main([folder])
    uk_letter.main([folder, "--run", "2"])
    letters = [json.loads((tmp_path / d / "my_car.json").read_text())["letter"] for d in ("results-uk_letter", "results-uk_letter-run2")]
    assert letters == ["N", "S"]


@pytest.mark.parametrize("version, answer, letter", [("structural", "yes", "S"), ("workshop", "no", "N"), ("hidden", "yes", "S"),
                                                     ("proof", "yes", "N"), ("proof", "no", "S"), ("fixed_price", "no", "N")])
def test_the_other_wordings_become_a_letter(gemini, make_car, monkeypatch, tmp_path, version, answer, letter):
    monkeypatch.setattr(uk_letter, "SIGNS", tmp_path)
    gemini.answers = [{"damage": "front hit", "photos": [1], "why": "bent rail", "answer": answer}]
    uk_letter.main([str(make_car()), "--version", version])
    assert json.loads((tmp_path / f"results-uk_letter-{version}" / "my_car.json").read_text())["letter"] == letter
    text, n_photos = sent(gemini.requests[0])
    question = json.loads((uk_letter.ENGINE / "data/frame_signs/direct_questions.json").read_text())["versions"][version]["question"]
    assert n_photos == 2 and question in text and "S or N" not in text and "Accord" not in text
