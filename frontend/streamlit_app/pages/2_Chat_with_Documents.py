import streamlit as st

from ..api_client import APIClient


def init_state():
    if "chat_session_id" not in st.session_state:
        st.session_state["chat_session_id"] = None
    if "chat_history" not in st.session_state:
        st.session_state["chat_history"] = []


def render_chat():
    st.title("💬 Chat with Your Documents")
    init_state()
    client = APIClient()
    documents = client.list_documents().get("items", [])
    doc_id_map = {doc["name"]: doc["id"] for doc in documents}

    st.sidebar.header("Context Scope")
    selected_docs = st.sidebar.multiselect("Share documents with the assistant", options=list(doc_id_map.keys()))
    selected_ids = [doc_id_map[name] for name in selected_docs]

    query = st.text_input("Ask a question about your documents")
    if st.button("Send") and query:
        with st.spinner("Thinking..."):
            response = client.chat_query(
                query=query, document_ids=selected_ids or None, chat_session_id=st.session_state["chat_session_id"]
            )
        st.session_state["chat_session_id"] = response["chat_session_id"]
        st.session_state["chat_history"].append(
            {"question": query, "answer": response["answer"], "citations": response["citations"]}
        )

    for entry in reversed(st.session_state["chat_history"]):
        st.markdown(f"**You:** {entry['question']}")
        st.markdown(f"**Assistant:** {entry['answer']}")
        if entry["citations"]:
            with st.expander("Citations"):
                for citation in entry["citations"]:
                    st.write(
                        f"{citation.get('document_name') or citation.get('document_id')} "
                        f"(page {citation.get('page')}): {citation.get('snippet')}"
                    )


if __name__ == "__main__":
    render_chat()
