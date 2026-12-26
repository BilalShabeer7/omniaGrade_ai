import streamlit as st
from groq import Groq

from config.settings import CONFIG
from core.ocr_pipeline import extract_pdf_with_3tier_ocr
from core.ct_highlighter import analyze_ct_signals, render_highlighted_html

st.set_page_config(page_title="OmniaGrade AI", layout="wide")
st.title("OmniaGrade AI — Lens-Style Assessment Studio")

with st.sidebar:
    api_key = st.text_input("Groq API Key (session only)", type="password")
    selected_ct = st.multiselect("Paul-Elder CT Standards", CONFIG.ct_standards, default=list(CONFIG.ct_standards[:5]))
    mode = st.selectbox("Highlight Mode", ["Auto"] + selected_ct)

uploaded = st.file_uploader("Upload Student Script (PDF)", type=["pdf"])
if uploaded and st.button("Analyze Script"):
    client = Groq(api_key=api_key) if api_key else None
    text, tiers = extract_pdf_with_3tier_ocr(uploaded.read(), client)
    flags, indicators = analyze_ct_signals(text, selected_ct)

    st.caption(f"OCR tiers used: {', '.join(tiers) or 'None'}")
    st.markdown(render_highlighted_html(flags, mode=mode), unsafe_allow_html=True)
    st.json(indicators)
