from damage_estimator.behind_wheel import TEST_CARS, build, kinds_of, usual

COUNTS = {"cars": 10, "broken": {"drive shaft": 7, "arm": 6, "spring or shock": 4, "hub part": 2, "steering rod": 3}}


def test_a_name_can_stand_for_two_parts_or_none():
    assert kinds_of("control arm and tie rod") == {"arm", "steering rod"}
    assert kinds_of("rear knuckle and strut") == {"hub part", "spring or shock"}
    for name in ("air suspension strut sensor", "strut tower", "tailgate strut", "armrest", "subframe"):
        assert kinds_of(name) == set(), name


def test_only_parts_that_this_wheel_has():
    assert usual("front right", "All wheel drive", COUNTS) == {
        "about": 2, "parts": ["drive shaft", "arm", "spring or shock", "steering rod", "hub part"]}
    assert usual("rear right", "Front wheel drive", COUNTS) == {"about": 1, "parts": ["arm", "spring or shock", "hub part"]}
    assert "drive shaft" in usual("rear right", "Rear wheel drive", COUNTS)["parts"]
    assert "drive shaft" not in usual("front left", "Rear wheel drive", COUNTS)["parts"]
    assert len(usual("place not clear", None, COUNTS)["parts"]) == 5  # nothing known: nothing left out


def test_the_test_cars_are_not_counted():
    made = build()
    assert made["cars"] == len(made["cars_used"]) and not set(made["cars_used"]) & set(TEST_CARS)
