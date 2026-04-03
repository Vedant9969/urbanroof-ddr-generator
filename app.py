"""
app.py  —  UrbanRoof DDR Generator (FastRouter Version)
"""

import streamlit as st
import os
import json
import time
from datetime import datetime

from extractor import extract_from_pdf
from analyzer import generate_ddr_json
from renderer import render_ddr_pdf

# ── Page config ─────────────────────────────────────────────
st.set_page_config(
    page_title="UrbanRoof DDR Generator",
    page_icon="🏗️",
    layout="centered"
)

# ── Header ─────────────────────────────────────────────────
st.markdown("""
# 🏗️ UrbanRoof DDR Generator
AI-powered Detailed Diagnostic Report from Inspection + Thermal documents
""")

st.info("Upload both documents → AI processes them → Download final DDR report")

# ── Upload Section ─────────────────────────────────────────
st.markdown("### 📂 Upload Documents")

col1, col2 = st.columns(2)

with col1:
    inspection_file = st.file_uploader("Inspection Report (PDF)", type=["pdf"])

with col2:
    thermal_file = st.file_uploader("Thermal Report (PDF)", type=["pdf"])

# ── Generate Button ────────────────────────────────────────
st.markdown("---")

generate_btn = st.button(
    "⚡ Generate DDR Report",
    use_container_width=True,
    disabled=not (inspection_file and thermal_file)
)

if not (inspection_file and thermal_file):
    st.warning("⚠️ Please upload both PDFs")

# ── Processing ─────────────────────────────────────────────
if generate_btn and inspection_file and thermal_file:
    try:
        st.info("Processing... please wait ⏳")

        # STEP 1 — Extract
        inspection_data = extract_from_pdf(inspection_file.read(), "inspection")
        thermal_data = extract_from_pdf(thermal_file.read(), "thermal")

        # STEP 2 — Convert to text
        inspection_text = " ".join([p["text"] for p in inspection_data["pages"]])
        thermal_text = " ".join([p["text"] for p in thermal_data["pages"]])

        # STEP 3 — Generate DDR JSON
        ddr_json = generate_ddr_json(inspection_text, thermal_text)

        # STEP 4 — Generate PDF
        pdf_bytes = render_ddr_pdf(
            ddr_json,
            inspection_data["all_images"],
            thermal_data["all_images"]
        )

        st.success("✅ DDR Report Generated Successfully!")

        # ── Stats ─────────────────────────────
        col1, col2, col3 = st.columns(3)
        col1.metric("Areas", len(ddr_json.get("area_observations", [])))
        col2.metric("Issues", len(ddr_json.get("severity_assessment", [])))
        col3.metric("Actions", len(ddr_json.get("recommended_actions", [])))

        # ── Preview JSON ─────────────────────
        with st.expander("🔍 Preview DDR JSON"):
            st.json(ddr_json)

        # ── Download ─────────────────────────
        filename = f"DDR_Report_{datetime.now().strftime('%Y%m%d')}.pdf"

        st.download_button(
            label="⬇️ Download DDR PDF",
            data=pdf_bytes,
            file_name=filename,
            mime="application/pdf",
            use_container_width=True
        )

    except Exception as e:
        st.error(f"❌ Error: {str(e)}")
        st.exception(e)

# ── Footer ────────────────────────────────────────────────
st.markdown("---")
st.markdown(
    f"<p style='text-align:center;'>UrbanRoof DDR Generator · Powered by FastRouter AI · {datetime.now().year}</p>",
    unsafe_allow_html=True
)