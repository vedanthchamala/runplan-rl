import random
import re

from runplan.env.parse import KINDS, parse_plan
from runplan.env.profile import MAX_WEEKLY_MILES_BY_DAYS, Profile, sample_profile
from runplan.env.render import EXAMPLE_LINE, RACE_EXAMPLE_LINE, SYSTEM_PROMPT, render
from runplan.env.rules import load_card

RUNNER = Profile("marathon", "intermediate", 24, 3, 16)


def test_user_message_reads_like_a_runners_request():
    assert render(RUNNER) == (
        "I'm training for a marathon that's 16 weeks away. "
        "I'm an intermediate runner, currently running 24 miles a week, "
        "and I can run 3 days a week. Write me a 16-week training plan."
    )


def test_user_message_uses_the_right_article_and_race_name():
    message = render(Profile("half", "beginner", 10, 4, 10))
    assert "training for a half marathon" in message
    assert "I'm a beginner runner" in message


def test_user_message_carries_only_the_runners_own_numbers():
    assert set(re.findall(r"\d+(?:\.\d+)?", render(RUNNER))) == {"16", "24", "3"}


def test_same_profile_renders_the_same_message_and_different_profiles_differ():
    assert render(RUNNER) == render(Profile("marathon", "intermediate", 24, 3, 16))
    rng = random.Random(0)
    profiles = {sample_profile(rng) for _ in range(200)}
    assert len({render(p) for p in profiles}) == len(profiles)


def test_system_prompt_is_fixed_and_names_every_kind_of_day():
    for kind in KINDS:
        assert kind in SYSTEM_PROMPT
    assert "race 26.2 for a marathon and race 13.1 for a half marathon" in SYSTEM_PROMPT


def test_system_prompt_gives_no_rule_away():
    assert not any(rule["id"] in SYSTEM_PROMPT for rule in load_card()["rules"])
    prose = SYSTEM_PROMPT.replace(EXAMPLE_LINE, "").replace(RACE_EXAMPLE_LINE, "")
    assert set(re.findall(r"\d+(?:\.\d+)?", prose)) == {"1", "2", "3", "4", "12", "26.2", "13.1"}


def test_system_prompt_states_the_run_days_limit_with_an_example():
    assert "No week may have more runs than that." in SYSTEM_PROMPT
    assert "If they can run 3 days, at least 4 days of every week are rest." in SYSTEM_PROMPT


def test_example_lines_are_valid_in_the_plan_format():
    assert EXAMPLE_LINE in SYSTEM_PROMPT and RACE_EXAMPLE_LINE in SYSTEM_PROMPT
    for line in (EXAMPLE_LINE, RACE_EXAMPLE_LINE.replace("W12", "W1")):
        week = parse_plan(line).weeks[0]
        assert week.total == week.stated_total


def test_example_lines_never_break_the_run_days_gate():
    fewest_days = min(d for by_days in MAX_WEEKLY_MILES_BY_DAYS.values() for d in by_days)
    for line in (EXAMPLE_LINE, RACE_EXAMPLE_LINE.replace("W12", "W1")):
        assert sum(d.kind != "rest" for d in parse_plan(line).weeks[0].days) <= fewest_days


def test_race_example_shows_the_race_inside_the_final_week_line():
    days = parse_plan(RACE_EXAMPLE_LINE.replace("W12", "W1")).weeks[0].days
    assert [d for d in days if d.kind == "race"] == [days[-1]]
    assert days[-1].miles == 13.1
