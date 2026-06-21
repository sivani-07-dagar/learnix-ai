import streamlit as st
from fpdf import FPDF
import io
import os

CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Sora:wght@300;400;500;600;700;800&family=DM+Sans:wght@300;400;500;600&display=swap');

:root {
    --bg-primary: #FDF9F2;
    --bg-secondary: #fdfbf2;
    --bg-card: #FDF9F2;
    --bg-card-hover: #1A2540;
    --accent-blue: #4F8EF7;
    --accent-violet: #7C5CFC;
    --accent-teal: #00C9A7;
    --accent-amber: #FFB830;
    --text-primary: #020e32;
    --text-secondary: #8B9CC8;
    --text-muted: #4A5578;
    --border: rgba(79,142,247,0.15);
    --border-hover: rgba(79,142,247,0.4);
    --gradient-hero: linear-gradient(135deg, #4F8EF7 0%, #7C5CFC 50%, #00C9A7 100%);
   --gradient-card: linear-gradient(145deg, #FDF9F2, #F0E6D0);
    --shadow: 0 4px 24px rgba(0,0,0,0.4);
    --shadow-glow: 0 0 40px rgba(79,142,247,0.15);
}

/* Fix Expander - remove black bg, style warmly */
[data-testid="stExpander"] {
    background: linear-gradient(145deg, #FDF9F2, #F5ECD8) !important;
    border: 1px solid rgba(200,149,58,0.25) !important;
    border-radius: 16px !important;
    overflow: hidden !important;
    box-shadow: 0 2px 12px rgba(160,114,42,0.08) !important;
}

[data-testid="stExpander"] summary {
    background: linear-gradient(135deg, rgba(200,149,58,0.12), rgba(160,114,42,0.08)) !important;
    border-radius: 14px !important;
    padding: 0.8rem 1.2rem !important;
    color: #2C1A0E !important;
    font-family: 'Sora', sans-serif !important;
    font-weight: 600 !important;
    font-size: 1rem !important;
    border: none !important;
}

[data-testid="stExpander"] summary:hover {
    background: linear-gradient(135deg, rgba(200,149,58,0.2), rgba(160,114,42,0.14)) !important;
}

[data-testid="stExpander"] summary > span {
    color: #2C1A0E !important;
}

[data-testid="stExpander"] summary svg {
    fill: #C8953A !important;
    stroke: #C8953A !important;
}

[data-testid="stExpanderDetails"] {
    background: #FDF9F2 !important;
    border-top: 1px solid rgba(200,149,58,0.15) !important;
    padding: 1rem !important;
}

/* Hide the bleeding Material Icon text in expander */
[data-testid="stExpander"] summary p {
    display: none !important;
}

[data-testid="stExpander"] details summary::before {
    content: "➕ Upload New Book" !important;
    color: #2C1A0E !important;
    font-family: 'Sora', sans-serif !important;
    font-weight: 600 !important;
    font-size: 1rem !important;
}

/* Fix file uploader button dark background */
[data-testid="stFileUploaderDropzoneInstructions"] {
    background: #FDF9F2 !important;
    color: #2C1A0E !important;
}

[data-testid="stFileUploader"] button,
[data-testid="stFileUploaderDropzone"] button {
    background: linear-gradient(135deg, #C8953A, #A0722A) !important;
    color: white !important;
    border: none !important;
    border-radius: 10px !important;
}

[data-testid="stFileUploaderDropzone"] {
    background: #FDF9F2 !important;
    border: 2px dashed rgba(200,149,58,0.35) !important;
    border-radius: 12px !important;
    color: #7A5C42 !important;
}

/* Nuke any dark backgrounds inside expander */
[data-testid="stExpander"] * {
    background-color: transparent !important;
}
[data-testid="stExpander"] [data-testid="stFileUploaderDropzone"] {
    background: #FDF9F2 !important;
}

.st-emotion-cache-18kf3ut{
flex-direction: column;
    width: 100%;
    max-width: 100%;
    min-width: 1rem;
    height: auto;
    # background: #ffb95e9c;
    border-radius: 8px;}

* { font-family: 'DM Sans', sans-serif !important; }
h1, h2, h3 { font-family: 'Sora', sans-serif !important; }

[data-testid="stAppViewContainer"] {
    background: var(--bg-primary) !important;
    background-image: 
        radial-gradient(ellipse at 20% 10%, rgba(79,142,247,0.08) 0%, transparent 50%),
        radial-gradient(ellipse at 80% 90%, rgba(124,92,252,0.06) 0%, transparent 50%) !important;
}

[data-testid="stHeader"] { background: transparent !important; }
[data-testid="stSidebar"] {
    background: var(--bg-secondary) !important;
    border-right: 1px solid var(--border) !important;
}
[data-testid="stSidebar"] * { color: var(--text-primary) !important; }

.stButton > button {
    background: linear-gradient(135deg, #C8953A, #A0722A) !important;
    color: white !important;
    border: none !important;
    border-radius: 12px !important;
    padding: 0.6rem 1.5rem !important;
    font-family: 'Playfair Display', serif !important;
    font-weight: 700 !important;
    font-size: 0.9rem !important;
    transition: all 0.3s ease !important;
    box-shadow: 0 4px 15px rgba(160,114,42,0.3) !important;
}
.stButton > button:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 8px 25px rgba(160,114,42,0.45) !important;
}

.stTextInput > div > div > input,
.stTextInput > label,
.stSelectbox > label,
.stSelectbox > div > div {
    background: var(--bg-card) !important;
    color: var(--text-primary) !important;
    border: 1px solid var(--border) !important;
    border-radius: 10px !important;
}
.stTextInput > div > div > input:focus {
    border-color: var(--accent-blue) !important;
    box-shadow: 0 0 0 2px rgba(79,142,247,0.2) !important;
}

label { color: var(--text-secondary) !important; font-weight: 500 !important; }

[data-testid="stFileUploader"] {
    background: var(--bg-card) !important;
    border: 2px dashed var(--border) !important;
    border-radius: 16px !important;
    padding: 1.5rem !important;
}

.stMarkdown, .stMarkdown p, .stMarkdown li { color: var(--text-primary) !important; }

div[data-testid="metric-container"] {
    background: var(--bg-card) !important;
    border: 1px solid var(--border) !important;
    border-radius: 16px !important;
    padding: 1.2rem !important;
}

[data-testid="stSelectbox"] > div > div {
    background: var(--bg-card) !important;
    color: var(--text-primary) !important;
    border: 1px solid var(--border) !important;
    border-radius: 10px !important;
}

.stSpinner { color: var(--accent-blue) !important; }

/* Scrollbar */
::-webkit-scrollbar { width: 6px; }
::-webkit-scrollbar-track { background: var(--bg-secondary); }
::-webkit-scrollbar-thumb { background: var(--text-muted); border-radius: 3px; }
::-webkit-scrollbar-thumb:hover { background: var(--accent-blue); }

/* Radio buttons */
[data-testid="stRadio"] label { color: var(--text-secondary) !important; }
[data-testid="stRadio"] { background: var(--bg-card); border-radius: 12px; padding: 0.5rem 1rem; border: 1px solid var(--border); }

/* Tabs */
[data-testid="stTabs"] button {
    color: var(--text-secondary) !important;
    font-family: 'Sora', sans-serif !important;
    font-weight: 500 !important;
}
[data-testid="stTabs"] button[aria-selected="true"] {
    color: var(--accent-blue) !important;
    border-bottom-color: var(--accent-blue) !important;
}

/* Password input */
input[type="password"] {
    background: var(--bg-card) !important;
    color: var(--text-primary) !important;
    border: 1px solid var(--border) !important;
    border-radius: 10px !important;
}

/* Alert / info boxes */
[data-testid="stAlert"] {
    background: rgba(79,142,247,0.08) !important;
    border: 1px solid rgba(79,142,247,0.3) !important;
    border-radius: 12px !important;
    color: var(--text-primary) !important;
}
</style>
"""

def inject_css():
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

def card(title, content, icon="📄", color="#C8953A", extra_css=""):
    return f"""
    <div style="
        background: linear-gradient(145deg, #FDF9F2, #F0E6D0);
        border: 1px solid rgba(200,149,58,0.2);
        border-top: 3px solid {color};
        border-radius: 16px;
        padding: 1.4rem 1.6rem;
        margin-bottom: 1rem;
        transition: all 0.3s;
        box-shadow: 0 2px 12px rgba(160,114,42,0.08);
        {extra_css}
    ">
        <div style="display:flex;align-items:center;gap:10px;margin-bottom:0.5rem;">
            <span style="font-size:1.4rem;">{icon}</span>
            <h4 style="margin:0;color:#2C1A0E;font-family:'Playfair Display',serif;font-size:1rem;font-weight:700;">{title}</h4>
        </div>
        <p style="margin:0;color:#7A5C42;font-size:0.9rem;line-height:1.6;">{content}</p>
    </div>"""

def hero_card(html):
    st.markdown(html, unsafe_allow_html=True)

def section_header(title, subtitle="", icon=""):
    st.markdown(f"""
    <div style="margin-bottom:2rem;">
        <h2 style="
            font-family:'Playfair Display',serif;
            color:#2C1A0E;
            font-size:1.8rem;
            font-weight:700;
            margin:0 0 0.3rem;
        ">{icon} {title}</h2>
        {f'<p style="color:#7A5C42;margin:0;font-size:0.95rem;">{subtitle}</p>' if subtitle else ''}
        <div style="width:50px;height:3px;background:linear-gradient(90deg,#C8953A,#A0722A);border-radius:2px;margin-top:0.7rem;"></div>
    </div>
    """, unsafe_allow_html=True)
    
def badge(text, color="#4F8EF7"):
    return f'<span style="background:rgba(79,142,247,0.15);color:{color};border:1px solid {color}40;border-radius:20px;padding:3px 12px;font-size:0.75rem;font-weight:600;">{text}</span>'

def text_to_pdf_bytes(text, title="Learnix Output"):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 18)
    pdf.set_text_color(20, 40, 80)
    pdf.cell(0, 12, title, ln=True, align="C")
    pdf.set_draw_color(79, 142, 247)
    pdf.line(10, pdf.get_y(), 200, pdf.get_y())
    pdf.ln(4)
    pdf.set_font("Helvetica", size=10)
    pdf.set_text_color(30, 30, 30)
    
    for line in text.split("\n"):
        line = line.strip()
        if not line:
            pdf.ln(3)
            continue
        if line.startswith("## "):
            pdf.set_font("Helvetica", "B", 13)
            pdf.set_text_color(79, 142, 247)
            pdf.multi_cell(0, 8, line[3:])
            pdf.set_font("Helvetica", size=10)
            pdf.set_text_color(30, 30, 30)
        elif line.startswith("### "):
            pdf.set_font("Helvetica", "B", 11)
            pdf.set_text_color(60, 60, 100)
            pdf.multi_cell(0, 7, line[4:])
            pdf.set_font("Helvetica", size=10)
            pdf.set_text_color(30, 30, 30)
        elif line.startswith("# "):
            pdf.set_font("Helvetica", "B", 15)
            pdf.set_text_color(20, 40, 100)
            pdf.multi_cell(0, 9, line[2:])
            pdf.set_font("Helvetica", size=10)
            pdf.set_text_color(30, 30, 30)
        else:
            safe = line.encode('latin-1', 'replace').decode('latin-1')
            pdf.multi_cell(0, 6, safe)
    
    return bytes(pdf.output())
