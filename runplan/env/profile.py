import random
from dataclasses import dataclass

RACE_MILES = {"half": 13.1, "marathon": 26.2}
EXPERIENCE = ("beginner", "intermediate", "advanced")

WEEKLY_MILES = {
    "half": {"beginner": (9, 18), "intermediate": (14, 30), "advanced": (28, 50)},
    "marathon": {"beginner": (15, 25), "intermediate": (20, 40), "advanced": (30, 60)},
}
MAX_WEEKLY_MILES_BY_DAYS = {
    "beginner": {3: 21, 4: 24, 5: 25, 6: 25},
    "intermediate": {3: 27, 4: 32, 5: 37, 6: 40},
    "advanced": {3: 33, 4: 42, 5: 50, 6: 60},
}
WEEKS_TO_RACE = {"half": (8, 12), "marathon": (12, 18)}


@dataclass(frozen=True)
class Profile:
    race: str
    experience: str
    weekly_miles: int
    days_available: int
    weeks_to_race: int

    def __post_init__(self):
        if self.race not in RACE_MILES:
            raise ValueError(f"unknown race: {self.race}")
        if self.experience not in EXPERIENCE:
            raise ValueError(f"unknown experience: {self.experience}")
        if not 1 <= self.days_available <= 7:
            raise ValueError(f"days_available out of range: {self.days_available}")
        if self.weekly_miles < 0 or self.weeks_to_race < 1:
            raise ValueError("weekly_miles and weeks_to_race must be positive")


def sample_profile(rng: random.Random) -> Profile:
    race = rng.choice(list(RACE_MILES))
    experience = rng.choice(EXPERIENCE)
    days_available = rng.choice(list(MAX_WEEKLY_MILES_BY_DAYS[experience]))
    low, high = WEEKLY_MILES[race][experience]
    high = min(high, MAX_WEEKLY_MILES_BY_DAYS[experience][days_available])
    return Profile(
        race=race,
        experience=experience,
        weekly_miles=rng.randint(low, high),
        days_available=days_available,
        weeks_to_race=rng.randint(*WEEKS_TO_RACE[race]),
    )
