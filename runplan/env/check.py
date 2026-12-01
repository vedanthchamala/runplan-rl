from dataclasses import dataclass
from itertools import pairwise

from runplan.env.parse import Day, ParseError, Plan, parse_plan
from runplan.env.rules import BuiltRules

EPS = 1e-9


@dataclass(frozen=True)
class Result:
    reward: float
    failed_gate: str | None
    scores: dict[str, float]


@dataclass(frozen=True)
class _Week:
    days: tuple[Day, ...]
    stated_total: float
    runs: tuple[Day, ...]
    training: tuple[Day, ...]
    miles: float


def _week(week) -> _Week:
    runs = tuple(d for d in week.days if d.kind != "rest")
    training = tuple(d for d in runs if d.kind != "race")
    return _Week(week.days, week.stated_total, runs, training, sum(d.miles for d in training))


def _at_most(value, limit, falloff):
    if value <= limit + EPS:
        return 1.0
    if limit <= 0:
        return 0.0
    return max(0.0, 1 - (value - limit) / (falloff * limit))


def _at_least(value, limit, falloff):
    if value >= limit - EPS:
        return 1.0
    return max(0.0, 1 - (limit - value) / (falloff * limit))


def _between(value, low, high, falloff):
    return min(_at_least(value, low, falloff), _at_most(value, high, falloff))


def _mean(scores):
    scores = list(scores)
    return sum(scores) / len(scores) if scores else 1.0


def _start_near_current(weeks, rule):
    return _between(weeks[0].miles, rule.params["min"], rule.params["max"], rule.falloff)


def _weekly_increase_cap(weeks, rule):
    p = rule.params
    scores = []
    for i in range(1, len(weeks)):
        base = max(w.miles for w in weeks[max(0, i - 2) : i])
        room = max(p["pct"] * base, p["miles_per_run_day"] * len(weeks[i].training))
        scores.append(_at_most(weeks[i].miles, base + room, rule.falloff))
    return _mean(scores)


def _build_streak_cap(weeks, rule):
    scores, streak = [], 0
    for previous, week in pairwise(weeks[:-1]):
        streak = streak + 1 if week.miles > previous.miles else 0
        scores.append(1.0 if streak <= rule.params["value"] else 0.0)
    return _mean(scores)


def _peak_weekly_floor(weeks, rule):
    peak = max((w.miles for w in weeks[:-1]), default=0.0)
    return _at_least(peak, rule.params["value"], rule.falloff)


def _longest_run_range(weeks, rule):
    longest = max((d.miles for w in weeks for d in w.training), default=0.0)
    return _between(longest, rule.params["min"], rule.params["max"], rule.falloff)


def _long_run_step_cap(weeks, rule):
    p = rule.params
    scores = []
    for i in range(1, len(weeks)):
        if not weeks[i].training:
            continue
        ref = max((d.miles for w in weeks[max(0, i - 4) : i] for d in w.runs), default=0.0)
        limit = max(ref * (1 + p["pct"]), ref + p["miles"])
        scores.append(_at_most(max(d.miles for d in weeks[i].training), limit, rule.falloff))
    return _mean(scores)


def _taper(weeks, rule):
    p = rule.params
    miles = [w.miles for w in weeks[:-1]]
    peak = max(miles, default=0.0)
    if peak <= 0:
        return 0.0
    weeks_before_race = len(miles) - max(i for i, m in enumerate(miles) if m == peak)
    pre_race, race_week = miles[-1] / peak, weeks[-1].miles / peak
    return _mean(
        [
            1.0 if weeks_before_race >= p["peak_weeks_before_race"] else 0.0,
            _between(pre_race, p["pre_race_week_min"], p["pre_race_week_max"], rule.falloff),
            _between(race_week, p["race_week_min"], p["race_week_max"], rule.falloff),
        ]
    )


def _one_long_run(weeks, rule):
    def ok(week):
        longs = [d for d in week.training if d.kind == "long"]
        return len(longs) == 1 and all(d.miles <= longs[0].miles + EPS for d in week.training)

    return _mean(1.0 if ok(w) else 0.0 for w in weeks[:-1])


def _long_run_share_cap(weeks, rule):
    caps = rule.params["by_run_days"]
    scores = []
    for week in weeks[:-1]:
        longs = [d.miles for d in week.training if d.kind == "long"]
        if longs:
            cap = caps[min(max(len(week.training), min(caps)), max(caps))]
            scores.append(_at_most(max(longs) / week.miles, cap, rule.falloff))
    return _mean(scores)


def _total_matches_sum(weeks, rule):
    tolerance = rule.params["tolerance_miles"]
    return _mean(
        _at_most(abs(w.stated_total - sum(d.miles for d in w.runs)), tolerance, rule.falloff)
        for w in weeks
    )


def _min_run_length(weeks, rule):
    return _mean(
        _at_least(min(d.miles for d in w.training), rule.params["min_miles"], rule.falloff)
        for w in weeks
        if w.training
    )


def _pre_race_day_light(weeks, rule):
    days = [d for w in weeks for d in w.days]
    race = next(i for i, d in enumerate(days) if d.kind == "race")
    if race == 0:
        return 1.0
    return _at_most(days[race - 1].miles, rule.params["max_miles"], rule.falloff)


SCORERS = {
    "start_near_current": _start_near_current,
    "weekly_increase_cap": _weekly_increase_cap,
    "build_streak_cap": _build_streak_cap,
    "peak_weekly_floor": _peak_weekly_floor,
    "longest_run_range": _longest_run_range,
    "long_run_step_cap": _long_run_step_cap,
    "taper": _taper,
    "one_long_run": _one_long_run,
    "long_run_share_cap": _long_run_share_cap,
    "total_matches_sum": _total_matches_sum,
    "min_run_length": _min_run_length,
    "pre_race_day_light": _pre_race_day_light,
}


def _failed_gate(plan: Plan, built: BuiltRules) -> str | None:
    if len(plan.weeks) != built.weeks:
        return "week_count"
    if any(sum(d.kind != "rest" for d in w.days) > built.max_run_days for w in plan.weeks):
        return "run_days"
    final = [d for d in plan.weeks[-1].days if d.kind == "race"]
    earlier = any(d.kind == "race" for w in plan.weeks[:-1] for d in w.days)
    right_distance = (
        len(final) == 1 and abs(final[0].miles - built.race_miles) <= built.race_tolerance_miles
    )
    if earlier or not right_distance:
        return "race_day"
    return None


def check(text: str, built: BuiltRules) -> Result:
    try:
        plan = parse_plan(text)
    except ParseError:
        return Result(0.0, "parses", {})
    gate = _failed_gate(plan, built)
    if gate:
        return Result(0.0, gate, {})
    weeks = [_week(w) for w in plan.weeks]
    scores = {rule.id: SCORERS[rule.id](weeks, rule) for rule in built.rules}
    return Result(_mean(scores[r.id] for r in built.rules if r.use == "reward"), None, scores)
