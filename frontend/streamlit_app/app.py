import streamlit as st

from .api_client import APIClient

st.set_page_config(page_title="AI Document Assistant", layout="wide")

st.title("AI Document Assistant")
st.write(
    "Use the pages in the sidebar to upload documents, chat with them, "
    "and review evaluation and observability metrics."
)

client = APIClient()
health = client.health_check()
st.success(f"Backend status: {health.get('status')}")
