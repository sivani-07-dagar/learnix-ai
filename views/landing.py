import streamlit as st

# ── Try to import inject_css safely ──────────────────────────────────────────
try:
    from utils import inject_css
    _has_inject_css = True
except ImportError:
    _has_inject_css = False

LANDING_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:ital,wght@0,400;0,700;1,400&family=Lato:wght@300;400;700&display=swap');

:root {
    --cream:#FAF6EF; --parchment:#F2EBD9; --warm-tan:#E8D9BC;
    --amber:#C8953A; --deep-amber:#A0722A;
    --ink:#2C1A0E; --muted:#7A5C42; --border:#D9C8A8;
}

section[data-testid="stSidebar"] { display: none !important; }
[data-testid="collapsedControl"]  { display: none !important; }

.stApp { background-color: var(--cream) !important; }
.block-container { padding-top: 0 !important; }
header[data-testid="stHeader"] { display: none !important; }

/* ── Topbar ── */
.topbar {
    position: sticky; top: 0; z-index: 100;
    background: rgba(250,246,239,0.97);
    backdrop-filter: blur(10px);
    border-bottom: 1px solid var(--border);
    display: flex; align-items: center; justify-content: space-between;
    padding: 0.75rem 2.5rem;
}
.topbar-logo { display: flex; align-items: center; gap: 0.6rem; }
.topbar-logo .icon {
    width: 36px; height: 36px;
    background: linear-gradient(135deg,#C8953A,#7A4A10);
    border-radius: 10px; display: flex; align-items: center;
    justify-content: center; font-size: 1.1rem;
}
.topbar-logo span {
    font-family: 'Playfair Display', serif;
    font-size: 1.25rem; font-weight: 700; color: #2C1A0E;
}

/* ── Hero ── */
.landing-hero {
    justify-items: center;
    text-align: center;
    padding: 2rem 1rem 1rem;
    align-items: center;
}
.logo-ring {
    width: 72px; height: 72px;
    background: linear-gradient(135deg,#C8953A,#7A4A10);
    border-radius: 22px; display: flex; align-items: center;
    justify-content: center; margin: 0 auto 1.2rem;
    font-size: 2.2rem; box-shadow: 0 6px 26px rgba(160,114,42,0.3);
    animation: float 3s ease-in-out infinite;
}
@keyframes float { 0%,100%{transform:translateY(0)} 50%{transform:translateY(-8px)} }
.brand-name {
    font-family: 'Playfair Display', serif; font-size: 3.2rem;
    font-weight: 700; color: #2C1A0E; line-height: 1.1; margin: 0;
}
.tagline { font-size: 0.95rem; color: #7A5C42; font-style: italic; margin-top: 0.4rem; }
.ornament { color: #C8953A; }
.hero-desc { color: #7A5C42; font-size: 0.92rem; max-width: 490px; margin: 1.2rem auto; line-height: 1.75; font-weight: 300; }

/* ── Features ── */
.feature-grid {
    display: grid; grid-template-columns: repeat(auto-fit, minmax(190px, 1fr));
    gap: 1rem; max-width: 860px; margin: 3rem auto 2rem;
}
.feature-card {
    background: #FDF9F2; border: 1px solid #D9C8A8;
    border-radius: 16px; padding: 1.4rem 1.1rem; text-align: center; transition: all 0.25s;
}
.feature-card:hover { border-color: #C8953A; transform: translateY(-4px); box-shadow: 0 10px 32px rgba(160,114,42,0.14); }
.feature-icon { font-size: 2rem; margin-bottom: 0.7rem; display: block; }
.feature-title { font-family: 'Playfair Display', serif; font-size: 0.95rem; font-weight: 700; color: #2C1A0E; margin-bottom: 0.35rem; }
.feature-desc { font-size: 0.8rem; color: #7A5C42; line-height: 1.55; }

.divider { height: 1px; background: linear-gradient(90deg,transparent,#D9C8A8,transparent); margin: 0 auto 2rem; max-width: 560px; }

/* ── Dialog / Modal — force light theme on ALL wrappers ── */
div[data-testid="stDialog"],
div[data-testid="stDialog"] > div,
div[data-testid="stDialog"] > div > div,
div[data-testid="stDialog"] > div > div > div,
[data-baseweb="dialog"],
[data-baseweb="dialog"] > div,
[role="dialog"],
[role="dialog"] > div {
    background: #FDF9F2 !important;
    background-color: #FDF9F2 !important;
    border-radius: 22px !important;
    box-shadow: 0 20px 60px rgba(44,26,14,0.22) !important;
}
div[data-testid="stDialog"] > div {
    border: 1px solid var(--border) !important;
}

/* Force all text/bg inside dialog to light */
div[data-testid="stDialog"] p,
div[data-testid="stDialog"] span,
div[data-testid="stDialog"] div:not(input) {
    color: #2C1A0E !important;
    background-color: transparent !important;
}

/* Backdrop overlay */
[data-baseweb="layer"] > div:first-child {
    background: rgba(44,26,14,0.4) !important;
}

/* ── Dialog — tabs ── */
div[data-testid="stDialog"] .stTabs [aria-selected="true"] {
    background: linear-gradient(135deg,#C8953A,#A0722A) !important;
    color: #fff !important; font-weight: 700 !important;
    border-radius: 8px !important;
}

/* ── Dialog — heading ── */
div[data-testid="stDialog"] h2 {
    font-family: 'Playfair Display', serif !important;
    color: #2C1A0E !important;
    text-align: center;
}

/* ── Dialog — input label ── */
div[data-testid="stDialog"] .stTextInput label {
    color: #5A3E28 !important;
    font-size: 0.82rem !important;
    font-weight: 600 !important;
    margin-bottom: 2px !important;
    background: transparent !important;
}

/* ── Dialog — input field ── */
div[data-testid="stDialog"] .stTextInput > div > div > input {
    background: #FFFFFF !important;
    border: 1.5px solid var(--border) !important;
    border-radius: 9px !important;
    color: #2C1A0E !important;
    padding: 0.5rem 0.75rem !important;
    font-size: 0.9rem !important;
}
div[data-testid="stDialog"] .stTextInput > div > div > input::placeholder {
    color: #B8A080 !important;
    font-style: italic;
    font-size: 0.85rem;
    opacity: 1 !important;
}
div[data-testid="stDialog"] .stTextInput > div > div > input:focus {
    border-color: var(--amber) !important;
    box-shadow: 0 0 0 3px rgba(200,149,58,0.15) !important;
    outline: none !important;
}

/* ── Dialog — button ── */
div[data-testid="stDialog"] .stButton > button {
    background: linear-gradient(135deg,#C8953A,#A0722A) !important;
    color: #fff !important; border: none !important;
    border-radius: 10px !important;
    font-family: 'Playfair Display', serif !important;
    font-weight: 700 !important;
    box-shadow: 0 3px 14px rgba(160,114,42,0.28) !important;
    transition: transform 0.15s !important;
}
div[data-testid="stDialog"] .stButton > button:hover {
    transform: translateY(-1px) !important;
}

/* Topbar Streamlit buttons */
.topbar-st-btns .stButton > button {
    font-family: 'Lato', sans-serif !important;
    font-size: 0.82rem !important;
}
.topbar-st-btns .stButton:first-child > button {
    background: transparent !important;
    color: var(--muted) !important;
    border: 1.5px solid var(--border) !important;
    border-radius: 8px !important;
    box-shadow: none !important;
}
.topbar-st-btns .stButton:first-child > button:hover {
    border-color: var(--amber) !important;
    color: var(--deep-amber) !important;
}
</style>
"""


# ── Dialog ────────────────────────────────────────────────────────────────────
@st.dialog("🚀 Welcome to Learnix")
def auth_dialog():
    st.markdown(
        "<p style='text-align:center;color:#7A5C42;font-size:0.8rem;"
        "margin-top:-1rem;margin-bottom:1rem;'>Sign in or create your free account</p>",
        unsafe_allow_html=True,
    )
    tab1, tab2 = st.tabs(["🔑 Login", "✏️ Sign Up"])
    with tab1:
        _login_form()
    with tab2:
        _signup_form()


def _login_form():
    from auth import login_user
    email    = st.text_input("Email Address", key="login_email", placeholder="you@email.com")
    password = st.text_input("Password",      key="login_pass",  placeholder="••••••••", type="password")

    if st.button("Login to Learnix →", key="login_btn", use_container_width=True):
        if email and password:
            success, result = login_user(email, password)
            if success:
                st.session_state.user      = result
                st.session_state.page      = "home"
                st.session_state.show_auth = False
                st.rerun()
            else:
                st.error(f"❌ {result}")
        else:
            st.warning("Please fill all fields.")


def _signup_form():
    from auth import signup_user
    name     = st.text_input("Full Name",     key="signup_name",  placeholder="Your Name")
    email    = st.text_input("Email Address", key="signup_email", placeholder="you@email.com")
    password = st.text_input("Password",      key="signup_pass",  placeholder="Min 6 characters", type="password")
    if st.button("Create Account ✦", key="signup_btn", use_container_width=True):
        if name and email and password:
            if len(password) < 6:
                st.warning("Password must be at least 6 characters.")
            else:
                success, result = signup_user(name, email, password)
                if success:
                    st.success("✅ Account created! Please switch to Login tab.")
                else:
                    st.error(f"❌ {result}")
        else:
            st.warning("Please fill all fields.")


# ── Main entry point ──────────────────────────────────────────────────────────
def show_landing():
    # ── GUARD: if already logged in, don't render landing at all ──
    if st.session_state.get("user"):
        return

    if _has_inject_css:
        inject_css()
    st.markdown(LANDING_CSS, unsafe_allow_html=True)

    # Init session state
    if "show_auth" not in st.session_state:
        st.session_state.show_auth = False
    if "auth_tab" not in st.session_state:
        st.session_state.auth_tab = "login"

    # ── Topbar ────────────────────────────────────────────────────────────────
    st.markdown("""
    <div class="topbar">
      <div class="topbar-logo">
        <div class="icon">📚</div>
        <span>Learnix</span>
      </div>
    </div>
    """, unsafe_allow_html=True)

    # ── Hero ──────────────────────────────────────────────────────────────────
    st.markdown("""
    <div class="landing-hero">
        <div class="logo-ring">📚</div>
        <h1 class="brand-name">Learnix</h1>
        <p class="tagline">
            <span class="ornament">✦</span> Learn From Your Own Book
            <span class="ornament">✦</span>
        </p>
        <p class="hero-desc">
            Your AI-powered study companion that reads your books, understands your syllabus,
            and helps you master any topic — from PDFs to perfect exam answers.
        </p>
    </div>
    """, unsafe_allow_html=True)

    # ── CTA buttons ───────────────────────────────────────────────────────────
    c1, c2, c3, c4 = st.columns([2.5, 1.5, 1.5, 2.5])
    with c2:
        if st.button("Get Started Free ✦", key="hero_signup", use_container_width=True):
            st.session_state.show_auth = True
            st.session_state.auth_tab  = "signup"
            st.rerun()
    with c3:
        if st.button("Login →", key="hero_login", use_container_width=True):
            st.session_state.show_auth = True
            st.session_state.auth_tab  = "login"
            st.rerun()

    # ── Features grid ─────────────────────────────────────────────────────────
    st.markdown("""
    <div class="feature-grid">
        <div class="feature-card">
            <span class="feature-icon">🤖</span>
            <div class="feature-title">AI Tutor</div>
            <div class="feature-desc">Ask anything from your book. Get exam-ready explanations instantly.</div>
        </div>
        <div class="feature-card">
            <span class="feature-icon">📝</span>
            <div class="feature-title">Notes Generator</div>
            <div class="feature-desc">Auto-generate structured notes from any chapter in seconds.</div>
        </div>
        <div class="feature-card">
            <span class="feature-icon">📄</span>
            <div class="feature-title">Solved Papers</div>
            <div class="feature-desc">Upload past papers and get answers from your study material.</div>
        </div>
        <div class="feature-card">
            <span class="feature-icon">📚</span>
            <div class="feature-title">Book Library</div>
            <div class="feature-desc">Upload multiple PDFs. Your personal AI library, always ready.</div>
        </div>
    </div>
    <div class="divider"></div>
    """, unsafe_allow_html=True)

    # ── Footer ────────────────────────────────────────────────────────────────
    st.markdown("""
    <div style="text-align:center;padding:2rem;color:#D9C8A8;font-size:0.72rem;font-weight:300;">
        Made with ❤️ for Students &nbsp;·&nbsp; Learnix AI © 2025
    </div>
    """, unsafe_allow_html=True)

    # ── Open dialog if triggered ──────────────────────────────────────────────
    if st.session_state.show_auth:
        auth_dialog()