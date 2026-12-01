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
        st.write("Calculate preliminary 50/51 and 50N/51N overcurrent settings and IEC curve operating times.")
        st.markdown("**Engineering Notes**")
        st.write("Record assumptions and identify items that require engineering review.")
    st.warning(
        "Relay calculations are preliminary only. Protection coordination, final settings, "
        "and equipment approval still require engineering validation."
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
    st.subheader("Relay Protection Setting Assistant")
    st.caption(
        "Generic preliminary calculator for AC overcurrent protection. "
        "Suitable for reviewing candidate settings across relay brands, "
        "provided the selected relay supports the chosen functions and curve."
    )
    st.warning(
        "This tool does not automatically determine approved relay settings or prove selectivity. "
        "Use validated short-circuit results, the exact relay manual, CT data, "
        "and an approved protection-coordination study before applying settings."
    )

    st.markdown("#### 1. Relay and system information")
    c1, c2, c3 = st.columns(3)
    with c1:
        relay_brand = st.selectbox(
            "Relay manufacturer / profile",
            ["Generic (brand-independent)", "ABB", "Schneider Electric", "Siemens", "SEL", "Other"],
            key="prot_brand",
        )
        relay_model = st.text_input(
            "Relay model (optional)",
            placeholder="e.g. REX610, Sepam, Easergy, SIPROTEC",
            key="prot_model",
        )
    with c2:
        system_voltage = st.number_input(
            "System nominal voltage (kV)",
            min_value=0.1,
            value=20.0,
            step=1.0,
            key="prot_voltage",
        )
        max_load = st.number_input(
            "Maximum phase load current (A primary)",
            min_value=0.1,
            value=200.0,
            step=10.0,
            key="prot_max_load",
        )
    with c3:
        ct_primary = st.number_input(
            "Phase CT primary rating (A)",
            min_value=1.0,
            value=400.0,
            step=25.0,
            key="prot_ct_primary",
        )
        ct_secondary = st.selectbox(
            "Phase CT secondary rating (A)",
            [1, 5],
            index=1,
            key="prot_ct_secondary",
        )

    st.markdown("#### 2. Phase overcurrent — 51 / 50")
    st.caption(
        "Enter a candidate 51 pickup as a multiple of maximum load. "
        "This is only a screening value; verify overload allowance, minimum fault current, "
        "CT performance, relay limits, and coordination."
    )
    p1, p2, p3 = st.columns(3)
    with p1:
        phase_pickup_multiple = st.number_input(
            "51 pickup / maximum load (×)",
            min_value=1.0,
            max_value=5.0,
            value=1.25,
            step=0.05,
            key="prot_phase_mult",
        )
        phase_curve = st.selectbox(
            "51 time-current curve",
            ["IEC Standard Inverse", "IEC Very Inverse", "IEC Extremely Inverse", "IEC Long-Time Inverse"],
            key="prot_phase_curve",
        )
    with p2:
        phase_tms = st.number_input(
            "51 Time Multiplier Setting (TMS)",
            min_value=0.01,
            max_value=10.0,
            value=0.10,
            step=0.01,
            format="%.3f",
            key="prot_phase_tms",
        )
        phase_fault_min_ka = st.number_input(
            "Minimum phase fault current (kA primary)",
            min_value=0.0,
            value=1.0,
            step=0.1,
            key="prot_phase_fault_min",
        )
    with p3:
        phase_fault_max_ka = st.number_input(
            "Maximum phase fault current (kA primary)",
            min_value=0.0,
            value=10.0,
            step=0.5,
            key="prot_phase_fault_max",
        )
        use_50 = st.checkbox(
            "Assess 50 instantaneous element",
            value=True,
            key="prot_use_50",
        )
        instantaneous_pickup_a = st.number_input(
            "50 pickup (A primary)",
            min_value=0.0,
            value=4000.0,
            step=100.0,
            key="prot_50_pickup",
            disabled=not use_50,
        )

    st.markdown("#### 3. Earth-fault overcurrent — 51N / 50N")
    st.caption(
        "Earth-fault current depends on the system earthing method and relay measurement scheme. "
        "Use primary-equivalent values from a validated study. For a CBCT, enter its own ratio below."
    )
    e1, e2, e3 = st.columns(3)
    with e1:
        ef_ct_primary = st.number_input(
            "Earth-fault CT primary rating (A)",
            min_value=1.0,
            value=400.0,
            step=25.0,
            key="prot_ef_ct_primary",
        )
        ef_ct_secondary = st.selectbox(
            "Earth-fault CT secondary rating (A)",
            [1, 5],
            index=1,
            key="prot_ef_ct_secondary",
        )
        ef_pickup_a = st.number_input(
            "51N pickup (A primary equivalent)",
            min_value=0.1,
            value=40.0,
            step=5.0,
            key="prot_ef_pickup",
        )
    with e2:
        ef_curve = st.selectbox(
            "51N time-current curve",
            ["IEC Standard Inverse", "IEC Very Inverse", "IEC Extremely Inverse", "IEC Long-Time Inverse"],
            key="prot_ef_curve",
        )
        ef_tms = st.number_input(
            "51N Time Multiplier Setting (TMS)",
            min_value=0.01,
            max_value=10.0,
            value=0.10,
            step=0.01,
            format="%.3f",
            key="prot_ef_tms",
        )
        ef_fault_min_ka = st.number_input(
            "Minimum earth-fault current (kA primary)",
            min_value=0.0,
            value=0.1,
            step=0.05,
            key="prot_ef_fault_min",
        )
    with e3:
        ef_fault_max_ka = st.number_input(
            "Maximum earth-fault current (kA primary)",
            min_value=0.0,
            value=2.0,
            step=0.1,
            key="prot_ef_fault_max",
        )
        use_50n = st.checkbox(
            "Assess 50N instantaneous element",
            value=False,
            key="prot_use_50n",
        )
        instantaneous_ef_pickup_a = st.number_input(
            "50N pickup (A primary equivalent)",
            min_value=0.0,
            value=200.0,
            step=10.0,
            key="prot_50n_pickup",
            disabled=not use_50n,
        )

    st.markdown("#### 4. Run preliminary calculation")

    def _iec_curve_time(current_primary_a, pickup_primary_a, curve_name, tms_value):
        """Return IEC curve operating time in seconds, or None if not above pickup."""
        if pickup_primary_a <= 0 or current_primary_a <= pickup_primary_a:
            return None
        multiple = current_primary_a / pickup_primary_a
        curve_constants = {
            "IEC Standard Inverse": (0.14, 0.02),
            "IEC Very Inverse": (13.5, 1.0),
            "IEC Extremely Inverse": (80.0, 2.0),
            "IEC Long-Time Inverse": (120.0, 1.0),
        }
        k_value, alpha_value = curve_constants[curve_name]
        denominator = (multiple ** alpha_value) - 1.0
        if denominator <= 0:
            return None
        return tms_value * k_value / denominator

    if st.button("Calculate relay setting checks", type="primary", key="prot_calculate"):
        input_errors = []
        if phase_fault_max_ka < phase_fault_min_ka:
            input_errors.append("Maximum phase fault current must be greater than or equal to minimum phase fault current.")
        if ef_fault_max_ka < ef_fault_min_ka:
            input_errors.append("Maximum earth-fault current must be greater than or equal to minimum earth-fault current.")
        if ef_ct_primary <= 0 or ct_primary <= 0:
            input_errors.append("CT primary ratings must be greater than zero.")

        if input_errors:
            for error in input_errors:
                st.error(error)
        else:
            phase_pickup_a = max_load * phase_pickup_multiple
            phase_pickup_secondary_a = phase_pickup_a * ct_secondary / ct_primary
            ef_pickup_secondary_a = ef_pickup_a * ef_ct_secondary / ef_ct_primary

            st.markdown("### Results — 51 phase overcurrent")
            r1, r2, r3 = st.columns(3)
            r1.metric("Candidate 51 pickup (primary)", f"{phase_pickup_a:.2f} A")
            r2.metric("51 pickup (relay secondary)", f"{phase_pickup_secondary_a:.3f} A")
            r3.metric("Pickup / maximum load", f"{phase_pickup_multiple:.2f} ×")

            phase_fault_min_a = phase_fault_min_ka * 1000.0
            phase_fault_max_a = phase_fault_max_ka * 1000.0
            phase_t_min = _iec_curve_time(phase_fault_min_a, phase_pickup_a, phase_curve, phase_tms)
            phase_t_max = _iec_curve_time(phase_fault_max_a, phase_pickup_a, phase_curve, phase_tms)

            phase_checks = [
                ("Minimum phase fault current exceeds 51 pickup", phase_fault_min_a > phase_pickup_a),
                ("Maximum phase fault current exceeds 51 pickup", phase_fault_max_a > phase_pickup_a),
                ("Phase CT primary rating is at least maximum load", ct_primary >= max_load),
            ]
            for label, ok in phase_checks:
                (st.success if ok else st.warning)(
                    ("Preliminary pass: " if ok else "Check required: ") + label
                )

            st.write(f"**Selected curve:** {phase_curve} · **TMS:** {phase_tms:.3f}")
            if phase_t_min is not None:
                st.write(f"Estimated 51 operating time at minimum phase fault: **{phase_t_min:.3f} s**")
            else:
                st.write("At the entered minimum phase fault current, the 51 pickup is not exceeded; no inverse-curve operating time is calculated.")
            if phase_t_max is not None:
                st.write(f"Estimated 51 operating time at maximum phase fault: **{phase_t_max:.3f} s**")
            else:
                st.write("At the entered maximum phase fault current, the 51 pickup is not exceeded; no inverse-curve operating time is calculated.")

            if use_50:
                st.markdown("#### 50 instantaneous element")
                st.write(f"Candidate instantaneous pickup: **{instantaneous_pickup_a:.1f} A primary**")
                if phase_fault_max_a > instantaneous_pickup_a:
                    st.success("Maximum entered phase fault current is above the entered 50 pickup.")
                else:
                    st.warning("Maximum entered phase fault current does not exceed the entered 50 pickup.")
                st.caption("This comparison does not prove selectivity or establish a safe instantaneous setting.")

            st.markdown("### Results — 51N earth-fault overcurrent")
            er1, er2, er3 = st.columns(3)
            er1.metric("Entered 51N pickup (primary)", f"{ef_pickup_a:.2f} A")
            er2.metric("51N pickup (relay secondary)", f"{ef_pickup_secondary_a:.3f} A")
            er3.metric("Earth-fault CT ratio", f"{ef_ct_primary:g}/{ef_ct_secondary:g} A")

            ef_fault_min_a = ef_fault_min_ka * 1000.0
            ef_fault_max_a = ef_fault_max_ka * 1000.0
            ef_t_min = _iec_curve_time(ef_fault_min_a, ef_pickup_a, ef_curve, ef_tms)
            ef_t_max = _iec_curve_time(ef_fault_max_a, ef_pickup_a, ef_curve, ef_tms)

            ef_checks = [
                ("Minimum earth-fault current exceeds 51N pickup", ef_fault_min_a > ef_pickup_a),
                ("Maximum earth-fault current exceeds 51N pickup", ef_fault_max_a > ef_pickup_a),
            ]
            for label, ok in ef_checks:
                (st.success if ok else st.warning)(
                    ("Preliminary pass: " if ok else "Check required: ") + label
                )

            st.write(f"**Selected curve:** {ef_curve} · **TMS:** {ef_tms:.3f}")
            if ef_t_min is not None:
                st.write(f"Estimated 51N operating time at minimum earth fault: **{ef_t_min:.3f} s**")
            else:
                st.write("At the entered minimum earth-fault current, the 51N pickup is not exceeded; no inverse-curve operating time is calculated.")
            if ef_t_max is not None:
                st.write(f"Estimated 51N operating time at maximum earth fault: **{ef_t_max:.3f} s**")
            else:
                st.write("At the entered maximum earth-fault current, the 51N pickup is not exceeded; no inverse-curve operating time is calculated.")

            if use_50n:
                st.markdown("#### 50N instantaneous earth-fault element")
                st.write(f"Candidate instantaneous pickup: **{instantaneous_ef_pickup_a:.1f} A primary equivalent**")
                if ef_fault_max_a > instantaneous_ef_pickup_a:
                    st.success("Maximum entered earth-fault current is above the entered 50N pickup.")
                else:
                    st.warning("Maximum entered earth-fault current does not exceed the entered 50N pickup.")
                st.caption("Verify the relay's residual/CBCT measurement method and instantaneous-element availability.")

            st.markdown("### Engineering review notes")
            st.write("- Confirm the selected IEC curve and constants are supported by the exact relay model and firmware.")
            st.write("- Confirm CT ratio, accuracy/protection class, burden, saturation, polarity, and wiring.")
            st.write("- Confirm maximum and minimum fault currents from a validated short-circuit study.")
            st.write("- Check load inrush, cold-load pickup, motor starting, grounding method, and relay operating limits.")
            st.write("- Coordination with upstream/downstream devices and breaker clearing time is not assessed by this calculation.")
            st.write("- Confirm all settings against the manufacturer manual and obtain independent engineering approval.")

            report_rows = [
                ("Relay manufacturer/profile", relay_brand),
                ("Relay model", relay_model or "Not entered"),
                ("System nominal voltage (kV)", system_voltage),
                ("Maximum phase load current (A)", max_load),
                ("Phase CT ratio", f"{ct_primary:g}/{ct_secondary:g} A"),
                ("51 candidate pickup multiple", phase_pickup_multiple),
                ("51 pickup primary (A)", round(phase_pickup_a, 4)),
                ("51 pickup secondary (A)", round(phase_pickup_secondary_a, 4)),
                ("51 curve", phase_curve),
                ("51 TMS", phase_tms),
                ("Minimum phase fault current (kA)", phase_fault_min_ka),
                ("Maximum phase fault current (kA)", phase_fault_max_ka),
                ("51 time at minimum phase fault (s)", round(phase_t_min, 5) if phase_t_min is not None else "Pickup not exceeded"),
                ("51 time at maximum phase fault (s)", round(phase_t_max, 5) if phase_t_max is not None else "Pickup not exceeded"),
                ("50 enabled", use_50),
                ("50 pickup primary (A)", instantaneous_pickup_a if use_50 else "Disabled"),
                ("Earth-fault CT ratio", f"{ef_ct_primary:g}/{ef_ct_secondary:g} A"),
                ("51N pickup primary equivalent (A)", ef_pickup_a),
                ("51N pickup secondary (A)", round(ef_pickup_secondary_a, 4)),
                ("51N curve", ef_curve),
                ("51N TMS", ef_tms),
                ("Minimum earth-fault current (kA)", ef_fault_min_ka),
                ("Maximum earth-fault current (kA)", ef_fault_max_ka),
                ("51N time at minimum earth fault (s)", round(ef_t_min, 5) if ef_t_min is not None else "Pickup not exceeded"),
                ("51N time at maximum earth fault (s)", round(ef_t_max, 5) if ef_t_max is not None else "Pickup not exceeded"),
                ("50N enabled", use_50n),
                ("50N pickup primary equivalent (A)", instantaneous_ef_pickup_a if use_50n else "Disabled"),
                ("Assessment status", "Preliminary calculation only — engineering review required"),
            ]
            st.download_button(
                "Export relay setting report (CSV)",
                result_csv(report_rows),
                file_name="relay_protection_setting_report.csv",
                mime="text/csv",
                key="prot_export",
            )
            st.info(
                "Generic calculation only. Relay-specific scaling, supported curve definitions, "
                "pickup steps, tolerances, logic, and output mapping may differ by manufacturer/model."
            )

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
