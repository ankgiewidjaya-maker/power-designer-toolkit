import streamlit as st

def render():
    st.subheader("Engineering Notes & Review Checklist")
    st.write("Use this checklist before treating a calculation as a design deliverable.")
    items = [
        "Confirm source data and revision",
        "Confirm system voltage and earthing arrangement",
        "Confirm load and operating scenarios",
        "Use validated short-circuit study results",
        "Verify manufacturer data sheets and equipment ratings",
        "Check applicable IEC/IEEE and project standards",
        "Have results independently reviewed by an authorized engineer",
    ]
    for item in items:
        st.checkbox(item, key="review_" + item)
    st.text_area("Assumptions / review comments", placeholder="Record assumptions, open points and required follow-up...")
    st.caption("Notes and checklist states are held in the current browser session only; they are not a secure project record.")
