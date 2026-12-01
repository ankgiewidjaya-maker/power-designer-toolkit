import streamlit as st
from calculations.protection import iec_curve_time, ct_secondary_current
from utils.export import rows_to_csv
from utils.history import add_history

CURVES = ["IEC Standard Inverse", "IEC Very Inverse", "IEC Extremely Inverse", "IEC Long-Time Inverse"]

def render():
    st.subheader("Relay Protection Setting Assistant")
    st.caption("Generic preliminary AC overcurrent screening. This module does not approve relay settings or prove selectivity.")
    st.warning("Use validated short-circuit results, exact relay documentation, CT data and an approved coordination study before applying settings.")
    st.markdown("#### 1. Relay and system information")
    c1,c2,c3 = st.columns(3)
    brand = c1.selectbox("Relay manufacturer / profile", ["Generic (brand-independent)", "ABB", "Schneider Electric", "Siemens", "SEL", "Other"])
    model = c1.text_input("Relay model (optional)", placeholder="e.g. REX610, Sepam, Easergy, SIPROTEC")
    voltage = c2.number_input("System nominal voltage (kV)", min_value=0.1, value=20.0)
    max_load = c2.number_input("Maximum phase load current (A primary)", min_value=0.1, value=200.0)
    ct_primary = c3.number_input("Phase CT primary rating (A)", min_value=1.0, value=400.0)
    ct_secondary = c3.selectbox("Phase CT secondary rating (A)", [1,5], index=1)

    st.markdown("#### 2. Phase overcurrent — 51 / 50")
    p1,p2,p3 = st.columns(3)
    phase_mult = p1.number_input("51 pickup / maximum load (×)", min_value=1.0, max_value=5.0, value=1.25, step=0.05)
    phase_curve = p1.selectbox("51 time-current curve", CURVES)
    phase_tms = p2.number_input("51 TMS", min_value=0.01, max_value=10.0, value=0.10, step=0.01, format="%.3f")
    phase_min = p2.number_input("Minimum phase fault current (kA primary)", min_value=0.0, value=1.0, step=0.1)
    phase_max = p3.number_input("Maximum phase fault current (kA primary)", min_value=0.0, value=10.0, step=0.5)
    use_50 = p3.checkbox("Assess 50 instantaneous element", value=True)
    pickup_50 = p3.number_input("50 pickup (A primary)", min_value=0.0, value=4000.0, disabled=not use_50)

    st.markdown("#### 3. Earth-fault overcurrent — 51N / 50N")
    e1,e2,e3 = st.columns(3)
    ef_ct_primary = e1.number_input("Earth-fault CT primary rating (A)", min_value=1.0, value=400.0)
    ef_ct_secondary = e1.selectbox("Earth-fault CT secondary rating (A)", [1,5], index=1)
    ef_pickup = e1.number_input("51N pickup (A primary equivalent)", min_value=0.1, value=40.0)
    ef_curve = e2.selectbox("51N time-current curve", CURVES)
    ef_tms = e2.number_input("51N TMS", min_value=0.01, max_value=10.0, value=0.10, step=0.01, format="%.3f")
    ef_min = e2.number_input("Minimum earth-fault current (kA primary)", min_value=0.0, value=0.1, step=0.05)
    ef_max = e3.number_input("Maximum earth-fault current (kA primary)", min_value=0.0, value=2.0, step=0.1)
    use_50n = e3.checkbox("Assess 50N instantaneous element", value=False)
    pickup_50n = e3.number_input("50N pickup (A primary equivalent)", min_value=0.0, value=200.0, disabled=not use_50n)

    if st.button("Calculate relay setting checks", type="primary"):
        errors = []
        if phase_max < phase_min: errors.append("Maximum phase fault current must be greater than or equal to minimum.")
        if ef_max < ef_min: errors.append("Maximum earth-fault current must be greater than or equal to minimum.")
        if errors:
            for error in errors: st.error(error)
            return

        phase_pickup = max_load * phase_mult
        phase_sec = ct_secondary_current(phase_pickup, ct_primary, ct_secondary)
        ef_sec = ct_secondary_current(ef_pickup, ef_ct_primary, ef_ct_secondary)
        phase_t_min = iec_curve_time(phase_min*1000, phase_pickup, phase_curve, phase_tms)
        phase_t_max = iec_curve_time(phase_max*1000, phase_pickup, phase_curve, phase_tms)
        ef_t_min = iec_curve_time(ef_min*1000, ef_pickup, ef_curve, ef_tms)
        ef_t_max = iec_curve_time(ef_max*1000, ef_pickup, ef_curve, ef_tms)

        st.markdown("### Results — 51 phase overcurrent")
        a,b,c = st.columns(3)
        a.metric("Candidate 51 pickup (primary)", f"{phase_pickup:.2f} A")
        b.metric("51 pickup (relay secondary)", f"{phase_sec:.3f} A")
        c.metric("Pickup / maximum load", f"{phase_mult:.2f} ×")
        st.write(f"Minimum phase fault operating time: **{phase_t_min:.3f} s**" if phase_t_min is not None else "Minimum phase fault is at or below pickup.")
        st.write(f"Maximum phase fault operating time: **{phase_t_max:.3f} s**" if phase_t_max is not None else "Maximum phase fault is at or below pickup.")
        st.write("Minimum phase fault exceeds pickup: **{}**".format("Yes" if phase_min*1000 > phase_pickup else "No"))
        if use_50:
            st.write(f"50 pickup: **{pickup_50:.1f} A primary** · Maximum phase fault above pickup: **{'Yes' if phase_max*1000 > pickup_50 else 'No'}**")

        st.markdown("### Results — 51N earth-fault overcurrent")
        a,b,c = st.columns(3)
        a.metric("51N pickup (primary)", f"{ef_pickup:.2f} A")
        b.metric("51N pickup (relay secondary)", f"{ef_sec:.3f} A")
        c.metric("Earth-fault CT ratio", f"{ef_ct_primary:g}/{ef_ct_secondary:g} A")
        st.write(f"Minimum earth-fault operating time: **{ef_t_min:.3f} s**" if ef_t_min is not None else "Minimum earth fault is at or below pickup.")
        st.write(f"Maximum earth-fault operating time: **{ef_t_max:.3f} s**" if ef_t_max is not None else "Maximum earth fault is at or below pickup.")
        if use_50n:
            st.write(f"50N pickup: **{pickup_50n:.1f} A primary equivalent** · Maximum earth fault above pickup: **{'Yes' if ef_max*1000 > pickup_50n else 'No'}**")

        st.markdown("### Engineering review notes")
        st.write("- Confirm curve definitions and constants against the exact relay model and firmware.")
        st.write("- Confirm CT ratio, class, burden, saturation, polarity and wiring.")
        st.write("- Confirm minimum and maximum fault currents from a validated study.")
        st.write("- Review inrush, motor starting, grounding method and upstream/downstream coordination.")
        st.write("- This calculation does not prove selectivity or determine final approved settings.")
        summary = {"51_pickup_primary_a":phase_pickup,"51_pickup_secondary_a":phase_sec,"51_min_time_s":phase_t_min,"51_max_time_s":phase_t_max,"51N_pickup_primary_a":ef_pickup,"51N_pickup_secondary_a":ef_sec,"51N_min_time_s":ef_t_min,"51N_max_time_s":ef_t_max}
        add_history("Protection Assistant", f"{brand} {model} · {voltage:g} kV", summary)
        rows = [("Relay profile",brand),("Relay model",model or "Not entered"),("System voltage (kV)",voltage),("Maximum load (A)",max_load),("Phase CT ratio",f"{ct_primary:g}/{ct_secondary:g}"),("51 pickup primary (A)",phase_pickup),("51 pickup secondary (A)",phase_sec),("51 curve",phase_curve),("51 TMS",phase_tms),("51 min fault (kA)",phase_min),("51 max fault (kA)",phase_max),("51 min operating time (s)",phase_t_min),("51 max operating time (s)",phase_t_max),("Earth-fault CT ratio",f"{ef_ct_primary:g}/{ef_ct_secondary:g}"),("51N pickup primary (A)",ef_pickup),("51N pickup secondary (A)",ef_sec),("51N curve",ef_curve),("51N TMS",ef_tms),("51N min fault (kA)",ef_min),("51N max fault (kA)",ef_max),("51N min operating time (s)",ef_t_min),("51N max operating time (s)",ef_t_max),("Assessment","Preliminary only — engineering review required")]
        st.download_button("Export relay setting report (CSV)", rows_to_csv(rows), "relay_protection_setting_report.csv", "text/csv")
