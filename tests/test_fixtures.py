from pathlib import Path

import pytest

from runplan.env.check import check
from runplan.env.profile import Profile
from runplan.env.rules import build_rules, load_card

FIXTURES = Path(__file__).parent / "fixtures"

PLANS = {
    "higdon_marathon_novice_1": Profile("marathon", "beginner", 15, 4, 18),
    "higdon_marathon_intermediate_1": Profile("marathon", "intermediate", 24, 5, 18),
    "higdon_half_novice_1_3day": Profile("half", "beginner", 10, 3, 12),
    "higdon_half_novice_1_4day": Profile("half", "beginner", 12, 4, 12),
    "higdon_half_intermediate_1": Profile("half", "intermediate", 17, 5, 12),
}

# Weeks whose tune-up race is not the longest run have no long run in the plan format.
WEEKS_WITHOUT_A_LONG_RUN = {
    "higdon_half_novice_1_3day": 1,
    "higdon_half_novice_1_4day": 1,
    "higdon_half_intermediate_1": 2,
}


def score(name):
    return check((FIXTURES / f"{name}.txt").read_text(), build_rules(PLANS[name]))


@pytest.mark.parametrize("name", PLANS)
def test_published_plan_passes_every_gate_and_rule(name):
    result = score(name)
    assert result.failed_gate is None
    imperfect = {rule: s for rule, s in result.scores.items() if s < 1.0}
    assert set(imperfect) <= {"one_long_run"}, imperfect
    assert result.reward >= 0.98


@pytest.mark.parametrize("name", PLANS)
def test_only_tune_up_weeks_cost_the_one_long_run_rule(name):
    build_weeks = PLANS[name].weeks_to_race - 1
    expected = 1 - WEEKS_WITHOUT_A_LONG_RUN.get(name, 0) / build_weeks
    assert score(name).scores["one_long_run"] == pytest.approx(expected)


@pytest.mark.parametrize("name", PLANS)
def test_every_rule_in_the_card_is_scored(name):
    scores = score(name).scores
    assert set(scores) == {spec["id"] for spec in load_card()["rules"]}
    assert all(0.0 <= s <= 1.0 for s in scores.values())
