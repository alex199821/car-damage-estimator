import json

from conftest import ASSESSMENT, PLAIN, READING, part

from damage_estimator.listing_source import from_folder
from damage_estimator.model import get_model
from damage_estimator.pipeline import run_one
from damage_estimator.report import to_markdown
from damage_estimator.second_look import rule
from test_pipeline import sent
from test_possible import inside

LIST = {**ASSESSMENT, "parts": [part("front bumper cover"), part("front right door"), part("fuel flap"),
                                part("front frame rail", confidence="possible", photos=())]}


def check(i, verdict, sees="it looks like this"):
    return {"id": i, "sees": sees, "verdict": verdict}


def test_wrong_entries_are_crossed_out_and_nothing_is_lost(gemini, make_car):
    gemini.answers = [READING, LIST, {"parts": [inside("control arm"), inside("strut"), inside("blind spot radar sensor")]},
                      {"seen": [check("1", "damaged"), check("2", "only_a_gap", "edge is straight"),
                                check("3", "no_damage", "flap is only open"), check("99", "no_damage")],
                       "guesses": [check("P1", "sign_holds"), check("P2", "weak_sign", "wheel stands straight")]}]
    a = run_one(from_folder(make_car()), get_model())
    assert a["usage"]["calls"] == 4 and a["warnings"] == [w for w in a["warnings"] if "photos" in w]
    assert [p.get("second_look", {}).get("result") for p in a["parts"]] == ["keep", "check", "remove", None]
    assert [p["second_look"]["result"] for p in a["possible"]] == ["keep", "remove", "remove"]
    text, n_photos = sent(gemini.requests[3])
    assert n_photos == 2 and "THE-ANSWER" not in text and "SALE-HISTORY" not in text
    assert "front frame rail" not in text  # an old suspicion is on neither list
    assert "blind spot radar" not in text  # crossed out by a rule, so the AI is not asked
    form = json.dumps(gemini.requests[3]["generationConfig"])
    assert form.index('"sees"') < form.index('"verdict"')
    page = to_markdown(a)
    top, crossed = page.split("## Crossed out in the second look")
    assert "| front bumper cover |" in top and "| control arm |" in top and "fuel flap" not in top and "| strut |" not in top
    assert "front right door (front): edge is straight" in top.split("## Looks crooked, check it")[1]
    assert "front frame rail" not in page  # the first suspicions were never checked, so the reader does not get them
    assert "flap is only open" in crossed and "blind spot radar sensor" in crossed


def test_a_part_without_an_answer_stays(gemini, make_car):
    gemini.answers = [READING, LIST, {"seen": [check("1", "damaged"), check("2", "damaged")], "guesses": []}]
    a = run_one(from_folder(make_car()), get_model(), inside=False)
    assert a["parts"][2]["second_look"]["result"] == "keep" and any("skipped fuel flap (3)" in w for w in a["warnings"])


def test_without_it_everything_is_as_before(gemini, make_car):
    gemini.answers = [READING, LIST]
    a = run_one(from_folder(make_car()), get_model(), **PLAIN)
    assert a["usage"]["calls"] == 2 and "second_look" not in json.dumps(a) and "Crossed out" not in to_markdown(a)


def test_rules_without_the_ai():
    for name in ("rear parking sensors", "front radar sensor", "low-voltage lithium battery", "headliner"):
        assert rule({"part": name})
    for name in ("airbag control module", "high-voltage battery", "hybrid battery pack", "left front strut"):
        assert rule({"part": name}) is None
