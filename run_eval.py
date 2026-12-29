"""CLI runner for the AI Eval & Benchmark Harness."""

from pathlib import Path
import pandas as pd
from dotenv import load_dotenv

from src.runner import run_benchmark


def main() -> None:
    load_dotenv()
    models = ["gemini-2.5-flash"]
    strategies = ["raw_schema", "semantic_layer"]

    print(f"Running benchmark across models={models}, strategies={strategies}...")
    summary_rows, _ = run_benchmark(models=models, strategies=strategies)

    df = pd.DataFrame(summary_rows)
    md_table = df.to_markdown(index=False)
    print("\n=== Benchmark Scorecard ===\n")
    print(md_table)

    out_dir = Path("results")
    out_dir.mkdir(exist_ok=True)
    report_path = out_dir / "benchmark_report.md"
    report_path.write_text(f"# AI Eval & Benchmark Report\n\n{md_table}\n", encoding="utf-8")
    print(f"\nSaved report to {report_path}")


if __name__ == "__main__":
    main()
