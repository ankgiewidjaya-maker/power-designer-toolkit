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
    st.subheader("Cable Voltage Drop Calculator")
    st.caption(
        "Preliminary estimate. Verify cable datasheets, installation "
        "conditions, operating temperature, and applicable standards."
    )

    system = st.radio(
        "System type",
        ["3-phase AC", "1-phase AC", "DC"],
        horizontal=True,
        key="cvd_system",
    )

    method = st.selectbox(
        "Calculation method",
        ["Datasheet R and X", "Cable cross-sectional area"],
        key="cvd_method",
    )

    st.markdown("#### System parameters")

    c1, c2 = st.columns(2)

    with c1:
        default_voltage = {
            "3-phase AC": 400.0,
            "1-phase AC": 230.0,
            "DC": 24.0,
        }

        voltage = st.number_input(
            "System voltage (V)",
            min_value=0.1,
            value=default_voltage[system],
            step=1.0,
            key=f"cvd_voltage_{system}",
        )

        current = st.number_input(
            "Load current (A)",
            min_value=0.0,
            value=40.0,
            step=5.0,
            key="cvd_current",
        )

    with c2:
        length = st.number_input(
            "One-way cable length (m)",
            min_value=0.1,
            value=100.0,
            step=10.0,
            key="cvd_length",
        )

        if system != "DC":
            pf = st.number_input(
                "Power factor (cos φ)",
                min_value=0.0,
                max_value=1.0,
                value=0.90,
                step=0.01,
                key="cvd_pf",
            )
        else:
            pf = 1.0
            st.text_input(
                "Power factor",
                value="Not applicable for DC",
                disabled=True,
                key="cvd_pf_dc",
            )

    st.markdown("#### Cable parameters")

    material = "Datasheet"
    area = None
    temperature = None
    r20 = None

    if method == "Datasheet R and X":
        st.caption(
            "Enter R and X from the cable datasheet in ohm/km. "
            "Enter resistance at the intended operating temperature "
            "where available. Do not apply temperature correction twice."
        )

        c1, c2 = st.columns(2)

        with c1:
            resistance = st.number_input(
                "Conductor resistance R (ohm/km)",
                min_value=0.000001,
                value=0.5,
                step=0.05,
                format="%.5f",
                key="cvd_r_datasheet",
            )

        with c2:
            if system != "DC":
                reactance = st.number_input(
                    "Cable reactance X (ohm/km)",
                    min_value=0.0,
                    value=0.08,
                    step=0.01,
                    format="%.5f",
                    key="cvd_x_datasheet",
                )
            else:
                reactance = 0.0
                st.text_input(
                    "Cable reactance",
                    value="Not used for this DC calculation",
                    disabled=True,
                    key="cvd_x_dc",
                )

    else:
        c1, c2 = st.columns(2)

        with c1:
            material = st.selectbox(
                "Conductor material",
                ["Copper", "Aluminium"],
                key="cvd_material",
            )

            area = st.selectbox(
                "Conductor cross-sectional area (mm²)",
                [
                    1.5, 2.5, 4.0, 6.0, 10.0, 16.0,
                    25.0, 35.0, 50.0, 70.0, 95.0,
                    120.0, 150.0, 185.0, 240.0,
                    300.0, 400.0, 500.0, 630.0,
                ],
                index=3,
                key="cvd_area",
            )

        with c2:
            temperature = st.number_input(
                "Conductor temperature (°C)",
                min_value=0.0,
                max_value=200.0,
                value=70.0,
                step=5.0,
                key="cvd_temperature",
            )

            if system != "DC":
                reactance = st.number_input(
                    "Cable reactance X (ohm/km)",
                    min_value=0.0,
                    value=0.08,
                    step=0.01,
                    format="%.5f",
                    key="cvd_x_area",
                )
            else:
                reactance = 0.0
                st.text_input(
                    "Cable reactance",
                    value="Not used for this DC calculation",
                    disabled=True,
                    key="cvd_x_area_dc",
                )

        # Approximate conductor resistivity at 20°C.
        if material == "Copper":
            rho20 = 0.017241
            alpha = 0.00393
        else:
            rho20 = 0.028264
            alpha = 0.00403

        # Resistance at 20°C and corrected operating temperature.
        r20 = rho20 * 1000.0 / area
        resistance = r20 * (
            1.0 + alpha * (temperature - 20.0)
        )

        st.info(
            f"Estimated R at 20°C: {r20:.5f} ohm/km\n\n"
            f"Estimated R at {temperature:.1f}°C: "
            f"{resistance:.5f} ohm/km"
        )

        st.caption(
            "This area-based method estimates bulk conductor resistance. "
            "It does not replace manufacturer resistance data."
        )

    st.markdown("#### Acceptance criteria")

    c1, c2 = st.columns(2)

    with c1:
        max_drop = st.number_input(
            "Maximum voltage drop (%)",
            min_value=0.1,
            max_value=100.0,
            value=5.0,
            step=0.5,
            key="cvd_max_drop",
        )

    with c2:
        min_load_voltage = st.number_input(
            "Minimum load voltage (V)",
            min_value=0.0,
            value=0.0,
            step=1.0,
            key="cvd_min_load_voltage",
        )

    if st.button(
        "Calculate voltage drop",
        type="primary",
        key="cvd_calculate",
    ):
        if system != "DC" and pf <= 0:
            st.error(
                "For this simplified AC model, power factor must be "
                "greater than zero. Verify the load characteristics."
            )

        else:
            length_km = length / 1000.0
            sin_phi = math.sqrt(max(0.0, 1.0 - pf**2))

            # Resistance of one conductor over one-way length.
            r_one_way = resistance * length_km

            # Resistive loop for a two-wire circuit.
            loop_resistance = 2.0 * r_one_way

            if system == "3-phase AC":
                # Balanced three-phase, line-to-line voltage.
                drop = (
                    math.sqrt(3.0)
                    * current
                    * length_km
                    * (
                        resistance * pf
                        + reactance * sin_phi
                    )
                )

                cable_loss = (
                    3.0 * current**2 * r_one_way
                )

            elif system == "1-phase AC":
                # Single-phase, two-wire circuit.
                drop = (
                    2.0
                    * current
                    * length_km
                    * (
                        resistance * pf
                        + reactance * sin_phi
                    )
                )

                cable_loss = (
                    2.0 * current**2 * r_one_way
                )

            else:
                # DC two-wire circuit, outgoing and return conductors.
                drop = current * loop_resistance
                cable_loss = current**2 * loop_resistance

            drop_pct = drop / voltage * 100.0
            end_voltage = voltage - drop

            percent_ok = drop_pct <= max_drop
            voltage_ok = end_voltage >= min_load_voltage
            positive_voltage = end_voltage > 0.0
            passed = (
                percent_ok and voltage_ok and positive_voltage
            )

            st.markdown("#### Calculation results")

            c1, c2, c3 = st.columns(3)

            c1.metric("Voltage drop", f"{drop:.3f} V")
            c2.metric("Voltage drop (%)", f"{drop_pct:.2f}%")
            c3.metric("Estimated load voltage", f"{end_voltage:.3f} V")

            c4, c5 = st.columns(2)

            c4.metric(
                "Two-wire loop resistance",
                f"{loop_resistance:.5f} ohm",
            )
            c5.metric(
                "Cable resistive power loss",
                f"{cable_loss:.2f} W",
            )

            st.markdown("#### Acceptance assessment")

            if passed:
                st.success(
                    "PASS: The result meets both entered criteria "
                    "and the estimated load voltage is positive."
                )
            else:
                st.error(
                    "CHECK REQUIRED: One or more entered criteria "
                    "are not satisfied."
                )

            if not percent_ok:
                st.warning(
                    f"Voltage drop of {drop_pct:.2f}% exceeds "
                    f"the selected limit of {max_drop:.2f}%."
                )

            if not voltage_ok:
                st.warning(
                    f"Estimated load voltage is below the selected "
                    f"minimum of {min_load_voltage:.3f} V."
                )

            if not positive_voltage:
                st.warning(
                    "The calculated load voltage is non-positive. "
                    "The assumed constant-current model is not a valid "
                    "operating solution in this condition."
                )

            st.markdown("#### Calculation summary")

            st.write(f"**System:** {system}")
            st.write(f"**Method:** {method}")
            st.write(f"**Resistance used:** {resistance:.5f} ohm/km")
            st.write(f"**Reactance used:** {reactance:.5f} ohm/km")

            st.caption(
                "AC results use a simplified impedance-drop formula "
                "for a balanced three-phase or single-phase circuit, "
                "assuming lagging power factor. DC results assume "
                "steady current through two equal-length conductors. "
                "Actual results may differ due to cable arrangement, "
                "connections, source impedance, and load characteristics."
            )

            st.warning(
                "This module does not verify ampacity, installation "
                "derating, short-circuit withstand, protective-device "
                "coordination, motor starting, or compliance with "
                "project standards. The 5% value is only a user-selected "
                "screening criterion, not a universal limit."
            )

            # CSV report
            export_rows = [
                ("System", system),
                ("Calculation method", method),
                ("System voltage (V)", voltage),
                ("Load current (A)", current),
                ("One-way cable length (m)", length),
                ("Power factor", pf if system != "DC" else "N/A"),
                ("Conductor material", material),
                (
                    "Cable area (mm²)",
                    area if area is not None else "N/A",
                ),
                (
                    "Conductor temperature (°C)",
                    temperature if temperature is not None else "N/A",
                ),
                ("Resistance R (ohm/km)", round(resistance, 6)),
                ("Reactance X (ohm/km)", round(reactance, 6)),
                ("Loop resistance (ohm)", round(loop_resistance, 6)),
                ("Voltage drop (V)", round(drop, 4)),
                ("Voltage drop (%)", round(drop_pct, 4)),
                ("Estimated load voltage (V)", round(end_voltage, 4)),
                ("Cable power loss (W)", round(cable_loss, 4)),
                ("Maximum voltage drop (%)", max_drop),
                ("Minimum load voltage (V)", min_load_voltage),
                ("Assessment", "PASS" if passed else "CHECK REQUIRED"),
            ]

            st.download_button(
                "Export calculation report (CSV)",
                result_csv(export_rows),
                file_name="cable_voltage_drop_report.csv",
                mime="text/csv",
                key="cvd_export",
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
