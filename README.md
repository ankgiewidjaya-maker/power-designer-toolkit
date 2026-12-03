# Power Designer Toolkit v0.3.0

A Streamlit engineering utility for preliminary electrical and railway power design calculations.

## Modules
- Dashboard
- Electrical Calculator
- Cable Voltage Drop
- AC Protection Assistant: 50/51, 50N/51N, CT conversion, transformer rated-current reference, 27/59 checks
- DC Traction Protection: 750 VDC Third Rail project reference and configurable 1500 VDC Catenary worksheet
- TCC & Coordination: IEC inverse curves, definite-time stages, and user-entered DC manufacturer points
- Engineering Notes and review checklist

## In-app user guidance
Each module includes a contextual **How to Use** expander with a step-by-step workflow, input-field explanations, calculation basis where applicable, result interpretation, examples, and engineering cautions. Open it at the top of the selected module before entering data. The Dashboard also includes a Getting Started guide.

## Run locally
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Project reference included
`P1B1-WNL-FIR-SYS-000-00022 – POWER SUPPLY SYSTEM FINAL DESIGN (PROTECTION RELAY SETTING), Rev.01A, 07/07/2026`.
The AC presets reproduce Tables 2.20–2.24 (Sheets 20–21). The 750 VDC presets reproduce Tables 2.25–2.30 (Sheets 23–24). These are source-document proposals, not an independent approval or validation.

## Engineering limitations
- AC IEC inverse curves use generic IEC constants; relay manufacturer tolerances, curve implementation, pickup steps and output logic are not modeled.
- CT ratios are user-entered. The cited transformer-setting tables state primary pickup currents but do not define CT ratios for each listed transformer circuit.
- Fault levels must be entered from an approved short-circuit study; the app does not infer them.
- The 1500 VDC Catenary worksheet is configurable only. No 1500 VDC setting schedule was provided as source data.
- DC protection is not modeled as generic AC IEC inverse-time behavior. HSCB/dI/dt algorithms, current direction, regenerative braking and manufacturer logic require equipment-specific data and validation.
- TCC is a visualization aid, not a complete coordination/selectivity study. It does not automatically include relay tolerances, breaker clearing time, CT saturation or grading margin.
- 27/59 checks are arithmetic threshold checks only. Validate the applicable system operating voltage range and project requirements.
- Data and notes are stored in Streamlit session state only. They are not persistent or suitable for confidential project records.

## Tests
Run `pytest -q` from the project root.

## Safety / approval
For preliminary engineering use only. Never treat outputs as approved settings, commissioning instructions or construction deliverables without approved studies, manufacturer documentation, applicable standards and authorized independent review.
