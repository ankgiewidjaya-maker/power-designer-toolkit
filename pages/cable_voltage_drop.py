import streamlit as st
from calculations.voltage_drop import calculate_voltage_drop, conductor_resistance
from utils.export import rows_to_csv
from utils.history import add_history

def render():
    from utils.user_guide import show_guide
    show_guide("Cable Voltage Drop", "Estimate steady-state voltage drop for a 3-phase AC, 1-phase AC, or DC cable run.", ["Select the electrical system type.", "Choose Datasheet R and X or the approximate cable-area method.", "Enter system voltage, load current, and one-way cable length.", "Enter power factor for AC systems.", "Enter cable resistance/reactance or conductor material, area, and temperature.", "Set the screening voltage-drop limit and minimum load voltage.", "Calculate, review the PASS/CHECK message, and export the report."], [("System voltage", "Use line-to-line voltage for 3-phase AC, circuit voltage for 1-phase AC, or DC bus voltage."), ("Load current", "Use expected operating current for the circuit being checked."), ("One-way cable length", "Enter route length in one direction; the calculation accounts for the return path as appropriate."), ("Power factor", "AC only; use load power factor. DC does not use power factor."), ("R and X", "Enter conductor resistance and cable reactance in ohm/km from the cable datasheet."), ("Area/material/temperature", "Alternative approximate resistance estimate; manufacturer data is preferred."), ("Maximum voltage drop", "User-selected screening criterion, not a universal acceptance limit.")], formula=r"\Delta V_{3\phi}=\sqrt{3}IL(R\cos\varphi+X\sin\varphi)\quad \Delta V_{DC}=2ILR", result="Review voltage drop in V and %, estimated load-end voltage, and cable resistive loss.", cautions=["This is not a complete cable sizing check.", "Separately verify ampacity, installation derating, short-circuit withstand, protection, and starting conditions.", "Do not apply temperature correction twice when using datasheet resistance."], example="Training only: 400 V three-phase, 40 A, 100 m one-way length and datasheet R/X. Replace with project data.")
    st.subheader("Cable Voltage Drop Calculator")
    st.caption("Preliminary estimate. Verify cable datasheets, installation conditions, operating temperature and applicable standards.")
    system = st.radio("System type", ["3-phase AC", "1-phase AC", "DC"], horizontal=True)
    method = st.selectbox("Calculation method", ["Datasheet R and X", "Cable cross-sectional area"])
    default_voltage = {"3-phase AC": 400.0, "1-phase AC": 230.0, "DC": 24.0}
    c1, c2 = st.columns(2)
    voltage = c1.number_input("System voltage (V)", min_value=0.1, value=default_voltage[system], step=1.0)
    current = c1.number_input("Load current (A)", min_value=0.0, value=40.0, step=5.0)
    length = c2.number_input("One-way cable length (m)", min_value=0.1, value=100.0, step=10.0)
    pf = c2.number_input("Power factor (cos φ)", min_value=0.01, max_value=1.0, value=0.90, step=0.01) if system != "DC" else 1.0

    area = temperature = None
    material = "Datasheet"
    if method == "Datasheet R and X":
        c1, c2 = st.columns(2)
        resistance = c1.number_input("Conductor resistance R (ohm/km)", min_value=0.000001, value=0.5, step=0.05, format="%.5f")
        reactance = c2.number_input("Cable reactance X (ohm/km)", min_value=0.0, value=0.08, step=0.01, format="%.5f") if system != "DC" else 0.0
        st.caption("Use resistance at intended operating temperature where available. Avoid applying temperature correction twice.")
    else:
        c1, c2 = st.columns(2)
        material = c1.selectbox("Conductor material", ["Copper", "Aluminium"])
        area = c1.selectbox("Conductor cross-sectional area (mm²)", [1.5,2.5,4.0,6.0,10.0,16.0,25.0,35.0,50.0,70.0,95.0,120.0,150.0,185.0,240.0,300.0,400.0,500.0,630.0], index=3)
        temperature = c2.number_input("Conductor temperature (°C)", min_value=0.0, max_value=200.0, value=70.0, step=5.0)
        reactance = c2.number_input("Cable reactance X (ohm/km)", min_value=0.0, value=0.08, step=0.01, format="%.5f") if system != "DC" else 0.0
        r20, resistance = conductor_resistance(material, area, temperature)
        st.info(f"Estimated R at 20°C: {r20:.5f} ohm/km · Estimated R at {temperature:.1f}°C: {resistance:.5f} ohm/km")

    c1, c2 = st.columns(2)
    max_drop = c1.number_input("Maximum voltage drop (%)", min_value=0.1, max_value=100.0, value=5.0, step=0.5)
    min_load_voltage = c2.number_input("Minimum load voltage (V)", min_value=0.0, value=0.0, step=1.0)

    if st.button("Calculate voltage drop", type="primary"):
        result = calculate_voltage_drop(system, voltage, current, length, resistance, reactance, pf)
        drop_pct = result["voltage_drop_percent"]
        passed = drop_pct <= max_drop and result["load_voltage_v"] >= min_load_voltage and result["load_voltage_v"] > 0
        a,b,c = st.columns(3)
        a.metric("Voltage drop", f'{result["voltage_drop_v"]:.3f} V')
        b.metric("Voltage drop (%)", f'{drop_pct:.2f}%')
        c.metric("Estimated load voltage", f'{result["load_voltage_v"]:.3f} V')
        d,e = st.columns(2)
        d.metric("Two-wire loop resistance", f'{result["loop_resistance_ohm"]:.5f} ohm')
        e.metric("Cable resistive power loss", f'{result["cable_loss_w"]:.2f} W')
        if passed:
            st.success("PASS: Meets the entered screening criteria. This is not a complete cable design approval.")
        else:
            st.warning("CHECK REQUIRED: One or more entered screening criteria are not satisfied.")
        add_history("Cable Voltage Drop", f"{system}, {length:g} m, {current:g} A", result)
        rows = [("System",system),("Method",method),("Voltage (V)",voltage),("Current (A)",current),("One-way length (m)",length),("Power factor",pf if system!="DC" else "N/A"),("Conductor",material),("Area (mm²)",area if area else "N/A"),("Temperature (°C)",temperature if temperature is not None else "N/A"),("Resistance R (ohm/km)",resistance),("Reactance X (ohm/km)",reactance),("Voltage drop (V)",result["voltage_drop_v"]),("Voltage drop (%)",drop_pct),("Load voltage (V)",result["load_voltage_v"]),("Cable loss (W)",result["cable_loss_w"]),("Maximum drop (%)",max_drop),("Minimum load voltage (V)",min_load_voltage),("Assessment","PASS" if passed else "CHECK REQUIRED")]
        st.download_button("Export calculation report (CSV)", rows_to_csv(rows), "cable_voltage_drop_report.csv", "text/csv")
        st.warning("This module does not verify ampacity, installation derating, short-circuit withstand, protective-device coordination, motor starting or project-specific compliance.")
