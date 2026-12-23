from conftest import part
from damage_estimator.areas import areas_of
from damage_estimator.score import compare


def test_parts_are_put_into_areas():
    assert areas_of("radiator, fan and condenser") == ["radiator and fans", "condenser"]
    assert areas_of("bumper cover", "rear left") == ["rear bumper"]
    assert areas_of("steering wheel airbag") == ["airbags"] and areas_of("airbag control module") == ["airbag module"]
    assert areas_of("a-pillar trim") == ["trim"] and areas_of("b-pillar") == ["pillars"]
    assert areas_of("headliner") == ["headliner"] and areas_of("fender liner") == ["liners and shields"]


def test_scoring():
    def real(name, certainty="confirmed"):
        return {"part": name, "position": "front", "action": "replace", "certainty": certainty}
    report = {"external_damage": [real("hood"), real("wiper arms"), real("fender", "suspected")], "cabin_damage": [],
              "hidden_damage": [real("condenser")], "confirmed_undamaged": ["Crash bar"], "airbags": "not deployed"}
    a = {"airbags": {"status": "deployed"},
         "parts": [part("hood"), part("fender"), part("front crash bar"), part("radiator"),
                   part("a/c condenser", confidence="possible")]}
    c = compare(a, report)
    assert c["found"] == ["hood"] and c["missed"] == ["condenser", "wipers"] and c["airbags"] == "WRONG"
    assert c["extra"] == ["radiator and fans"] and c["disproved"] == ["front crash bar (video: Crash bar fine)"]
    c = compare(a, report, {"real": ["radiator and fans"], "wrong": ["hood"]})
    assert c["real, seen in the photos"] == ["radiator and fans"] and not c["extra"] and c["found"] == ["hood"]


def test_the_score_counts_what_the_reader_gets():
    def guess(name, result):
        return {"part": name, "position": "front", "second_look": {"result": result}}
    report = {"external_damage": [], "cabin_damage": [], "confirmed_undamaged": [], "airbags": "not deployed", "hidden_damage": [
        {"part": name, "position": "front", "action": "replace", "certainty": "confirmed"} for name in ("hood", "condenser", "strut")]}
    a = {"airbags": {"status": "not_deployed"}, "possible": [guess("a/c condenser", "keep"), guess("radiator", "remove")],
         "parts": [{**part("hood"), "second_look": {"result": "check"}}, part("strut", confidence="likely")]}
    c = compare(a, report)  # the hood is only to be checked, and the first suspicion about the strut was not repeated
    assert c["found"] == ["condenser"] and c["missed"] == ["hood", "suspension"] and not c["extra"]


def test_an_engine_under_cover_is_not_the_engine():
    assert areas_of("engine under cover") == ["liners and shields"]
    assert areas_of("rear right trailing arm") == ["suspension"]
    assert areas_of("left underhood apron cover") == ["trim"] and areas_of("frunk carpet liner") == ["trim"]
    assert areas_of("left front fender apron") == ["frame"] and areas_of("left frunk apron panel") == ["trim"]
    assert areas_of("windshield washer reservoir") != ["glass"] and areas_of("windshield") == ["glass"]
