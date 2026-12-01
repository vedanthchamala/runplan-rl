import argparse
import json
import random
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict
from pathlib import Path

from runplan.env.check import check
from runplan.env.profile import Profile, sample_profile
from runplan.env.render import SYSTEM_PROMPT, render
from runplan.env.rules import build_rules
from runplan.eval.ollama import chat
from runplan.eval.rules_text import describe_rules

CONDITIONS = ("hidden", "shown")
THINKING_MODELS = ("qwen3",)


def profiles(n: int, seed: int) -> list[Profile]:
    rng = random.Random(seed)
    return [sample_profile(rng) for _ in range(n)]


def prompts(profile: Profile, condition: str) -> tuple[str, str]:
    user = render(profile)
    if condition == "shown":
        user = f"{user}\n\n{describe_rules(build_rules(profile))}"
    return SYSTEM_PROMPT, user


def score(profile: Profile, output: str) -> dict:
    result = check(output, build_rules(profile))
    return {"reward": result.reward, "failed_gate": result.failed_gate, "scores": result.scores}


def _generate(model, condition, index, profile, temperature, max_tokens):
    system, user = prompts(profile, condition)
    think = False if model.startswith(THINKING_MODELS) else None
    reply = chat(
        model, system, user, seed=index, temperature=temperature, max_tokens=max_tokens, think=think
    )
    return {
        "model": model,
        "condition": condition,
        "index": index,
        "profile": asdict(profile),
        "user": user,
        **reply,
        **score(profile, reply["output"]),
    }


def run(model, condition, runners, out_dir, temperature, max_tokens, workers):
    path = out_dir / f"{model.replace(':', '_')}.{condition}.jsonl"
    done = set()
    if path.exists():
        done = {json.loads(line)["index"] for line in path.read_text().splitlines()}
    todo = [(i, p) for i, p in enumerate(runners) if i not in done]
    with ThreadPoolExecutor(workers) as pool, path.open("a") as out:
        jobs = [
            pool.submit(_generate, model, condition, i, p, temperature, max_tokens) for i, p in todo
        ]
        for job in jobs:
            out.write(json.dumps(job.result()) + "\n")
            out.flush()
    return path


def main():
    parser = argparse.ArgumentParser(
        description="Score untrained models on a fixed set of runners."
    )
    parser.add_argument("--models", nargs="+", required=True)
    parser.add_argument("--conditions", nargs="+", default=["hidden"], choices=CONDITIONS)
    parser.add_argument("--n", type=int, default=60)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--temperature", type=float, default=0.7)
    parser.add_argument("--max-tokens", type=int, default=1500)
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--out", type=Path, default=Path("runs/screen"))
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    runners = profiles(args.n, args.seed)
    for model in args.models:
        for condition in args.conditions:
            path = run(
                model,
                condition,
                runners,
                args.out,
                args.temperature,
                args.max_tokens,
                args.workers,
            )
            print(f"{model} {condition}: {path}", flush=True)


if __name__ == "__main__":
    main()
