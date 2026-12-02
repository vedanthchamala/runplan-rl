import random

from runplan.env.profile import WEEKS_TO_RACE, Profile
from runplan.env.split import (
    HELD_OUT_WEEKS,
    is_held_out,
    sample_train_profile,
    test_profiles,
)

test_profiles.__test__ = False


def test_held_out_weeks_are_inside_each_races_range_and_not_at_an_edge():
    for race, weeks in HELD_OUT_WEEKS.items():
        low, high = WEEKS_TO_RACE[race]
        assert low < weeks < high


def test_a_runner_is_held_out_by_weeks_to_race_alone():
    assert is_held_out(Profile("marathon", "beginner", 20, 4, 15))
    assert not is_held_out(Profile("marathon", "beginner", 20, 4, 14))
    assert is_held_out(Profile("half", "advanced", 40, 6, 10))
    assert not is_held_out(Profile("half", "advanced", 40, 6, 15 - 4))


def test_training_runners_are_never_held_out():
    rng = random.Random(0)
    runners = [sample_train_profile(rng) for _ in range(2000)]
    assert not any(is_held_out(p) for p in runners)
    assert {p.race for p in runners} == set(HELD_OUT_WEEKS)


def test_test_set_is_held_out_distinct_and_fixed_by_its_seed():
    runners = test_profiles(200, 0)
    assert len(set(runners)) == 200
    assert all(is_held_out(p) for p in runners)
    assert runners == test_profiles(200, 0)
    assert runners[:50] == test_profiles(50, 0)
    assert {p.race for p in runners} == set(HELD_OUT_WEEKS)
    assert {p.days_available for p in runners} == {3, 4, 5, 6}
