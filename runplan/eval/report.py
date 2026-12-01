import argparse
import json
from collections import Counter
from pathlib import Path

from runplan.env.profile import Profile
from runplan.env.rules import load_card
from runplan.eval.screen import score

GATES = ("parses", "week_count", "run_days", "race_day")


def load(directory: Path) -> list[dict]:
    return [
        json.loads(line)
        for path in sorted(directory.glob("*.jsonl"))
        for line in path.read_text().splitlines()
    ]


def rescore(record: dict) -> dict:
    return {**record, **score(Profile(**record["profile"]), record["output"])}


def _mean(values):
    values = list(values)
    return sum(values) / len(values) if values else None


def summarize(records: list[dict]) -> list[dict]:
    groups = {}
    for record in records:
        groups.setdefault((record["model"], record["condition"]), []).append(record)
    rows = []
    for (model, condition), group in sorted(groups.items()):
        valid = [r for r in group if r["failed_gate"] is None]
        gates = Counter(r["failed_gate"] for r in group if r["failed_gate"])
        rules = sorted({rule for r in valid for rule in r["scores"]})
        rows.append(
            {
                "model": model,
                "condition": condition,
                "plans": len(group),
                "valid_rate": len(valid) / len(group),
                "mean_reward": _mean(r["reward"] for r in group),
                "mean_reward_valid": _mean(r["reward"] for r in valid),
                "gate_failures": {gate: gates.get(gate, 0) for gate in GATES},
                "hit_token_limit": sum(bool(r.get("hit_token_limit")) for r in group),
                "rule_means": {rule: _mean(r["scores"][rule] for r in valid) for rule in rules},
            }
        )
    return rows


def _fmt(value, pct=False):
    if value is None:
        return "-"
    return f"{value:.0%}" if pct else f"{value:.2f}"


def render_report(rows: list[dict]) -> str:
    columns = ["Model", "Rules", "Plans", "Valid", "Reward (all)", "Reward (valid)", *GATES]
    lines = ["| " + " | ".join(columns) + " |", "|" + "---|" * len(columns)]
    for row in rows:
        failures = " | ".join(str(row["gate_failures"][gate]) for gate in GATES)
        lines.append(
            f"| {row['model']} | {row['condition']} | {row['plans']} "
            f"| {_fmt(row['valid_rate'], pct=True)} | {_fmt(row['mean_reward'])} "
            f"| {_fmt(row['mean_reward_valid'])} | {failures} |"
        )
    rule_ids = [spec["id"] for spec in load_card()["rules"]]
    lines += [
        "",
        "Mean score per rule, valid plans only:",
        "",
        "| Model | Rules | " + " | ".join(rule_ids) + " |",
        "|---|---|" + "---|" * len(rule_ids),
    ]
    for row in rows:
        cells = " | ".join(_fmt(row["rule_means"].get(rule)) for rule in rule_ids)
        lines.append(f"| {row['model']} | {row['condition']} | {cells} |")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="Summarize saved screening runs.")
    parser.add_argument("directory", type=Path, nargs="?", default=Path("runs/screen"))
    parser.add_argument("--rescore", action="store_true", help="score saved outputs again")
    args = parser.parse_args()
    records = load(args.directory)
    if args.rescore:
        records = [rescore(r) for r in records]
    print(render_report(summarize(records)))


if __name__ == "__main__":
    main()
