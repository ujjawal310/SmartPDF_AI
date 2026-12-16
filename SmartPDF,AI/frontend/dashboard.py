"""Overview dashboard and multi-file upload experience."""

from __future__ import annotations

import streamlit as st

from backend.document_manager import process_upload
from backend.pdf_processor import PDFProcessingError
from database.db import fetch_documents


def _upload_card() -> None:
    st.markdown('<div class="section-title">Add research documents</div>', unsafe_allow_html=True)
    files = st.file_uploader(
        "Choose one or more PDFs",
        type=["pdf"],
        accept_multiple_files=True,
        help="PDF files up to 50 MB each. Text is extracted page by page.",
    )
    if files and st.button("Process selected PDFs", type="primary", use_container_width=True):
        bar = st.progress(0, text="Preparing documents…")
        success, errors = 0, []
        for index, file in enumerate(files, start=1):
            try:
                process_upload(file.name, file.getvalue())
                success += 1
            except PDFProcessingError as exc:
                errors.append(f"{file.name}: {exc}")
            except Exception:
                errors.append(f"{file.name}: Processing failed. Please try again.")
            bar.progress(index / len(files), text=f"Processed {index} of {len(files)} files")
        if success:
            st.success(f"Added {success} document{'s' if success != 1 else ''} to your workspace.")
        for error in errors:
            st.error(error)
        st.rerun()


def render_dashboard() -> None:
    documents = fetch_documents()
    pages = sum(item["total_pages"] for item in documents)
    st.markdown(
        "<div class='hero'><h1>Your research workspace</h1>"
        "<p>Bring your papers together. SmartPDF AI keeps every page connected to its source.</p></div>",
        unsafe_allow_html=True,
    )

    with st.container(border=True):
        st.markdown("<div class='section-title'>How SmartPDF AI works</div>", unsafe_allow_html=True)
        st.markdown(
            "SmartPDF AI brings research papers into one workspace. It extracts text page by page so "
            "each passage can be traced to its source. The planned research pipeline will then find "
            "relevant evidence across papers, prepare an answer, and verify its citations."
        )
        st.graphviz_chart(
            r'''digraph SmartPDF {
                graph [rankdir=LR, bgcolor="transparent", pad="0.18", nodesep="0.30", ranksep="0.42"];
                node [shape=box, style="rounded,filled", fontname="Arial", fontsize=10, color="#d9dcf0", fontcolor="#302c59", margin="0.16,0.11"];
                edge [color="#8b87c9", penwidth=1.5, arrowsize=0.7];
                upload [label="Upload PDFs", fillcolor="#eeedff"];
                extract [label="Validate & extract\npage text", fillcolor="#eeedff"];
                index [label="Chunk & index\n(Phase 2)", fillcolor="#f3f4f8"];
                retrieve [label="Hybrid search\n(Phase 3)", fillcolor="#f3f4f8"];
                agents [label="Research agents\n(Phase 4+)", fillcolor="#f3f4f8"];
                verify [label="Verify sources\nand cite pages", fillcolor="#eaf7f0"];
                result [label="Answer, notes\nor report", fillcolor="#eaf7f0"];
                upload -> extract -> index -> retrieve -> agents -> verify -> result;
            }''',
            use_container_width=True,
        )

    stats = st.columns(3)
    stats[0].metric("Documents", len(documents))
    stats[1].metric("Pages indexed", pages)
    stats[2].metric("Questions asked", "—", help="Chat arrives in Phase 2.")

    left, right = st.columns([1.25, 1], gap="large")
    with left:
        st.markdown("<div class='section-title'>Upload PDFs</div>", unsafe_allow_html=True)
        st.caption("Select multiple papers to add them to this workspace.")
        _upload_card()
    with right:
        st.markdown("<div class='section-title'>Research tools</div>", unsafe_allow_html=True)
        st.caption("Your document workspace is ready for the next phases.")
        for title, detail in [
            ("✦  Ask across papers", "Evidence-linked answers and citations"),
            ("▤  Compare research", "Methods, datasets, findings, and gaps"),
            ("⌘  Build study materials", "Summaries, notes, and quizzes"),
        ]:
            with st.container(border=True):
                st.markdown(f"**{title}**  ·  *Coming in a later phase*")
                st.caption(detail)

    st.markdown("<div class='section-title'>Recent documents</div>", unsafe_allow_html=True)
    if not documents:
        with st.container(border=True):
            st.info("No documents yet. Upload a PDF to start building your research library.")
    else:
        for doc in documents[:5]:
            with st.container(border=True):
                name_col, meta_col, status_col = st.columns([3, 1.4, 1.2])
                name_col.markdown(f"**📄 {doc['filename']}**")
                meta_col.caption(f"{doc['total_pages']} pages")
                status_col.caption("Needs OCR" if doc["processing_status"] == "needs_ocr" else "✓ Text ready")
