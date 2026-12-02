import time

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer


def pick_device() -> str:
    if torch.cuda.is_available():
        return "cuda"
    if torch.backends.mps.is_available():
        return "mps"
    return "cpu"


def load(model_id: str, device: str | None = None):
    device = device or pick_device()
    tokenizer = AutoTokenizer.from_pretrained(model_id)
    tokenizer.padding_side = "left"
    dtype = torch.float32 if device == "cpu" else torch.float16
    model = AutoModelForCausalLM.from_pretrained(model_id, dtype=dtype).to(device)
    model.eval()
    return tokenizer, model


def generate(
    tokenizer,
    model,
    prompts: list[tuple[str, str]],
    *,
    seed: int,
    temperature: float,
    top_p: float,
    top_k: int,
    max_tokens: int,
) -> list[dict]:
    texts = [
        tokenizer.apply_chat_template(
            [{"role": "system", "content": system}, {"role": "user", "content": user}],
            tokenize=False,
            add_generation_prompt=True,
            enable_thinking=False,
        )
        for system, user in prompts
    ]
    inputs = tokenizer(texts, return_tensors="pt", padding=True).to(model.device)
    torch.manual_seed(seed)
    start = time.perf_counter()
    with torch.inference_mode():
        output = model.generate(
            **inputs,
            do_sample=True,
            temperature=temperature,
            top_p=top_p,
            top_k=top_k,
            max_new_tokens=max_tokens,
            pad_token_id=tokenizer.pad_token_id,
        )
    seconds = time.perf_counter() - start
    new_tokens = output[:, inputs["input_ids"].shape[1] :]
    replies = []
    for row in new_tokens:
        length = int((row != tokenizer.pad_token_id).sum())
        ended = bool((row == tokenizer.eos_token_id).any()) or length < max_tokens
        replies.append(
            {
                "output": tokenizer.decode(row, skip_special_tokens=True),
                "tokens": length,
                "seconds": seconds / len(prompts),
                "hit_token_limit": not ended,
            }
        )
    return replies
