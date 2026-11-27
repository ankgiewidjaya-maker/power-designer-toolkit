import math
import csv
import io
import streamlit as st

st.set_page_config(
    page_title="Power Designer Toolkit",
    page_icon="⚡",
    layout="wide",
)

st.title("⚡ Power Designer Toolkit")
st.caption("Engineering utilities for railway power and substation design")
st.info(
    "Prototype for preliminary engineering calculations only. "
    "Verify inputs, assumptions, manufacturer data, and applicable standards "
    "before using results in an actual design."
)

with st.sidebar:
    st.header("Navigation")
    page = st.radio(
        "Choose a module",
        [
            "Dashboard",
            "Electrical Calculator",
            "Cable Voltage Drop",
            "Protection Assistant",
            "Engineering Notes",
        ],
    )
    st.divider()
    st.caption("Prototype v0.1 · No permanent data storage")

def result_csv(rows):
    out = io.StringIO()
    writer = csv.writer(out)
    writer.writerow(["Parameter", "Value"])
    writer.writerows(rows)
    return out.getvalue().encode("utf-8")

if page == "Dashboard":
    st.subheader("Dashboard")
    st.write("Quick tools for common Power Designer calculations.")
    c1, c2, c3 = st.columns(3)
    c1.metric("Available modules", "4")
    c2.metric("Data storage", "Session only")
    c3.metric("Deployment status", "Local prototype")
    st.markdown("### Available tools")
    a, b = st.columns(2)
    with a:
        st.markdown("**Electrical Calculator**")
        st.write("Calculate three-phase current from apparent power, or apparent power from current.")
        st.markdown("**Cable Voltage Drop**")
        st.write("Estimate voltage drop using user-provided conductor resistance/reactance.")
    with b:
        st.markdown("**Protection Assistant**")
        st.write("Perform basic CT ratio and circuit-breaker rating screening.")
        st.markdown("**Engineering Notes**")
        st.write("Record assumptions and identify items that require engineering review.")
    st.warning(
        "No relay settings, protection coordination, or equipment approval is generated "
        "by this prototype."
    )

elif page == "Electrical Calculator":
    st.subheader("Electrical Calculator")
    mode = st.selectbox(
        "Calculation",
        ["3-phase current from kVA", "3-phase apparent power from current", "Power factor and kW"],
    )
    if mode == "3-phase current from kVA":
        c1, c2 = st.columns(2)
        with c1:
            kva = st.number_input("Apparent power (kVA)", min_value=0.0, value=2000.0, step=100.0)
        with c2:
            kv = st.number_input("Line-to-line voltage (kV)", min_value=0.001, value=20.0, step=1.0)
        if st.button("Calculate current", type="primary"):
            current = kva / (math.sqrt(3) * kv)
            st.metric("Calculated line current", f"{current:.2f} A")
            st.caption("Assumes a balanced three-phase system.")
            st.download_button(
                "Export result CSV",
                result_csv([("Apparent power (kVA)", kva), ("Voltage (kV)", kv), ("Current (A)", round(current, 4))]),
                file_name="electrical_current_result.csv",
                mime="text/csv",
            )
    elif mode == "3-phase apparent power from current":
        c1, c2 = st.columns(2)
        with c1:
            current = st.number_input("Line current (A)", min_value=0.0, value=100.0, step=10.0)
        with c2:
            kv = st.number_input("Line-to-line voltage (kV)", min_value=0.001, value=20.0, step=1.0)
        if st.button("Calculate apparent power", type="primary"):
            kva = math.sqrt(3) * kv * current
            st.metric("Apparent power", f"{kva:.2f} kVA")
            st.download_button(
                "Export result CSV",
                result_csv([("Current (A)", current), ("Voltage (kV)", kv), ("Apparent power (kVA)", round(kva, 4))]),
                file_name="apparent_power_result.csv",
                mime="text/csv",
            )
    else:
        c1, c2 = st.columns(2)
        with c1:
            kva = st.number_input("Apparent power (kVA)", min_value=0.0, value=500.0, step=50.0)
        with c2:
            pf = st.number_input("Power factor", min_value=0.0, max_value=1.0, value=0.90, step=0.01)
        if st.button("Calculate real power", type="primary"):
            kw = kva * pf
            st.metric("Real power", f"{kw:.2f} kW")
            st.download_button(
                "Export result CSV",
                result_csv([("Apparent power (kVA)", kva), ("Power factor", pf), ("Real power (kW)", round(kw, 4))]),
                file_name="real_power_result.csv",
                mime="text/csv",
            )

elif page == "Cable Voltage Drop":
    st.subheader("Cable Voltage Drop — preliminary estimate")
    st.write("Enter conductor R and X values from the selected cable data sheet.")
    system = st.radio("System type", ["3-phase AC", "1-phase AC"], horizontal=True)
    c1, c2 = st.columns(2)
    with c1:
        current = st.number_input("Load current (A)", min_value=0.0, value=40.0, step=5.0)
        length = st.number_input("One-way cable length (m)", min_value=0.0, value=100.0, step=10.0)
        voltage = st.number_input("System voltage (V)", min_value=0.1, value=400.0, step=10.0)
    with c2:
        resistance = st.number_input("Conductor resistance R (ohm/km)", min_value=0.0, value=0.5, step=0.05, format="%.4f")
        reactance = st.number_input("Reactance X (ohm/km)", min_value=0.0, value=0.08, step=0.01, format="%.4f")
        pf = st.number_input("Power factor", min_value=0.0, max_value=1.0, value=0.90, step=0.01)
    if st.button("Calculate voltage drop", type="primary"):
        sin_phi = math.sqrt(max(0.0, 1 - pf**2))
        l_km = length / 1000
        if system == "3-phase AC":
            drop = math.sqrt(3) * current * l_km * (resistance * pf + reactance * sin_phi)
        else:
            drop = 2 * current * l_km * (resistance * pf + reactance * sin_phi)
        pct = drop / voltage * 100
        st.metric("Estimated voltage drop", f"{drop:.2f} V")
        st.metric("Voltage drop (%)", f"{pct:.2f}%")
        st.caption(
            "Estimate only. Confirm conductor temperature, installation method, "
            "parallel runs, harmonics, starting conditions, and applicable limits."
        )
        st.download_button(
            "Export result CSV",
            result_csv([
                ("System", system), ("Current (A)", current), ("Length (m)", length),
                ("Voltage (V)", voltage), ("R (ohm/km)", resistance), ("X (ohm/km)", reactance),
                ("Power factor", pf), ("Voltage drop (V)", round(drop, 4)),
                ("Voltage drop (%)", round(pct, 4)),
            ]),
            file_name="voltage_drop_result.csv",
            mime="text/csv",
        )

elif page == "Protection Assistant":
    st.subheader("Protection Assistant — preliminary screening")
    st.warning(
        "This module does not select final protection settings or prove selectivity. "
        "Use validated fault-study data and manufacturer documentation."
    )
    st.markdown("#### System and CT")
    c1, c2, c3 = st.columns(3)
    with c1:
        system_voltage = st.number_input("System nominal voltage (kV)", min_value=0.1, value=20.0, step=1.0)
        max_load = st.number_input("Maximum load current (A)", min_value=0.0, value=65.0, step=5.0)
    with c2:
        ct_primary = st.selectbox("CT primary rating (A)", [50, 75, 100, 150, 200, 300, 400, 600, 800, 1000], index=2)
        ct_secondary = st.selectbox("CT secondary (A)", [1, 5], index=0)
    with c3:
        fault_ka = st.number_input("Prospective fault current (kA)", min_value=0.0, value=10.0, step=1.0)
        design_duration = st.number_input("Design fault duration (s)", min_value=0.01, value=1.0, step=0.5)
    st.markdown("#### Circuit breaker candidate")
    a, b, c = st.columns(3)
    with a:
        cb_voltage = st.number_input("CB rated voltage (kV)", min_value=0.1, value=24.0, step=1.0)
    with b:
        cb_current = st.number_input("CB continuous current (A)", min_value=1.0, value=630.0, step=10.0)
    with c:
        cb_breaking = st.number_input("CB breaking rating (kA)", min_value=0.1, value=25.0, step=1.0)
    d, e = st.columns(2)
    with d:
        cb_withstand = st.number_input("CB short-time withstand (kA)", min_value=0.1, value=25.0, step=1.0)
    with e:
        cb_duration = st.number_input("CB withstand duration (s)", min_value=0.1, value=3.0, step=0.5)
    if st.button("Run preliminary checks", type="primary"):
        ct_secondary_load = max_load * ct_secondary / ct_primary
        st.markdown("#### Results")
        r1, r2, r3 = st.columns(3)
        r1.metric("CT secondary at max load", f"{ct_secondary_load:.3f} A")
        r2.metric("CB voltage entered", f"{cb_voltage:.1f} kV")
        r3.metric("Prospective fault current", f"{fault_ka:.2f} kA")
        checks = [
            ("CT primary rating >= max load current", ct_primary >= max_load),
            ("CB continuous current >= max load current", cb_current >= max_load),
            ("CB breaking rating >= prospective fault current", cb_breaking >= fault_ka),
            ("CB short-time withstand >= fault current", cb_withstand >= fault_ka),
            ("CB withstand duration >= design duration", cb_duration >= design_duration),
            ("CB nominal voltage entry >= system nominal voltage", cb_voltage >= system_voltage),
        ]
        for label, ok in checks:
            (st.success if ok else st.error)(("Preliminary pass: " if ok else "Check required: ") + label)
        st.markdown("#### Items not assessed")
        st.write("- Maximum system voltage and insulation level")
        st.write("- CT protection class, burden, saturation and transient performance")
        st.write("- Relay functions, pickup, time dial, curves and coordination")
        st.write("- Earth-fault method, peak making current and actual breaker opening time")
        st.write("- Manufacturer-specific ratings and applicable project standards")
        st.caption("A preliminary pass is not design approval or permission to apply settings.")

elif page == "Engineering Notes":
    st.subheader("Engineering Notes & Review Checklist")
    st.write("Use this checklist before treating a calculation as a design deliverable.")
    items = [
        "Confirm source data and revision",
        "Confirm system voltage and earthing arrangement",
        "Confirm load and operating scenarios",
        "Use validated short-circuit study results",
        "Verify manufacturer data sheets and ratings",
        "Check applicable IEC/IEEE and project standards",
        "Have results independently reviewed by an authorized engineer",
    ]
    for item in items:
        st.checkbox(item, key="review_" + item)
    st.text_area("Assumptions / review comments", placeholder="Record assumptions, open points, and required follow-up...")
    st.caption("Notes are held in the current browser session only; they are not a secure project record.")

st.divider()
st.caption(
    "Power Designer Toolkit · Prototype only · Check engineering assumptions and applicable standards."
)
