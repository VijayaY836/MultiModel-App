import os
import time
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(
    api_key=os.environ["OPENROUTER_API_KEY"],
    base_url="https://openrouter.ai/api/v1",
)

# model_id -> display name (active models only)
MODELS = {
    "deepseek/deepseek-v4-flash":         "DeepSeek V4 Flash",
    "meta-llama/llama-3.3-70b-instruct":  "Llama 3.3 70B",
    "google/gemini-2.5-flash-lite":       "Gemini 2.5 Flash Lite",
    "openai/gpt-4o-mini":                 "GPT-4o Mini",
}

# USD per 1 million tokens (in, out).
PRICES = {
    "deepseek/deepseek-v4-flash":         {"in": 0.42, "out": 1.50},
    "meta-llama/llama-3.3-70b-instruct":  {"in": 0.12, "out": 0.30},
    "google/gemini-2.5-flash-lite":       {"in": 0.10, "out": 0.40},
    "openai/gpt-4o-mini":                 {"in": 0.15, "out": 0.60},
}


def ask(name, model_id, question, retries=2):
    price = PRICES.get(model_id, {"in": 0.0, "out": 0.0})
    for attempt in range(1, retries + 1):
        try:
            start = time.perf_counter()
            response = client.chat.completions.create(
                model=model_id,
                messages=[{"role": "user", "content": question}],
                timeout=30,
            )
            latency = time.perf_counter() - start

            usage = response.usage
            cost = (usage.prompt_tokens * price["in"] + usage.completion_tokens * price["out"]) / 1_000_000

            return {
                "name":       name,
                "answer":     response.choices[0].message.content.strip(),
                "latency":    latency,
                "tokens_in":  usage.prompt_tokens,
                "tokens_out": usage.completion_tokens,
                "cost":       cost,
            }
        except Exception as exc:
            wait = 30
            body = getattr(exc, "body", {}) or {}
            wait = (body.get("error", {}).get("metadata", {}) or {}).get("retry_after_seconds", wait)
            if attempt < retries:
                print(f"[{name}] attempt {attempt} failed (waiting {wait}s): {exc}")
                time.sleep(wait)
            else:
                return {"name": name, "error": str(exc)}


if __name__ == "__main__":
    QUESTION = "What is the capital of France? Answer in one sentence."
    results = [ask(name, mid, QUESTION) for mid, name in MODELS.items()]

    PREVIEW = 48

    def truncate(text, n=PREVIEW):
        return text if len(text) <= n else text[: n - 1] + "…"

    COL = {"model": 18, "answer": PREVIEW, "latency": 9, "cost": 11}
    header = (
        f"{'MODEL':<{COL['model']}}"
        f"  {'ANSWER':<{COL['answer']}}"
        f"  {'LATENCY':>{COL['latency']}}"
        f"  {'COST':>{COL['cost']}}"
    )
    rule = "─" * len(header)

    print(f"\nQuestion: {QUESTION}\n")
    print(header)
    print(rule)
    for r in results:
        if "error" in r:
            preview = truncate(f"ERROR: {r['error']}")
            lat = cost = "—"
        else:
            preview = truncate(r["answer"])
            lat  = f"{r['latency']:.2f}s"
            cost = f"${r['cost']:.6f}"
        print(
            f"{r['name']:<{COL['model']}}"
            f"  {preview:<{COL['answer']}}"
            f"  {lat:>{COL['latency']}}"
            f"  {cost:>{COL['cost']}}"
        )
    print(rule)
