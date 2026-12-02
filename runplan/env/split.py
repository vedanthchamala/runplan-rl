import random

from runplan.env.profile import Profile, sample_profile

HELD_OUT_WEEKS = {"half": 10, "marathon": 15}


def is_held_out(profile: Profile) -> bool:
    return profile.weeks_to_race == HELD_OUT_WEEKS[profile.race]


def sample_train_profile(rng: random.Random) -> Profile:
    while True:
        profile = sample_profile(rng)
        if not is_held_out(profile):
            return profile


def test_profiles(n: int, seed: int) -> list[Profile]:
    rng = random.Random(seed)
    seen: dict[Profile, None] = {}
    while len(seen) < n:
        profile = sample_profile(rng)
        if is_held_out(profile):
            seen[profile] = None
    return list(seen)
