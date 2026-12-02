import argparse
import json
from dataclasses import asdict
from pathlib import Path

from runplan.env.split import test_profiles
from runplan.eval import hf
from runplan.eval.screen import prompts, score


def main():
    parser = argparse.ArgumentParser(
        description="Score a model's real weights on the held-out runners."
    )
    parser.add_argument("--model", default="Qwen/Qwen3-1.7B")
    parser.add_argument("--label", help="name used in the output file and the report")
    parser.add_argument("--n", type=int, default=200)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--temperature", type=float, default=0.7)
    parser.add_argument("--top-p", type=float, default=0.8)
    parser.add_argument("--top-k", type=int, default=20)
    parser.add_argument("--max-tokens", type=int, default=1500)
    parser.add_argument("--batch-size", type=int, default=8)
    parser.add_argument("--out", type=Path, default=Path("runs/baseline"))
    args = parser.parse_args()

    label = args.label or args.model.split("/")[-1]
    args.out.mkdir(parents=True, exist_ok=True)
    path = args.out / f"{label}.hidden.jsonl"
    done = set()
    if path.exists():
        done = {json.loads(line)["index"] for line in path.read_text().splitlines()}
    todo = [(i, p) for i, p in enumerate(test_profiles(args.n, args.seed)) if i not in done]

    tokenizer, model = hf.load(args.model)
    with path.open("a") as out:
        for start in range(0, len(todo), args.batch_size):
            batch = todo[start : start + args.batch_size]
            replies = hf.generate(
                tokenizer,
                model,
                [prompts(profile, "hidden") for _, profile in batch],
                seed=args.seed * 100_000 + batch[0][0],
                temperature=args.temperature,
                top_p=args.top_p,
                top_k=args.top_k,
                max_tokens=args.max_tokens,
            )
            for (index, profile), reply in zip(batch, replies):
                record = {
                    "model": label,
                    "condition": "hidden",
                    "index": index,
                    "profile": asdict(profile),
                    "user": prompts(profile, "hidden")[1],
                    **reply,
                    **score(profile, reply["output"]),
                }
                out.write(json.dumps(record) + "\n")
            out.flush()
            print(f"{min(start + args.batch_size, len(todo))}/{len(todo)}", flush=True)
    print(path)


if __name__ == "__main__":
    main()
