# baseline.py: the naive version. Sends the WHOLE knowledge base every time.
import glob
import json
import os
import time
from pathlib import Path

from brew_buddy.groq_client import ROOT_DIR, call_groq_chat


def load_kb():
    text = ""
    for path in sorted(glob.glob(str(ROOT_DIR / "kb" / "*"))):
        with open(path, encoding="utf-8") as f:
            text += f.read() + "\n"
    return text


SYSTEM_PROMPT = """You are Brew Buddy, the friendly assistant for Daily Brew coffee.
Answer ONLY using the knowledge base below. If the answer is not in it, say you are not sure and offer to connect the customer to the support team.
Never give medical advice.

KNOWLEDGE BASE:
{kb}
"""


def call_llm(system, user):
    """Plug in your provider here (Claude, OpenAI, Gemini, Groq...).
    Must return: (answer_text, input_tokens, output_tokens).
    Most provider responses include token usage; use those numbers."""
    model = os.getenv("GROQ_BASELINE_MODEL", "llama-3.3-70b-versatile")
    return call_groq_chat(system=system, user=user, model=model)


def answer(question):
    kb = load_kb()
    start = time.time()
    text, tok_in, tok_out = call_llm(SYSTEM_PROMPT.format(kb=kb), question)
    return {
        "question": question,
        "answer": text,
        "input_tokens": tok_in,
        "output_tokens": tok_out,
        "latency_s": round(time.time() - start, 2),
    }


if __name__ == "__main__":
    questions_path = ROOT_DIR / "eval" / "questions.txt"
    out_path = ROOT_DIR / "eval" / "results_baseline.json"
    with open(questions_path, encoding="utf-8") as f:
        questions = [q.strip() for q in f if q.strip()]
    results = [answer(q) for q in questions]
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    print("done:", len(results), "questions ->", out_path)
