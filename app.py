import streamlit as st
from pages.dashboard import render as render_dashboard
from pages.electrical_calculator import render as render_electrical
from pages.cable_voltage_drop import render as render_voltage_drop
from pages.protection import render as render_protection
from pages.engineering_notes import render as render_notes
from utils.history import initialize_history

st.set_page_config(page_title="Power Designer Toolkit", page_icon="⚡", layout="wide")

st.markdown("""
<style>
:root { --navy:#173B63; --blue:#2563EB; }
.block-container { padding-top: 1.6rem; padding-bottom: 2rem; }
section[data-testid="stSidebar"] { background: #F1F4F8; }
section[data-testid="stSidebar"] h1, section[data-testid="stSidebar"] h2 { color:#173B63; }
div[data-testid="stMetric"] { background:#F4F7FB; border:1px solid #DCE4EE; padding:12px; border-radius:9px; }
.pdt-subtitle { color:#64748B; font-size:0.92rem; }
</style>
""", unsafe_allow_html=True)

initialize_history()

with st.sidebar:
    st.markdown("# ⚡ PDT")
    st.caption("POWER DESIGNER TOOLKIT")
    st.markdown('<div class="pdt-subtitle">Professional Electrical Engineering</div>', unsafe_allow_html=True)
    st.divider()
    page = st.radio("WORKSPACE", [
        "Dashboard",
        "Electrical Calculator",
        "Cable Voltage Drop",
        "Protection Assistant",
        "Engineering Notes",
    ])
    st.divider()
    st.caption("Version 0.2.0 · Preliminary engineering tool")

st.title("⚡ Power Designer Toolkit")
st.caption("Industrial Engineering Edition · Preliminary electrical design utilities")

if page == "Dashboard":
    render_dashboard()
elif page == "Electrical Calculator":
    render_electrical()
elif page == "Cable Voltage Drop":
    render_voltage_drop()
elif page == "Protection Assistant":
    render_protection()
else:
    render_notes()
