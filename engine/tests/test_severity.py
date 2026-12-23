"""The rule must keep giving the training cars the severity they were sorted by. Training cars only, never test cars."""
import csv
import json
import re
from pathlib import Path

import pytest

from damage_estimator.severity import severity

TRAINING = Path(__file__).resolve().parents[2] / "learning_cars"
# report.json describes the airbags in words; this is how those words were read when the cars were sorted
NO_AIRBAG = re.compile(r"^(not deployed|unknown|not mentioned|no deployment|none|no airbags|not checked)", re.I)


@pytest.mark.skipif(not TRAINING.exists(), reason="no training cars here")
def test_training_cars_keep_their_severity():
    checked = 0
    for row in csv.DictReader((TRAINING / "index.csv").open()):
        r = json.loads((TRAINING / row["folder"] / "report.json").read_text())
        parts = r["external_damage"] + r["cabin_damage"] + r["hidden_damage"]
        if parts:
            deployed = not NO_AIRBAG.search(r["airbags"] or "unknown")
            assert severity(parts, deployed, "rollover" in r["loss_type"]) == row["severity"], row["folder"]
            checked += 1
    assert checked == 56
