"""Multi-strategy & multi-model Gemini API benchmark runner."""

import json
import os
import time
from pathlib import Path
from google import genai
from google.genai import types

from src.verifier import get_eval_connection, verify_sql_result

GOLDEN_CASES_PATH = Path(__file__).resolve().parent.parent / "evals" / "golden_cases.json"

RAW_SCHEMA_CONTEXT = """
Tables:
- customers(customer_id, company_name, region, industry, created_at)
- subscriptions(subscription_id, customer_id, plan_tier, mrr_usd, status, started_at, ended_at)
- orders(order_id, customer_id, order_date, amount_usd, status)
"""

SEMANTIC_LAYER_CONTEXT = """
Tables:
- customers(customer_id, company_name, region, industry, created_at)
- subscriptions(subscription_id, customer_id, plan_tier, mrr_usd, status, started_at, ended_at)
- orders(order_id, customer_id, order_date, amount_usd, status)

Governed Metric Definitions:
- net_order_revenue: SUM(CASE WHEN orders.status = 'completed' THEN orders.amount_usd ELSE 0 END) -- always exclude 'cancelled' and 'refunded'.
- active_mrr: SUM(CASE WHEN subscriptions.status = 'active' THEN subscriptions.mrr_usd ELSE 0 END) -- only include status = 'active'.
- churn_rate_pct: ROUND(100.0 * SUM(CASE WHEN subscriptions.status = 'churned' THEN 1 ELSE 0 END) / NULLIF(COUNT(*), 0), 2)
- average_order_value: ROUND(AVG(CASE WHEN orders.status = 'completed' THEN orders.amount_usd END), 2)
"""

STRATEGIES = {
    "raw_schema": RAW_SCHEMA_CONTEXT,
    "semantic_layer": SEMANTIC_LAYER_CONTEXT,
}


def load_golden_cases() -> list[dict]:
    """Load golden evaluation cases."""
    with open(GOLDEN_CASES_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def run_benchmark(
    models: list[str],
    strategies: list[str],
    limit: int | None = None,
) -> tuple[list[dict], list[dict]]:
    """Run all golden cases across selected models and strategies."""
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY is not set. Add it to your .env file.")

    client = genai.Client(api_key=api_key)
    cases = load_golden_cases()
    if limit:
        cases = cases[:limit]

    conn = get_eval_connection()
    detailed_results = []
    summary_rows = []

    for model in models:
        for strategy in strategies:
            context = STRATEGIES[strategy]
            exec_ok = 0
            acc_ok = 0
            total_latency_ms = 0.0
            total_tokens = 0

            for case in cases:
                prompt = (
                    f"Context:\n{context}\n\n"
                    f"Write a single valid DuckDB SELECT query to answer: {case['question']}\n"
                    "Return JSON with key: sql (string)."
                )
                t0 = time.perf_counter()
                response = client.models.generate_content(
                    model=model,
                    contents=prompt,
                    config=types.GenerateContentConfig(
                        response_mime_type="application/json",
                        temperature=0.0,
                    ),
                )
                latency_ms = round((time.perf_counter() - t0) * 1000, 1)
                total_latency_ms += latency_ms

                usage = getattr(response, "usage_metadata", None)
                tokens = getattr(usage, "total_token_count", 0) or 0
                total_tokens += tokens

                try:
                    candidate_sql = json.loads(response.text).get("sql", "")
                except Exception:
                    candidate_sql = ""

                verdict = verify_sql_result(conn, case["reference_sql"], candidate_sql)
                if verdict["executed"]:
                    exec_ok += 1
                if verdict["accurate"]:
                    acc_ok += 1

                detailed_results.append(
                    {
                        "model": model,
                        "strategy": strategy,
                        "id": case["id"],
                        "difficulty": case["difficulty"],
                        "question": case["question"],
                        "candidate_sql": candidate_sql,
                        "executed": verdict["executed"],
                        "accurate": verdict["accurate"],
                        "error": verdict["error"],
                        "latency_ms": latency_ms,
                        "tokens": tokens,
                    }
                )

            n = len(cases)
            summary_rows.append(
                {
                    "model": model,
                    "strategy": strategy,
                    "cases": n,
                    "execution_success_pct": round(100.0 * exec_ok / n, 1),
                    "result_accuracy_pct": round(100.0 * acc_ok / n, 1),
                    "avg_latency_ms": round(total_latency_ms / n, 1),
                    "total_tokens": total_tokens,
                }
            )

    return summary_rows, detailed_results
