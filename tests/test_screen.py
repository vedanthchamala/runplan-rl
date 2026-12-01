from pathlib import Path

from runplan.env.profile import Profile
from runplan.env.render import SYSTEM_PROMPT, render
from runplan.env.rules import build_rules, load_card
from runplan.eval.report import render_report, rescore, summarize
from runplan.eval.rules_text import SENTENCES, describe_rules
from runplan.eval.screen import profiles, prompts, score

NOVICE = Profile("marathon", "beginner", 15, 4, 18)
PLAN = (Path(__file__).parent / "fixtures/higdon_marathon_novice_1.txt").read_text()


def record(model, output, profile=NOVICE):
    return {
        "model": model,
        "condition": "hidden",
        "profile": profile.__dict__,
        "output": output,
        **score(profile, output),
    }


def test_runner_set_is_fixed_by_its_seed():
    assert profiles(20, 0) == profiles(20, 0)
    assert profiles(20, 0) != profiles(20, 1)
    assert profiles(20, 0) == profiles(60, 0)[:20]


def test_hidden_condition_sends_only_the_runners_request():
    assert prompts(NOVICE, "hidden") == (SYSTEM_PROMPT, render(NOVICE))


def test_shown_condition_adds_this_runners_rules():
    _, user = prompts(NOVICE, "shown")
    assert user.startswith(render(NOVICE))
    assert "at least 36 miles" in user
    assert "between 12.0 and 17.2 miles" in user


def test_every_rewarded_rule_has_a_sentence_and_held_out_rules_do_not():
    rules = load_card()["rules"]
    assert set(SENTENCES) == {r["id"] for r in rules if r["use"] == "reward"}
    assert describe_rules(build_rules(NOVICE)).count("\n- ") == len(SENTENCES)


def test_scoring_a_plan_and_a_non_plan():
    assert score(NOVICE, PLAN)["reward"] == 1.0
    assert score(NOVICE, "Sure! Here is a plan.") == {
        "reward": 0.0,
        "failed_gate": "parses",
        "scores": {},
    }


def test_summary_counts_valid_plans_and_gate_failures():
    records = [record("a", PLAN), record("a", "no plan"), record("b", "no plan")]
    a, b = summarize(records)
    assert (a["plans"], a["valid_rate"], a["mean_reward"], a["mean_reward_valid"]) == (
        2,
        0.5,
        0.5,
        1.0,
    )
    assert a["gate_failures"]["parses"] == 1
    assert (b["valid_rate"], b["mean_reward_valid"], b["rule_means"]) == (0.0, None, {})
    assert "| a | hidden | 2 | 50% | 0.50 | 1.00 |" in render_report([a, b])


def test_saved_outputs_can_be_scored_again():
    stale = {**record("a", PLAN), "reward": 0.0, "failed_gate": "parses", "scores": {}}
    assert rescore(stale)["reward"] == 1.0
