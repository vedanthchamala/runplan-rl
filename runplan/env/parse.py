import re
from dataclasses import dataclass

DAY_NAMES = ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun")
KINDS = ("rest", "easy", "long", "race")

_NUM = r"\d+(?:\.\d+)?"
_WEEK_RE = re.compile(r"^\s*W(\d+)\s*:(.*)$", re.IGNORECASE)
_DAY_RE = re.compile(rf"^([A-Za-z]{{3}})\s+([a-z]+)(?:\s+({_NUM}))?$")
_TOTAL_RE = re.compile(rf"^total\s+({_NUM})$", re.IGNORECASE)


class ParseError(ValueError):
    pass


@dataclass(frozen=True)
class Day:
    kind: str
    miles: float = 0.0


@dataclass(frozen=True)
class Week:
    days: tuple[Day, ...]
    stated_total: float

    @property
    def total(self) -> float:
        return sum(d.miles for d in self.days)


@dataclass(frozen=True)
class Plan:
    weeks: tuple[Week, ...]


def _parse_day(field: str, expected_name: str, week: int) -> Day:
    m = _DAY_RE.match(field.strip())
    if not m:
        raise ParseError(f"W{week}: cannot read day '{field.strip()}'")
    name, kind, miles = m.groups()
    if name != expected_name:
        raise ParseError(f"W{week}: expected {expected_name}, got {name}")
    if kind not in KINDS:
        raise ParseError(f"W{week} {name}: unknown workout '{kind}'")
    if kind == "rest":
        if miles:
            raise ParseError(f"W{week} {name}: rest takes no distance")
        return Day("rest")
    if not miles or float(miles) <= 0:
        raise ParseError(f"W{week} {name}: {kind} needs a distance")
    return Day(kind, float(miles))


def parse_plan(text: str) -> Plan:
    weeks = []
    for line in text.splitlines():
        m = _WEEK_RE.match(line)
        if not m:
            continue
        number = int(m.group(1))
        if number != len(weeks) + 1:
            raise ParseError(f"expected W{len(weeks) + 1}, got W{number}")
        fields = m.group(2).split("|")
        if len(fields) != len(DAY_NAMES) + 1:
            raise ParseError(f"W{number}: expected 7 days and a total, got {len(fields)} fields")
        days = tuple(_parse_day(f, name, number) for f, name in zip(fields, DAY_NAMES))
        total = _TOTAL_RE.match(fields[-1].strip())
        if not total:
            raise ParseError(f"W{number}: cannot read total '{fields[-1].strip()}'")
        weeks.append(Week(days, float(total.group(1))))
    if not weeks:
        raise ParseError("no week lines found")
    return Plan(tuple(weeks))


def _format_day(name: str, day: Day) -> str:
    if day.kind == "rest":
        return f"{name} rest"
    return f"{name} {day.kind} {day.miles:g}"


def format_plan(plan: Plan) -> str:
    lines = []
    for i, week in enumerate(plan.weeks, start=1):
        days = " | ".join(_format_day(n, d) for n, d in zip(DAY_NAMES, week.days))
        lines.append(f"W{i}: {days} | total {week.stated_total:g}")
    return "\n".join(lines)
