from pathlib import Path

import yaml

from runplan.env.profile import MAX_WEEKLY_MILES_BY_DAYS, RACE_MILES, Profile

CARD = yaml.safe_load((Path(__file__).parent.parent / "rules.yaml").read_text())
RULES = {r["id"]: r for r in CARD["rules"]}
SAMPLED_DAYS = {d for by_days in MAX_WEEKLY_MILES_BY_DAYS.values() for d in by_days}


def test_rule_ids_are_unique():
    ids = [r["id"] for r in CARD["gates"] + CARD["rules"] + CARD["deferred"] + CARD["retired"]]
    assert len(ids) == len(set(ids))


def test_every_rule_has_provenance_fields():
    for rule in CARD["rules"]:
        assert rule["use"] in ("reward", "heldout"), rule["id"]
        assert rule["layer"] in ("plan", "week", "workout"), rule["id"]
        assert rule["tier"] in ("study", "coach_plan", "coach_book", "heuristic"), rule["id"]
        assert rule["status"] in ("primary", "secondary", "derived"), rule["id"]


def test_cited_sources_exist():
    for rule in CARD["rules"]:
        for source in rule.get("sources", []):
            assert source in CARD["sources"], f"{rule['id']} cites unknown source {source}"


def test_deferred_rules_are_not_active():
    for rule in CARD["deferred"]:
        assert "use" not in rule, rule["id"]
        assert rule["was"] in ("reward", "heldout"), rule["id"]


def test_no_active_rule_depends_on_experience():
    for rule in CARD["rules"]:
        assert "experience" not in rule.get("keyed_by", []), rule["id"]


def test_primary_rules_cite_only_sources_that_were_read():
    for rule in CARD["rules"]:
        if rule["status"] == "primary":
            assert any("read" in CARD["sources"][s] for s in rule["sources"]), rule["id"]


def test_tables_keyed_by_days_cover_every_sampled_day_count():
    for race in RACE_MILES:
        assert set(RULES["peak_weekly_floor"]["params"][race]) == SAMPLED_DAYS
    assert set(RULES["long_run_share_cap"]["params"]["by_run_days"]) == SAMPLED_DAYS


def test_lookup_keys_are_profile_fields():
    fields = set(Profile.__dataclass_fields__)
    for rule in CARD["rules"]:
        assert set(rule.get("keyed_by", [])) <= fields, rule["id"]
        assert rule.get("scaled_by", "weekly_miles") in fields, rule["id"]


def test_falloffs_are_positive():
    assert CARD["scoring"]["falloff"] > 0
    assert all(rule.get("falloff", 1) > 0 for rule in CARD["rules"])


def test_peak_floors_rise_with_days():
    for race in RACE_MILES:
        floors = [RULES["peak_weekly_floor"]["params"][race][d] for d in sorted(SAMPLED_DAYS)]
        assert floors == sorted(floors)
