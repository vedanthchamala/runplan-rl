import pytest

from runplan.env.check import SCORERS
from runplan.env.profile import Profile
from runplan.env.rules import build_rules, load_card

RUNNER = Profile("marathon", "intermediate", 24, 4, 16)


def params(built, rule_id):
    return next(r for r in built.rules if r.id == rule_id).params


def test_gate_parameters_come_from_the_profile():
    built = build_rules(RUNNER)
    assert (built.weeks, built.max_run_days, built.race_miles) == (16, 4, 26.2)
    assert built.card_version == load_card()["version"]


def test_keyed_rules_resolve_to_this_runners_values():
    built = build_rules(RUNNER)
    assert params(built, "peak_weekly_floor") == {"value": 36}
    assert params(built, "build_streak_cap") == {"value": 3}
    assert params(built, "longest_run_range") == {"min": 16, "max": 22}
    assert params(built, "taper")["peak_weeks_before_race"] == 2


def test_start_range_is_scaled_by_current_weekly_miles():
    start = params(build_rules(RUNNER), "start_near_current")
    assert start == pytest.approx({"min": 19.2, "max": 27.6})


def test_days_change_the_peak_floor():
    six_days = Profile("marathon", "intermediate", 24, 6, 16)
    assert params(build_rules(six_days), "peak_weekly_floor") == {"value": 50}


def test_experience_changes_nothing_in_v1():
    for experience in ("beginner", "advanced"):
        assert build_rules(Profile("marathon", experience, 24, 4, 16)) == build_rules(RUNNER)


def test_same_profile_builds_the_same_rules():
    assert build_rules(RUNNER) == build_rules(Profile("marathon", "intermediate", 24, 4, 16))


def test_every_rule_carries_the_default_falloff_unless_it_sets_its_own():
    card = load_card()
    specs = {spec["id"]: spec for spec in card["rules"]}
    for rule in build_rules(RUNNER).rules:
        assert rule.falloff == specs[rule.id].get("falloff", card["scoring"]["falloff"])


def test_days_outside_the_tables_are_an_error():
    with pytest.raises(ValueError, match="days_available=7"):
        build_rules(Profile("marathon", "advanced", 50, 7, 16))


def test_every_rule_in_the_card_has_a_scorer():
    assert {spec["id"] for spec in load_card()["rules"]} == set(SCORERS)
