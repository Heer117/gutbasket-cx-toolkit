"""Benchmark script comparing baseline.py vs optimized.py on the 15 eval questions."""

import json
import os
from pathlib import Path

from brew_buddy import baseline, optimized
from brew_buddy.groq_client import ROOT_DIR

USD_TO_INR = 85.0

# Published Groq per-1M-token rates (USD)
MODEL_PRICING_USD_PER_M = {
    "llama-3.3-70b-versatile": {"input": 0.59, "output": 0.79},
    "llama-3.1-8b-instant": {"input": 0.05, "output": 0.08},
    "none": {"input": 0.0, "output": 0.0},
}


def estimate_cost_inr(row: dict, default_model: str) -> float:
    model = row.get("model", default_model)
    rates = MODEL_PRICING_USD_PER_M.get(model, MODEL_PRICING_USD_PER_M["llama-3.3-70b-versatile"])
    cost_usd = (
        (row["input_tokens"] / 1_000_000) * rates["input"]
        + (row["output_tokens"] / 1_000_000) * rates["output"]
    )
    return cost_usd * USD_TO_INR


def summarize(name: str, results: list[dict], default_model: str) -> dict:
    n = len(results)
    avg_in = sum(r["input_tokens"] for r in results) / n
    avg_out = sum(r["output_tokens"] for r in results) / n
    avg_lat = sum(r["latency_s"] for r in results) / n
    total_cost_inr = sum(estimate_cost_inr(r, default_model) for r in results)
    cost_per_1k_inr = (total_cost_inr / n) * 1000
    return {
        "version": name,
        "avg_input_tokens": round(avg_in, 1),
        "avg_output_tokens": round(avg_out, 1),
        "est_cost_per_1000_inr": round(cost_per_1k_inr, 2),
        "avg_latency_s": round(avg_lat, 2),
    }


def main():
    questions_path = ROOT_DIR / "eval" / "questions.txt"
    with open(questions_path, encoding="utf-8") as f:
        questions = [q.strip() for q in f if q.strip()]

    baseline_model = os.getenv("GROQ_BASELINE_MODEL", "llama-3.3-70b-versatile")

    print(f"Running baseline on {len(questions)} questions...")
    baseline_results = [baseline.answer(q) for q in questions]
    with open(ROOT_DIR / "eval" / "results_baseline.json", "w", encoding="utf-8") as f:
        json.dump(baseline_results, f, indent=2, ensure_ascii=False)

    print(f"Running optimized on {len(questions)} questions (cold cache)...")
    opt_results = [optimized.answer(q, use_cache=False) for q in questions]
    with open(ROOT_DIR / "eval" / "results_optimized.json", "w", encoding="utf-8") as f:
        json.dump(opt_results, f, indent=2, ensure_ascii=False)

    b_sum = summarize("Baseline", baseline_results, baseline_model)
    o_sum = summarize("Optimized (Ours)", opt_results, baseline_model)

    print("\n| Version | Avg input tokens | Avg output tokens | Est. cost per 1,000 questions (₹) | Avg latency (s) | Good answers (out of 15) |")
    print("|---|---:|---:|---:|---:|---:|")
    for s in (b_sum, o_sum):
        print(
            f"| {s['version']} | {s['avg_input_tokens']} | {s['avg_output_tokens']} | "
            f"₹{s['est_cost_per_1000_inr']} | {s['avg_latency_s']} | <score manually> |"
        )


if __name__ == "__main__":
    main()
