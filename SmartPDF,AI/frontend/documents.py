"""Document library with page-level extraction preview and deletion."""

from __future__ import annotations

import streamlit as st

from backend.document_manager import remove_document
from database.db import fetch_documents, fetch_page_text


def render_documents() -> None:
    st.title("My Documents")
    st.caption("Manage your PDFs and inspect extracted text with its original page number.")
    documents = fetch_documents()
    if not documents:
        st.info("Your library is empty. Upload PDFs from the Dashboard.")
        return
    for doc in documents:
        with st.expander(f"📄 {doc['filename']} · {doc['total_pages']} pages"):
            col, action = st.columns([4, 1])
            col.caption(f"Status: {doc['processing_status']} · Extracted {doc['extracted_chars']:,} characters")
            if action.button("Delete", key=f"delete_{doc['id']}"):
                remove_document(doc)
                st.success("Document deleted.")
                st.rerun()
            with st.expander("Preview extracted pages"):
                for page in fetch_page_text(doc["id"]):
                    st.markdown(f"**Page {page['page_number']}**")
                    if page["text"]:
                        st.text(page["text"][:4000] + ("…" if len(page["text"]) > 4000 else ""))
                    else:
                        st.caption("No selectable text found on this page. OCR support is planned for a later phase.")
