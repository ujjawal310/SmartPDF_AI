"""SmartPDF AI Streamlit entry point."""

from __future__ import annotations

import streamlit as st

from database.db import initialize_database
from frontend.dashboard import render_dashboard


st.set_page_config(
    page_title="SmartPDF AI",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded",
)
initialize_database()

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@600;700;800&display=swap');
    html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
    .stApp { background: #f6f7fb; }
    [data-testid="stSidebar"] { background: #fff; border-right: 1px solid #e9eaf2; }
    [data-testid="stSidebar"] h1 { color: #29245b; font-family: Manrope, sans-serif; }
    .hero { padding: 1.5rem 1.8rem; border-radius: 20px; color: white;
      background: linear-gradient(115deg,#4f46a5,#7067d8 60%,#5e87db); margin-bottom: 1.25rem; }
    .hero h1 { color: white; font-family: Manrope,sans-serif; margin: 0 0 .35rem; }
    .hero p { color: #e8e9ff; margin: 0; font-size: 1.02rem; }
    [data-testid="stMetric"] { background: white; border: 1px solid #ececf3; padding: 1rem 1.15rem; border-radius: 16px; box-shadow: 0 3px 14px #2524560a; }
    .section-title { color:#28254f; font-family:Manrope,sans-serif; font-weight:700; font-size:1.15rem; }
    div.stButton > button { border-radius: 10px; }
    </style>
    """, unsafe_allow_html=True,
)

with st.sidebar:
    st.markdown("# ◈ SmartPDF AI")
    st.caption("Your research, in context")
    if "workspace_page" not in st.session_state:
        st.session_state.workspace_page = "Dashboard"

    def open_new_project() -> None:
        # A project workspace is represented by the dashboard in this phase.
        st.session_state.workspace_page = "Dashboard"

    st.button(
        "＋  New Project",
        type="primary",
        use_container_width=True,
        on_click=open_new_project,
        key="new_project_button",
    )
    st.divider()
    st.radio(
        "Workspace",
        ["Dashboard", "My Documents"],
        label_visibility="collapsed",
        key="workspace_page",
    )
    st.divider()
    st.caption("Research tools")
    for item in ("AI Chat", "Summarization", "Research Comparison", "Knowledge Graph", "Quiz Generator", "Study Notes", "Reports"):
        st.button(item, disabled=True, use_container_width=True, key=f"nav_{item}", help="Available in a later development phase")
    st.caption("Phase 1 · Document workspace")

if st.session_state.workspace_page == "Dashboard":
    render_dashboard()
else:
    from frontend.documents import render_documents

    render_documents()
