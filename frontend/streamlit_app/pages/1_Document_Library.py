import streamlit as st

from ..api_client import APIClient


def render_library():
    st.title("📚 Document Library")
    client = APIClient()

    with st.form("upload_form"):
        uploaded_file = st.file_uploader("Upload PDF, Word, or PPT files", type=["pdf", "docx", "pptx", "txt"])
        description = st.text_area("Description", placeholder="Internal policy document, etc.")
        submitted = st.form_submit_button("Upload")
        if submitted:
            if not uploaded_file:
                st.warning("Please select a file to upload.")
            else:
                with st.spinner("Uploading..."):
                    response = client.upload_document(uploaded_file, description)
                st.success(f"Upload complete. Version status: {response['status']}")

    documents = client.list_documents()
    if not documents["items"]:
        st.info("No documents available yet.")
        return

    for doc in documents["items"]:
        with st.expander(f"{doc['name']} ({doc['file_type']})"):
            st.write(doc.get("description") or "No description provided.")
            st.write(f"Created: {doc['created_at']}")
            st.write(f"Updated: {doc['updated_at']}")
            st.subheader("Versions")
            for version in doc["versions"]:
                st.write(f"- Version {version['version_number']} ({version['status']})")


if __name__ == "__main__":
    render_library()
