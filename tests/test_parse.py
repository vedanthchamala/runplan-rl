import pytest

from runplan.env.parse import Day, ParseError, format_plan, parse_plan

W1 = "W1: Mon rest | Tue easy 4 | Wed easy 5 | Thu rest | Fri easy 3 | Sat rest | Sun long 8 | total 20"
W2 = "W2: Mon rest | Tue easy 4 | Wed easy 5 | Thu rest | Fri easy 3 | Sat rest | Sun race 13.1 | total 25.1"


def test_parses_days_and_totals():
    plan = parse_plan(f"{W1}\n{W2}")
    assert len(plan.weeks) == 2
    assert plan.weeks[0].days[2] == Day("easy", 5.0)
    assert plan.weeks[0].days[0] == Day("rest")
    assert plan.weeks[0].total == 20
    assert plan.weeks[1].days[6] == Day("race", 13.1)
    assert plan.weeks[1].stated_total == 25.1


def test_round_trip():
    text = f"{W1}\n{W2}"
    assert format_plan(parse_plan(text)) == text


def test_ignores_text_around_the_plan():
    plan = parse_plan(f"Here is your plan:\n\n{W1}\n\nGood luck!")
    assert len(plan.weeks) == 1


def test_stated_total_is_kept_even_when_wrong():
    plan = parse_plan(W1.replace("total 20", "total 99"))
    assert plan.weeks[0].stated_total == 99
    assert plan.weeks[0].total == 20


@pytest.mark.parametrize(
    "bad",
    [
        "no plan here",
        W2,
        W1.replace("Tue easy 4", "Tue easy"),
        W1.replace("Tue easy 4", "Tue jog 4"),
        W1.replace("Mon rest", "Mon rest 3"),
        W1.replace("Wed easy 5", "Wed tempo 5"),
        W1.replace("Wed easy 5", "Wed interval 5"),
        W1.replace("Wed easy 5", "Wed tempo 5 (2)"),
        W1.replace("Tue easy 4", "Tue easy 4 (1)"),
        W1.replace("Tue easy 4", "Tue easy 4 mi"),
        W1.replace("Mon rest | Tue easy 4", "Tue easy 4 | Mon rest"),
        W1.replace(" | Sat rest", ""),
        W1.replace("total 20", "20 miles"),
    ],
)
def test_rejects_malformed(bad):
    with pytest.raises(ParseError):
        parse_plan(bad)
