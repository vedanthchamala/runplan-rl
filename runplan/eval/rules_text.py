from runplan.env.rules import BuiltRules


def _pct(value: float) -> str:
    return f"{value * 100:g}%"


SENTENCES = {
    "start_near_current": lambda p: (
        f"Week 1 must total between {p['min']:.1f} and {p['max']:.1f} miles."
    ),
    "weekly_increase_cap": lambda p: (
        "A week's total may exceed the higher of the previous two weeks by at most "
        f"{_pct(p['pct'])} of it, or {p['miles_per_run_day']:g} miles per run day that week, "
        "whichever is larger."
    ),
    "build_streak_cap": lambda p: (
        f"The weekly total may rise at most {p['value']} weeks in a row before a flat or lower week."
    ),
    "peak_weekly_floor": lambda p: f"The highest weekly total must be at least {p['value']} miles.",
    "longest_run_range": lambda p: (
        f"The longest run before the race must be between {p['min']} and {p['max']} miles."
    ),
    "long_run_step_cap": lambda p: (
        "After week 1, no run may exceed the longest run of the previous 4 weeks by more than "
        f"{_pct(p['pct'])} or {p['miles']:g} miles, whichever is larger. The race is exempt."
    ),
    "taper": lambda p: (
        f"The highest-mileage week must come at least {p['peak_weeks_before_race']} weeks before "
        f"race week. The week before race week must total {_pct(p['pre_race_week_min'])} to "
        f"{_pct(p['pre_race_week_max'])} of that peak. Race week, not counting the race, must "
        f"total {_pct(p['race_week_min'])} to {_pct(p['race_week_max'])} of it."
    ),
    "one_long_run": lambda p: (
        "Every week except race week has exactly one long run, and no other run that week is "
        "longer."
    ),
    "long_run_share_cap": lambda p: (
        "The long run is at most this share of its week's total: "
        + ", ".join(f"{_pct(v)} in a {d}-run week" for d, v in sorted(p["by_run_days"].items()))
        + "."
    ),
    "total_matches_sum": lambda p: (
        "The stated weekly total must equal the sum of that week's distances, including the race."
    ),
}


def describe_rules(built: BuiltRules) -> str:
    lines = [f"- {SENTENCES[r.id](r.params)}" for r in built.rules if r.use == "reward"]
    return "A sound plan for this runner follows these rules:\n" + "\n".join(lines)
