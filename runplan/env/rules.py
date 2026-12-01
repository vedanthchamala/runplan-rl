from dataclasses import dataclass
from functools import cache
from pathlib import Path

import yaml

from runplan.env.profile import RACE_MILES, Profile

CARD_PATH = Path(__file__).resolve().parents[2] / "rules.yaml"


@dataclass(frozen=True)
class Rule:
    id: str
    use: str
    params: dict
    falloff: float


@dataclass(frozen=True)
class BuiltRules:
    card_version: int
    weeks: int
    max_run_days: int
    race_miles: float
    race_tolerance_miles: float
    rules: tuple[Rule, ...]


@cache
def load_card(path: Path = CARD_PATH) -> dict:
    return yaml.safe_load(path.read_text())


def _resolve(spec: dict, profile: Profile) -> dict:
    params = spec.get("params", {})
    for field in spec.get("keyed_by", []):
        value = getattr(profile, field)
        if value not in params:
            raise ValueError(f"{spec['id']}: no value for {field}={value}")
        params = params[value]
    if not isinstance(params, dict):
        params = {"value": params}
    if "scaled_by" in spec:
        factor = getattr(profile, spec["scaled_by"])
        params = {name: value * factor for name, value in params.items()}
    return dict(params)


def build_rules(profile: Profile, card: dict | None = None) -> BuiltRules:
    card = card or load_card()
    gates = {gate["id"]: gate for gate in card["gates"]}
    default_falloff = card["scoring"]["falloff"]
    return BuiltRules(
        card_version=card["version"],
        weeks=profile.weeks_to_race,
        max_run_days=profile.days_available,
        race_miles=RACE_MILES[profile.race],
        race_tolerance_miles=gates["race_day"]["params"]["tolerance_miles"],
        rules=tuple(
            Rule(
                id=spec["id"],
                use=spec["use"],
                params=_resolve(spec, profile),
                falloff=spec.get("falloff", default_falloff),
            )
            for spec in card["rules"]
        ),
    )
