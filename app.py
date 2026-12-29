"""Streamlit UI for the AI Eval & Benchmark Harness."""

import pandas as pd
import streamlit as st
from dotenv import load_dotenv

from src.runner import run_benchmark

load_dotenv()

st.set_page_config(page_title="AI Eval & Benchmark Harness", page_icon="🧪", layout="wide")

st.title("🧪 AI Eval & Benchmark Harness")
st.caption("Measure Result Accuracy, SQL Execution Rate, Latency & Token Cost Across Models and Strategies")

with st.sidebar:
    st.header("⚙️ Benchmark Configuration")
    models = st.multiselect(
        "Models",
        options=["gemini-2.5-flash", "gemini-2.5-pro"],
        default=["gemini-2.5-flash"],
    )
    strategies = st.multiselect(
        "Prompting Strategies",
        options=["raw_schema", "semantic_layer"],
        default=["raw_schema", "semantic_layer"],
    )
    case_limit = st.slider("Number of Golden Cases", min_value=3, max_value=10, value=10)
    run_btn = st.button("Run Benchmark", type="primary", use_container_width=True)

if run_btn:
    if not models or not strategies:
        st.warning("Select at least one model and one strategy.")
    else:
        with st.spinner("Running golden evaluation suite against DuckDB..."):
            try:
                summary_rows, detailed_results = run_benchmark(
                    models=models,
                    strategies=strategies,
                    limit=case_limit,
                )
                summary_df = pd.DataFrame(summary_rows)
                detail_df = pd.DataFrame(detailed_results)

                st.subheader("📊 Benchmark Scorecard")
                st.dataframe(summary_df, use_container_width=True)

                col1, col2 = st.columns(2)
                with col1:
                    st.subheader("Result Accuracy (%)")
                    chart_df = summary_df.copy()
                    chart_df["label"] = chart_df["model"] + " | " + chart_df["strategy"]
                    st.bar_chart(chart_df.set_index("label")["result_accuracy_pct"])

                with col2:
                    st.subheader("Avg Latency (ms)")
                    st.bar_chart(chart_df.set_index("label")["avg_latency_ms"])

                st.subheader("🔍 Per-Case Verification Details")
                st.dataframe(detail_df, use_container_width=True)
            except Exception as exc:
                st.error(f"Benchmark failed: {exc}")
else:
    st.info("Configure models and strategies in the sidebar, then click **Run Benchmark**.")
