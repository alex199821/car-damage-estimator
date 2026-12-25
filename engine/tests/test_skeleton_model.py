import json

import httpx
import numpy as np
import pytest
from PIL import Image

from damage_estimator import skeleton_model as sm
from damage_estimator.listing_source import NotAssessable


def entry(lot, place="Front End", images=()):
    return {"url": f"https://www.copart.co.uk/lot/{lot}/x", "images_hrs": list(images), "lot_details": {"primary_damage": place}}


@pytest.fixture
def home(monkeypatch, tmp_path):
    for name in ("HOME", "UK", "LISTS"):
        folder = tmp_path / name
        folder.mkdir()
        monkeypatch.setattr(sm, name, folder)

    def lists(s, n, practice=((), ()), locked=((), ()), little=(), writing=()):
        for name, entries in (("structural_good", s), ("nonstructural_good", n)):
            (sm.LISTS / f"{name}.json").write_text(json.dumps(entries))
        for name, (yes, no) in (("answers", practice), ("locked_answers", locked)):
            (sm.UK / f"{name}.json").write_text(json.dumps({"body_bent": {"yes": list(yes), "no": list(no)}}))
        (sm.LISTS / "left_out.json").write_text(json.dumps({lot: "why" for lot in little}))
        (sm.LISTS / "writing_on_paint.json").write_text(json.dumps({"lots": list(writing)}))
    return lists


def test_locked_and_unfit_cars_are_never_used(home):
    home([entry(1), entry(2), entry(3)], [entry(4), entry(5, "Vandalism"), entry(6)],
         practice=(["7"], ["8"]), locked=(["2"], ["6"]), little=["8"], writing=["3"])
    use, out = sm.cars()
    assert {lot: c["letter"] for lot, c in use.items()} == {"1": "S", "4": "N", "7": "S"}
    assert out == {"locked for the final test": ["2", "6"], "writing on the paint": ["3"], "not a crash": ["5"],
                   "little or no damage": ["8"]}


def test_a_car_with_both_letters_stops_it(home):
    home([entry(1)], [entry(1)])
    with pytest.raises(SystemExit, match="both S and N"):
        sm.cars()


@pytest.mark.parametrize("step", ["download", "numbers", "learn"])
def test_no_training_without_copart(step):
    with pytest.raises(SystemExit, match="written yes"):
        sm.main([step])


def test_download_takes_only_own_photos_of_learning_cars_and_stops_when_refused(home):
    own = [f"https://x/ids-c-prod-lpp/{i}.jpg" for i in range(3)]
    home([entry(1, images=[*own, "https://x/ad.jpg"]), entry(2, images=own)], [entry(3, images=own)], locked=(["2"], []))
    asked, answer = [], {"status": 200}

    class Client:
        def get(self, link):
            asked.append(link)
            status = 404 if link == own[1] else answer["status"]
            return httpx.Response(status, headers={"content-type": "image/jpeg"}, content=b"photo")

    sm.download(limit=1, pause=0, client=Client())
    assert sorted(asked) == own and [p.name for p in sorted((sm.HOME / "cars" / "1" / "photos").iterdir())] == ["01.jpg", "03.jpg"]
    answer["status"] = 403
    with pytest.raises(SystemExit, match="403"):
        sm.download(pause=0, client=Client())
    assert len(asked) == 6 and not (sm.HOME / "cars" / "2").exists() and not (sm.HOME / "cars" / "3" / "photos").exists()


def data(sign, n=120, size=300):
    chance = np.random.default_rng(3)
    y = np.arange(n) % 2
    x = chance.normal(size=(n, size))
    x[:, :5] += sign * y[:, None]
    return x, y


def test_it_finds_a_real_sign_and_nothing_in_noise():
    x, y = data(sign=2)  # about 88 of 100 is what this little made-up data allows; 120 cars leave some room for chance
    assert (sm.fair_test(x, y) == y).mean() > 0.75
    x, y = data(sign=0)
    assert 0.3 < (sm.fair_test(x, y) == y).mean() < 0.7  # a leak between learning and testing would push this up


def test_every_car_is_judged_once_and_the_parts_are_even():
    y = np.array([1] * 23 + [0] * 41)
    which = sm.parts(y, 0)
    assert all(4 <= (which[y == 1] == p).sum() <= 5 and 8 <= (which[y == 0] == p).sum() <= 9 for p in range(sm.PARTS))


def test_from_photos_to_letter(home, capsys):
    """The whole way with made-up pictures: S cars have a red photo among gray ones."""
    chance = np.random.default_rng(0)
    lots = [str(100 + i) for i in range(60)]
    home([entry(lot) for lot in lots[:30]], [entry(lot) for lot in lots[30:]], locked=(["999"], []))
    for i, lot in enumerate(lots + ["new", "999"]):
        folder = sm.HOME / "cars" / lot / "photos"
        folder.mkdir(parents=True)
        for k in range(3):
            red = 200 if k == 1 and (i < 30 or lot == "new") else 90
            Image.new("RGB", (64, 48), (red + int(chance.integers(20)), 90, 90)).save(folder / f"{k}.png")

    def encoder(images):
        assert all(image.size == (sm.EDGE, sm.EDGE) for image in images)
        return np.stack([np.asarray(image).mean((0, 1)) for image in images])

    sm.numbers(encoder)
    sm.main(["learn", "--copart-said-yes"])
    assert "S found 30 of 30, N right 30 of 30, false alarms 0" in capsys.readouterr().out
    assert sm.judge(sm.HOME / "cars" / "new", encoder) == "S" and sm.judge(sm.HOME / "cars" / "131", encoder) == "N"
    assert not (sm.HOME / "numbers" / "999.npy").exists()
    with pytest.raises(NotAssessable, match="locked"):
        sm.judge(sm.HOME / "cars" / "999", encoder)
