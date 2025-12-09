import pandas as pd
import streamlit as st

from ..api_client import APIClient


def render_dashboard():
    st.title("📈 Evaluation & Observability")
    client = APIClient()

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Query Telemetry")
        events = client.recent_events().get("items", [])
        if not events:
            st.info("No query events recorded yet.")
        else:
            df = pd.DataFrame(
                [
                    {
                        "query": e["user_query"],
                        "latency_ms": e.get("latency_ms"),
                        "num_chunks": len(e.get("retrieved_chunks") or []),
                        "timestamp": e["created_at"],
                    }
                    for e in events
                ]
            )
            st.metric("Avg latency (ms)", f"{df['latency_ms'].mean():.1f}")
            st.metric("Avg chunks retrieved", f"{df['num_chunks'].mean():.1f}")
            st.dataframe(df)

    with col2:
        st.subheader("Evaluation Runs")
        runs = client.list_eval_runs().get("items", [])
        if not runs:
            st.info("No eval runs yet.")
        else:
            st.dataframe(
                pd.DataFrame(
                    [{"name": r["name"], "status": r["status"], "created_at": r["created_at"]} for r in runs]
                )
            )
        if st.button("Trigger evaluation run"):
            with st.spinner("Starting evaluation pipeline..."):
                result = client.trigger_eval()
            st.success(f"Eval run {result['id']} started with status {result['status']}")


if __name__ == "__main__":
    render_dashboard()
