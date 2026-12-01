import json
import urllib.request

URL = "http://localhost:11434/api/chat"


def chat(
    model: str,
    system: str,
    user: str,
    *,
    seed: int,
    temperature: float,
    max_tokens: int,
    think: bool | None = None,
    timeout: float = 600,
) -> dict:
    body = {
        "model": model,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        "stream": False,
        "options": {"temperature": temperature, "seed": seed, "num_predict": max_tokens},
    }
    if think is not None:
        body["think"] = think
    request = urllib.request.Request(
        URL, data=json.dumps(body).encode(), headers={"Content-Type": "application/json"}
    )
    with urllib.request.urlopen(request, timeout=timeout) as response:
        reply = json.loads(response.read())
    return {
        "output": reply["message"]["content"],
        "tokens": reply.get("eval_count"),
        "seconds": reply.get("total_duration", 0) / 1e9,
        "hit_token_limit": reply.get("done_reason") == "length",
    }
