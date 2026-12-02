from runplan.env.profile import RACE_MILES, Profile

RACE_NAMES = {"half": "half marathon", "marathon": "marathon"}

EXAMPLE_LINE = "W1: Mon rest | Tue easy 3 | Wed rest | Thu easy 3 | Fri rest | Sat rest | Sun long 5 | total 11"
RACE_EXAMPLE_LINE = (
    "W12: Mon rest | Tue easy 3 | Wed rest | Thu easy 2 | Fri rest | Sat rest "
    "| Sun race 13.1 | total 18.1"
)

SYSTEM_PROMPT = f"""\
You write running training plans.

Reply with one line per week and nothing else. Each line lists all seven days, \
Mon to Sun, then the week's total miles. The last line is race week and contains the race. \
For example, the first and last lines of a 12-week half marathon plan could look like this:

{EXAMPLE_LINE}
{RACE_EXAMPLE_LINE}

Each day is one of: rest, easy <miles>, long <miles>, race <miles>.
Write one line for every week until the race, numbered W1, W2 and so on. \
The runner tells you how many days a week they can run. \
No week may have more runs than that. \
If they can run 3 days, at least 4 days of every week are rest. \
The race is written as \
race {RACE_MILES["marathon"]:g} for a marathon and race {RACE_MILES["half"]:g} for a half marathon."""

USER_TEMPLATE = (
    "I'm training for a {race} that's {weeks} weeks away. "
    "I'm {article} {experience} runner, currently running {weekly_miles} miles a week, "
    "and I can run {days} days a week. "
    "Write me a {weeks}-week training plan."
)


def render(profile: Profile) -> str:
    return USER_TEMPLATE.format(
        race=RACE_NAMES[profile.race],
        weeks=profile.weeks_to_race,
        article="an" if profile.experience[0] in "aeiou" else "a",
        experience=profile.experience,
        weekly_miles=profile.weekly_miles,
        days=profile.days_available,
    )
