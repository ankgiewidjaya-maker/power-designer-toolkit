import streamlit as st

def render():
    st.subheader("Engineering Dashboard")
    st.info("Preliminary engineering calculations only. Verify all inputs, assumptions, manufacturer data and applicable project standards.")
    history = st.session_state.get("calculation_history", [])
    c1, c2, c3 = st.columns(3)
    c1.metric("Available modules", "4")
    c2.metric("Session calculations", str(len(history)))
    c3.metric("Application version", "0.2.0")
    st.markdown("### Available engineering tools")
    a, b = st.columns(2)
    with a:
        st.markdown("**Electrical Calculator**")
        st.write("Three-phase current, apparent power and real power calculations.")
        st.markdown("**Cable Voltage Drop**")
        st.write("Preliminary AC/DC voltage-drop estimate with datasheet or area-based resistance.")
    with b:
        st.markdown("**Protection Assistant**")
        st.write("Preliminary phase and earth-fault overcurrent screening.")
        st.markdown("**Engineering Notes**")
        st.write("Review checklist and session-based assumptions.")
    st.markdown("### Recent calculation activity")
    if history:
        st.dataframe([{"Time": x["timestamp"], "Module": x["module"], "Summary": x["summary"]} for x in history], use_container_width=True, hide_index=True)
    else:
        st.caption("No calculations recorded in this browser session yet.")
    st.caption("Session history is temporary and is cleared when the session is lost.")
