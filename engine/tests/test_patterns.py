import json

import pytest

from damage_estimator import patterns
from damage_estimator.listing_source import from_folder
from damage_estimator.model import get_model
from damage_estimator.pipeline import run_one
from conftest import ASSESSMENT, PLAIN, READING
from test_pipeline import sent


@pytest.mark.skipif(not patterns.LEARNING.exists(), reason="no learning cars here")
def test_the_tested_cars_are_not_in_the_patterns():
    made = patterns.build()
    assert len(made["cars_used"]) == 34 and not set(made["cars_used"]) & set(patterns.TESTED_ON)
    assert json.loads(patterns.FILE.read_text()) == made


def test_patterns_reach_the_second_question_only_when_given(gemini, make_car):
    gemini.answers = [READING, ASSESSMENT] * 2
    text = patterns.as_text({"signs": [{"sign": "the front was hit", "cars": 9, "also_damaged": {"axles": 3}}]})
    run_one(from_folder(make_car()), get_model(), patterns=text, **PLAIN)
    run_one(from_folder(make_car(name="other")), get_model(), **PLAIN)
    said = [sent(r)[0] for r in gemini.requests]
    assert ["axles 3 of 9" in s for s in said] == [False, True, False, False] and "EARLIER CARS" not in said[3]
