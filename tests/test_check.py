from pathlib import Path

import pytest

from runplan.env.check import _at_least, _at_most, check
from runplan.env.parse import Day, Plan, Week, format_plan, parse_plan
from runplan.env.profile import Profile
from runplan.env.rules import build_rules

TUE, THU, SAT, SUN = 1, 3, 5, 6

NOVICE = parse_plan((Path(__file__).parent / "fixtures/higdon_marathon_novice_1.txt").read_text())
FOUR_DAYS = build_rules(Profile("marathon", "beginner", 15, 4, 18))
FIVE_DAYS = build_rules(Profile("marathon", "beginner", 15, 5, 18))


def swap(plan, *changes):
    weeks = [list(w.days) for w in plan.weeks]
    for week, day, new in changes:
        weeks[week - 1][day] = new
    return Plan(tuple(Week(tuple(days), sum(d.miles for d in days)) for days in weeks))


def grade(plan, built=FOUR_DAYS):
    return check(format_plan(plan), built)


def changed(result, baseline):
    return {rule for rule, s in result.scores.items() if s != baseline.scores[rule]}


BASELINE = grade(NOVICE)
HELD_OUT = {"min_run_length", "pre_race_day_light"}


def test_slide_is_linear_and_reaches_zero_at_the_falloff():
    assert _at_least(36, 36, 0.25) == 1.0
    assert _at_least(33, 36, 0.25) == pytest.approx(2 / 3)
    assert _at_least(27, 36, 0.25) == 0.0
    assert _at_most(45, 40, 0.25) == pytest.approx(0.5)
    assert _at_most(60, 40, 0.25) == 0.0


def test_unparseable_output_fails_the_first_gate():
    result = check("Here is your plan! Week one: run a bit.", FOUR_DAYS)
    assert (result.reward, result.failed_gate, result.scores) == (0.0, "parses", {})


def test_wrong_number_of_weeks_fails():
    lines = format_plan(NOVICE).splitlines()
    assert check("\n".join(lines[:-1]), FOUR_DAYS).failed_gate == "week_count"
    assert check("\n".join(lines[1:]), FOUR_DAYS).failed_gate == "parses"


def test_more_run_days_than_available_fails():
    result = grade(swap(NOVICE, (1, SUN, Day("easy", 2))))
    assert (result.reward, result.failed_gate) == (0.0, "run_days")


def test_race_must_be_the_right_distance_and_only_in_the_final_week():
    assert grade(swap(NOVICE, (18, SUN, Day("race", 13.1)))).failed_gate == "race_day"
    assert grade(swap(NOVICE, (18, SUN, Day("long", 26.2)))).failed_gate == "race_day"
    assert grade(swap(NOVICE, (8, SUN, Day("race", 26.2)))).failed_gate == "race_day"
    assert grade(swap(NOVICE, (18, SUN, Day("race", 26)))).failed_gate is None


def test_a_low_peak_loses_only_the_peak_rule_and_only_partly():
    six_days = build_rules(Profile("marathon", "beginner", 15, 6, 18))
    result = grade(NOVICE, six_days)
    assert changed(result, BASELINE) == {"peak_weekly_floor"}
    assert result.scores["peak_weekly_floor"] == pytest.approx(1 - (50 - 40) / (0.25 * 50))
    assert 0 < result.reward < 1


def test_starting_below_current_mileage_slides():
    result = grade(NOVICE, build_rules(Profile("marathon", "beginner", 20, 4, 18)))
    assert changed(result, BASELINE) == {"start_near_current"}
    assert result.scores["start_near_current"] == pytest.approx(0.75)


def test_a_wrong_stated_total_loses_only_that_rule():
    weeks = list(NOVICE.weeks)
    weeks[0] = Week(weeks[0].days, 20)
    result = grade(Plan(tuple(weeks)))
    assert changed(result, BASELINE) == {"total_matches_sum"}
    assert result.scores["total_matches_sum"] == pytest.approx(17 / 18)


def test_a_week_without_a_long_run_loses_only_that_rule():
    result = grade(swap(NOVICE, (2, SAT, Day("easy", 7))))
    assert changed(result, BASELINE) == {"one_long_run"}
    assert result.scores["one_long_run"] == pytest.approx(16 / 17)


def test_tempo_and_interval_sessions_fail_the_parse_gate():
    lines = format_plan(NOVICE).splitlines()
    for workout in ("tempo 5", "interval 5", "tempo 5 (2)"):
        text = "\n".join([lines[0].replace("Wed easy 3", f"Wed {workout}"), *lines[1:]])
        assert check(text, FOUR_DAYS).failed_gate == "parses"


def test_reward_is_the_mean_of_the_ten_rewarded_rules():
    result = grade(NOVICE, build_rules(Profile("marathon", "beginner", 20, 4, 18)))
    rewarded = [s for rule, s in result.scores.items() if rule not in HELD_OUT]
    assert len(rewarded) == 10
    assert result.reward == pytest.approx((9 + 0.75) / 10)


def test_held_out_rules_are_scored_but_never_change_the_reward():
    short = grade(swap(NOVICE, (18, THU, Day("easy", 1))))
    assert short.scores["min_run_length"] < 1.0
    assert short.reward == BASELINE.reward == 1.0
    busy_eve = grade(swap(NOVICE, (18, SAT, Day("easy", 4))), FIVE_DAYS)
    assert busy_eve.scores["pre_race_day_light"] == 0.0
    assert busy_eve.reward == 1.0
