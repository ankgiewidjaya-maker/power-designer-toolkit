import streamlit as st
from calculations.electrical import three_phase_current_from_kva, three_phase_kva_from_current, real_power_kw
from utils.export import rows_to_csv
from utils.history import add_history

def render():
    st.subheader("Electrical Calculator")
    mode = st.selectbox("Calculation", ["3-phase current from kVA", "3-phase apparent power from current", "Power factor and kW"])
    if mode == "3-phase current from kVA":
        c1, c2 = st.columns(2)
        kva = c1.number_input("Apparent power (kVA)", min_value=0.0, value=2000.0, step=100.0)
        kv = c2.number_input("Line-to-line voltage (kV)", min_value=0.001, value=20.0, step=1.0)
        if st.button("Calculate current", type="primary"):
            current = three_phase_current_from_kva(kva, kv)
            st.metric("Calculated line current", f"{current:.2f} A")
            add_history("Electrical Calculator", f"{kva:g} kVA at {kv:g} kV", {"current_a": current})
            st.download_button("Export result CSV", rows_to_csv([("Apparent power (kVA)", kva), ("Voltage (kV)", kv), ("Current (A)", round(current, 4))]), "electrical_current_result.csv", "text/csv")
    elif mode == "3-phase apparent power from current":
        c1, c2 = st.columns(2)
        current = c1.number_input("Line current (A)", min_value=0.0, value=100.0, step=10.0)
        kv = c2.number_input("Line-to-line voltage (kV)", min_value=0.001, value=20.0, step=1.0)
        if st.button("Calculate apparent power", type="primary"):
            kva = three_phase_kva_from_current(current, kv)
            st.metric("Apparent power", f"{kva:.2f} kVA")
            add_history("Electrical Calculator", f"{current:g} A at {kv:g} kV", {"apparent_power_kva": kva})
            st.download_button("Export result CSV", rows_to_csv([("Current (A)", current), ("Voltage (kV)", kv), ("Apparent power (kVA)", round(kva, 4))]), "apparent_power_result.csv", "text/csv")
    else:
        c1, c2 = st.columns(2)
        kva = c1.number_input("Apparent power (kVA)", min_value=0.0, value=500.0, step=50.0)
        pf = c2.number_input("Power factor", min_value=0.0, max_value=1.0, value=0.90, step=0.01)
        if st.button("Calculate real power", type="primary"):
            kw = real_power_kw(kva, pf)
            st.metric("Real power", f"{kw:.2f} kW")
            add_history("Electrical Calculator", f"{kva:g} kVA at PF {pf:g}", {"real_power_kw": kw})
            st.download_button("Export result CSV", rows_to_csv([("Apparent power (kVA)", kva), ("Power factor", pf), ("Real power (kW)", round(kw, 4))]), "real_power_result.csv", "text/csv")
