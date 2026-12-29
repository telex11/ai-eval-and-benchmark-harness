# AI Eval & Benchmark Harness (AI & Analytics)

A lightweight, reproducible evaluation harness for **AI & Analytics** teams—benchmarking **result accuracy**, **SQL execution success**, **latency**, and **token usage** across models and prompting strategies (*raw schema* vs. *semantic layer*).

<!-- > 📺 **Watch the Walkthrough:** [YouTube Channel](https://www.youtube.com/@telexhere)  -->
> 📝 **Portal:** [telex.here](https://telex.here/articles/ai-eval-and-benchmark-harness-guide)

---

## Why "Vibe-Based" AI Demos Fail in Enterprise Sales

When technical buyers evaluate an AI solution, they ask three questions:
1. **Accuracy:** *"How often does it return the exact right business number—not just valid syntax?"*
2. **Architecture ROI:** *"Does adding a semantic layer or few-shot examples actually improve accuracy enough to justify the effort?"*
3. **Unit Economics:** *"What is the latency and token cost trade-off between a fast model and a flagship reasoning model?"*

This harness replaces guesswork with a **deterministic, result-verified scorecard**.

---

## Architecture

```mermaid
flowchart LR
    G[Golden Eval Set<br/>10 B2B SaaS Cases] --> R[Benchmark Runner<br/>Raw Schema vs. Semantic Layer]
    R --> M[Gemini API<br/>Model A / Model B]
    M --> V[DuckDB Verifier<br/>Result-Set Equivalence]
    V --> S[Scorecard Report<br/>Accuracy · Latency · Tokens]
```

---

## What It Measures

Instead of brittle string matching on generated SQL, the verifier executes both the **golden reference SQL** and the **model-generated SQL** against an identical in-memory **DuckDB** database and compares the returned values:

- **Result Accuracy (%):** Percentage of questions where the model's query returns the exact expected numbers/rows.
- **Execution Success (%):** Percentage of queries that execute cleanly without syntax or column errors.
- **Avg Latency (ms):** End-to-end model response time per question.
- **Total Tokens:** Input + output token consumption per strategy/model.

---

## Quickstart (Runs Locally in 3 Steps)

### 1. Clone & install dependencies
```bash
git clone https://github.com/telex11/ai-eval-and-benchmark-harness.git
cd ai-eval-and-benchmark-harness
pip install -r requirements.txt
```

### 2. Configure your Gemini API key
```bash
cp .env.example .env
# Edit .env and add your GEMINI_API_KEY
```

### 3. Run via CLI or Streamlit Dashboard
```bash
# CLI scorecard (writes results/benchmark_report.md)
python run_eval.py

# Or launch the interactive comparison UI
streamlit run app.py
```

---

## Project Structure

```text
├── app.py                   # Streamlit benchmark comparison UI & per-case diff inspector
├── run_eval.py              # CLI runner outputting Markdown scorecard
├── evals/
│   └── golden_cases.json    # 10 easy/medium/hard analytical test cases with reference SQL
├── src/
│   ├── verifier.py          # In-memory DuckDB seed data + result-set equivalence checker
│   └── runner.py            # Multi-strategy & multi-model Gemini API benchmark runner
├── requirements.txt
└── .env.example
```
