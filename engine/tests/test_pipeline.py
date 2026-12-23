import json

import pytest
from PIL import Image

from conftest import ASSESSMENT, NORMAL, PLAIN, READING, TEST_VIN
from damage_estimator import assess, photos
from damage_estimator.listing_source import NotAssessable, from_folder
from damage_estimator.model import get_model
from damage_estimator.pipeline import run_one
from damage_estimator.report import named, to_markdown


def sent(request):
    """(the text, the number of photos) of one request."""
    parts = [p for c in request["contents"] for p in c["parts"]]
    return "\n".join(p.get("text", "") for p in parts), sum("inlineData" in p for p in parts)


def test_a_car_from_folder_to_assessment(gemini, make_car):
    gemini.answers = [*NORMAL]
    a = run_one(from_folder(make_car()), get_model())
    (first, _), (second, _), (third, _), (fourth, _) = map(sent, gemini.requests)
    assert [n for _, n in map(sent, gemini.requests)] == [2, 2, 2, 2]  # every question comes with the photos
    assert "Photo 1:" in first and "Photo 2:" in first
    assert "Front end" not in first  # the first look gets the photos only
    assert "Front end" in second and "Accord" in second and "bumper torn off" in second
    for request in gemini.requests:  # answers follow the schema, not free text
        assert request["generationConfig"]["responseMimeType"] == "application/json"
    assert [p["certainty"] for p in a["parts"]] == ["confirmed", "confirmed", "suspected"]
    assert a["parts"][1]["photos"] == [1] and any("do not exist" in w for w in a["warnings"])  # photo 9
    assert "DAMAGE ALREADY SEEN" in third and "LIST OF GUESSES" in fourth and "control arm" in fourth
    assert [p["part"] for p in named(a)] == ["front bumper cover", "control arm"]  # the headlight was crossed out
    assert a["usage"] == {"calls": 4, "input_tokens": 400, "output_tokens": 40}


def test_the_answer_and_the_sale_history_never_reach_the_model(gemini, make_car):
    gemini.answers = [*NORMAL]
    run_one(from_folder(make_car()), get_model())
    everything = json.dumps(gemini.requests)
    assert len(gemini.requests) == 4
    for secret in ("THE-ANSWER", "SALE-HISTORY", "SOURCE-PAGE", "PHOTO-LINK"):
        assert secret not in everything


def test_an_unreadable_answer_is_asked_for_once_more(gemini, make_car):
    gemini.answers = [READING, "{broken", ASSESSMENT]
    assert run_one(from_folder(make_car()), get_model(), **PLAIN)["usage"]["calls"] == 3
    gemini.answers = ["{broken", "{broken"]
    with pytest.raises(ValueError, match="unreadable"):
        run_one(from_folder(make_car(name="other")), get_model())


def test_blind_test_cars_are_refused(make_car):
    folder = make_car(vin_code=TEST_VIN.lower())
    with pytest.raises(NotAssessable, match="blind-test"):
        from_folder(folder)
    assert from_folder(folder, blind_test=True)["vin"] == TEST_VIN


def test_nothing_is_assessed_without_photos(gemini, make_car):
    with pytest.raises(NotAssessable, match="No photos"):
        from_folder(make_car(photos=0))
    assert assess.main([str(make_car(photos=0, name="other"))]) == 1
    assert not gemini.requests


def test_the_photos_come_first_and_few_photos_are_flagged(gemini, make_car):
    gemini.answers = [*NORMAL]
    a = run_one(from_folder(make_car()), get_model())
    parts = [p for c in gemini.requests[1]["contents"] for p in c["parts"]]
    assert "inlineData" in parts[1] and "LISTING" in parts[-1]["text"]
    assert any("Only 2 photos" in w for w in a["warnings"])
    assert "Hit at the front left." in to_markdown(a)


def test_a_wrong_vin_is_reported(gemini, make_car):
    gemini.answers = [*NORMAL]
    a = run_one(from_folder(make_car(year=2021)), get_model())
    assert "The listing says 2021, the VIN says 2003." in a["warnings"]


def test_photos_keep_their_order_and_large_ones_shrink(make_car, tmp_path):
    folder = make_car(photos=11)
    assert [p.name for p in from_folder(folder)["photos"]] == [f"{n}.jpg" for n in range(1, 12)]
    small, big = folder / "photos" / "1.jpg", tmp_path / "big.png"
    assert photos.base64.b64decode(photos.load(small).split(",")[1]) == small.read_bytes()  # sent as saved
    Image.new("RGB", (5000, 2500)).save(big)
    image = Image.open(photos.io.BytesIO(photos.base64.b64decode(photos.load(big).split(",")[1])))
    assert image.size == (2048, 1024) and image.format == "JPEG"


def test_the_command_writes_the_report_and_goes_on_after_a_bad_car(gemini, make_car, monkeypatch, tmp_path, capsys):
    monkeypatch.setattr(assess, "RESULTS", tmp_path / "out")
    gemini.answers = [*NORMAL]
    assert assess.main([str(tmp_path / "missing"), str(make_car())]) == 1
    assert "no listing.json" in capsys.readouterr().err
    assert json.loads((tmp_path / "out/my_car/assessment.json").read_text())["key"] == "my_car"
    page = (tmp_path / "out/my_car/assessment.md").read_text()
    assert "## Damage seen (1)" in page and "## Probably broken inside (1)" in page and "## Crossed out" in page


def test_the_command_can_leave_out_the_guesses_and_the_second_look(gemini, make_car, monkeypatch, tmp_path):
    monkeypatch.setattr(assess, "RESULTS", tmp_path / "out")
    gemini.answers = [READING, ASSESSMENT]
    assert assess.main(["--no-inside", "--no-second-look", str(make_car())]) == 0
    assert len(gemini.requests) == 2
    assert "## Damage seen (2)" in (tmp_path / "out/my_car/assessment.md").read_text()
