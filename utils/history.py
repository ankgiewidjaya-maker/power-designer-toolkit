import streamlit as st
from datetime import datetime

def initialize_history():
    if "calculation_history" not in st.session_state:
        st.session_state.calculation_history = []

def add_history(module: str, summary: str, result: dict):
    initialize_history()
    st.session_state.calculation_history.insert(0, {
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "module": module,
        "summary": summary,
        "result": result,
    })
    st.session_state.calculation_history = st.session_state.calculation_history[:50]
