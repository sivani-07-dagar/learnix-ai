import streamlit as st
import os
from dotenv import load_dotenv

load_dotenv()


st.set_page_config(
    page_title="Learnix – Learn From Your Own Book",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="collapsed"
)

from auth.db import init_db
init_db()

try:
   from views import show_landing, show_home, show_ai_tutor, show_notes, show_solved_paper
except Exception as e:
    st.error(f"Import failed: {e}")
    st.stop()

if 'user' not in st.session_state:
    st.session_state.user = None
if 'page' not in st.session_state:
    st.session_state.page = 'landing'

from views import show_landing, show_home, show_ai_tutor, show_notes, show_solved_paper
from utils import inject_css

LIGHT_THEME_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@400;600;700&family=Lato:wght@300;400;700&display=swap');

:root {
    --cream:       #FAF6EF;
    --parchment:   #F2EBD9;
    --warm-tan:    #E8D9BC;
    --amber-gold:  #C8953A;
    --deep-amber:  #A0722A;
    --brown-text:  #3D2B1F;
    --muted-brown: #7A5C42;
    --soft-border: #D9C8A8;
    --ink:         #2C1A0E;
}

/* ── Page background ── */
.stApp {
    background-color: var(--cream) !important;
    font-family: 'Lato', sans-serif !important;
}

/* ── Sidebar ── */
section[data-testid="stSidebar"] {
    background-color: var(--parchment) !important;
    border-right: 1px solid var(--soft-border) !important;
}
section[data-testid="stSidebar"] .stMarkdown p,
section[data-testid="stSidebar"] label {
    color: var(--brown-text) !important;
}

/* ── Headings ── */
h1, h2, h3 {
    font-family: 'Playfair Display', serif !important;
    color: var(--ink) !important;
}

/* ── Buttons ── */
.stButton > button {
    background: transparent !important;
    border: 1px solid var(--soft-border) !important;
    color: var(--muted-brown) !important;
    border-radius: 9px !important;
    font-family: 'Lato', sans-serif !important;
    font-size: 0.88rem !important;
    padding: 0.5rem 1rem !important;
    transition: all 0.15s ease !important;
}
.stButton > button:hover {
    background: var(--warm-tan) !important;
    color: var(--brown-text) !important;
    border-color: var(--amber-gold) !important;
}

/* ── File uploader & inputs ── */
.stFileUploader, .stTextInput > div > div {
    background: #FDF9F2 !important;
    border: 1px solid var(--soft-border) !important;
    border-radius: 10px !important;
}

/* ── Chat messages ── */
.stChatMessage {
    background: #FDF9F2 !important;
    border: 1px solid var(--warm-tan) !important;
    border-radius: 12px !important;
    color: var(--brown-text) !important;
}

/* ── Scrollbar ── */
::-webkit-scrollbar { width: 6px; }
::-webkit-scrollbar-track { background: var(--parchment); }
::-webkit-scrollbar-thumb { background: var(--warm-tan); border-radius: 10px; }
::-webkit-scrollbar-thumb:hover { background: var(--amber-gold); }
</style>
"""

def render_sidebar():
    inject_css()
    st.markdown(LIGHT_THEME_CSS, unsafe_allow_html=True)
    user = st.session_state.user

    with st.sidebar:
        # Logo
        st.markdown("""
        <div style="text-align:center;padding:1.5rem 0 1rem;">
            <div style="
                width:58px;height:58px;
                background:linear-gradient(135deg,#C8953A,#A0722A);
                border-radius:16px;
                display:flex;align-items:center;justify-content:center;
                font-size:1.7rem;
                margin:0 auto 0.7rem;
                box-shadow:0 3px 14px rgba(160,114,42,0.28);
            ">📚</div>
            <h2 style="
                margin:0;
                font-family:'Playfair Display',serif;
                font-size:1.5rem;
                font-weight:700;
                color:#2C1A0E;
                letter-spacing:0.02em;
            ">Learnix</h2>
            <p style="
                color:#7A5C42;
                font-size:0.68rem;
                margin:0.2rem 0 0;
                text-transform:uppercase;
                letter-spacing:0.07em;
                font-weight:300;
            ">Learn From Your Own Book</p>
        </div>
        <div style="height:1px;background:linear-gradient(90deg,transparent,#D9C8A8,transparent);margin:0.5rem 0 1.2rem;"></div>
        """, unsafe_allow_html=True)

        # User info
        if user:
            st.markdown(f"""
            <div style="
                background:rgba(200,149,58,0.1);
                border:1px solid rgba(200,149,58,0.28);
                border-radius:11px;
                padding:0.8rem 1rem;
                margin-bottom:1.2rem;
            ">
                <p style="color:#A0722A;font-size:0.65rem;margin:0 0 0.2rem;
                          font-weight:700;text-transform:uppercase;letter-spacing:0.07em;">
                    Signed In As
                </p>
                <p style="color:#2C1A0E;font-weight:700;margin:0;
                          font-size:0.9rem;font-family:'Playfair Display',serif;">
                    {user['name']}
                </p>
                <p style="color:#7A5C42;font-size:0.73rem;margin:0;">{user['email']}</p>
            </div>
            """, unsafe_allow_html=True)

        # Navigation
        nav_items = [
            ("🏠", "Home",            "home"),
            ("🤖", "AI Tutor",        "ai_tutor"),
            ("📝", "Notes Generator", "notes"),
            ("📄", "Solved Paper",    "solved_paper"),
        ]

        current = st.session_state.page

        for icon, label, key in nav_items:
            is_active = (current == key)
            if is_active:
                st.markdown(f"""
                <div style="
                        background: rgba(200, 149, 58, 0.14);
    border: 1px solid rgba(200, 149, 58, 0.35);
                    border-radius:10px;
                    padding:0.6rem 0.9rem;
                    margin-bottom:0.35rem;
                    display:flex;align-items:center;gap:0.65rem;
                ">
                    <span style="font-size:1rem;">{icon}</span>
                    <span style="color:#A0722A;font-family:'Playfair Display',serif;
                                 font-weight:700;font-size:0.9rem;">{label}</span>
                    <span style="margin-left:auto;width:6px;height:6px;
                                 background:#C8953A;border-radius:50%;"></span>
                </div>
                """, unsafe_allow_html=True)
            else:
                if st.button(f"{icon}  {label}", key=f"nav_{key}", use_container_width=True):
                    st.session_state.page = key
                    st.rerun()

        st.markdown('<div style="height:1px;background:#E8D9BC;margin:1.2rem 0;"></div>',
                    unsafe_allow_html=True)

        if st.button("🚪  Logout", use_container_width=True, key="logout_btn"):
            for k in list(st.session_state.keys()):
                del st.session_state[k]
            st.session_state.page = 'landing'
            st.rerun()

        st.markdown("""
        <div style="text-align:center;padding:1.5rem 0 0.5rem;">
            <p style="color:#D9C8A8;font-size:0.67rem;margin:0;font-weight:300;">
                Learnix AI © 2026
            </p>
        </div>
        """, unsafe_allow_html=True)


def main():
    
    if not st.session_state.user:
        show_landing()
        return

    render_sidebar()

    page = st.session_state.get('page', 'home')

    if page == 'home':
        show_home()
    elif page == 'ai_tutor':
        show_ai_tutor()
    elif page == 'notes':
        show_notes()
    elif page == 'solved_paper':
        show_solved_paper()
    else:
        show_home()

if __name__ == "__main__":
    main()