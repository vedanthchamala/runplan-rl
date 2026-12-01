import random

import pytest

from runplan.env.profile import (
    EXPERIENCE,
    MAX_WEEKLY_MILES_BY_DAYS,
    RACE_MILES,
    WEEKLY_MILES,
    Profile,
    sample_profile,
)


def test_sampling_is_deterministic_for_a_seed():
    a = [sample_profile(random.Random(7)) for _ in range(3)]
    b = [sample_profile(random.Random(7)) for _ in range(3)]
    assert a == b


def test_sampled_profiles_are_valid_and_varied():
    rng = random.Random(0)
    profiles = [sample_profile(rng) for _ in range(500)]
    assert {p.race for p in profiles} == set(RACE_MILES)
    assert {p.experience for p in profiles} == set(EXPERIENCE)
    assert {p.days_available for p in profiles} == {3, 4, 5, 6}
    assert all(8 <= p.weeks_to_race <= 18 for p in profiles)


def test_weekly_miles_stay_in_range_and_under_the_cap_for_the_days():
    rng = random.Random(1)
    for _ in range(2000):
        p = sample_profile(rng)
        low, high = WEEKLY_MILES[p.race][p.experience]
        assert low <= p.weekly_miles <= high
        assert p.weekly_miles <= MAX_WEEKLY_MILES_BY_DAYS[p.experience][p.days_available]


def test_every_experience_level_can_draw_three_to_six_days():
    for by_days in MAX_WEEKLY_MILES_BY_DAYS.values():
        assert set(by_days) == {3, 4, 5, 6}
    rng = random.Random(2)
    seen = {(p.experience, p.days_available) for p in (sample_profile(rng) for _ in range(2000))}
    assert len(seen) == 12


def test_every_range_leaves_room_under_every_cap():
    for by_experience in WEEKLY_MILES.values():
        for experience, (low, _) in by_experience.items():
            assert low <= min(MAX_WEEKLY_MILES_BY_DAYS[experience].values())


def test_rejects_unknown_race():
    with pytest.raises(ValueError):
        Profile("5k", "beginner", 10, 3, 8)
