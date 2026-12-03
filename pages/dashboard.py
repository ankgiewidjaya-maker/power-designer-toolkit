import streamlit as st

def render():
 from utils.user_guide import show_guide
 show_guide('Getting Started', 'Use this dashboard to choose an engineering module and understand the expected workflow.', ['Select a module from the left navigation.', 'Open the How to Use panel at the top of that module before entering data.', 'Collect source data from approved drawings, equipment nameplates, datasheets and validated studies.', 'Enter values with the units shown in the form.', 'Run the calculation and review all warnings and assumptions.', 'Export a CSV record when needed; session data is temporary.'], [('Source data', 'Use current approved documents and record document number/revision.'), ('Units', 'Check every input unit before calculation; primary and secondary values are not interchangeable.'), ('Assumptions', 'Clearly distinguish measured/project data from estimates or training examples.')], result='Each module provides input descriptions, a workflow, calculation basis where applicable, and engineering cautions.', cautions=['A successful calculation does not mean the design is approved.', 'Do not enter confidential project information into a public deployment.', 'Have protection settings independently reviewed by an authorized engineer.'])
 st.title('Dashboard')
 st.caption('Professional engineering utilities for railway power and substation design')
 a,b,c=st.columns(3); a.metric('Modules','6'); b.metric('Systems','AC · 750 VDC · 1500 VDC'); c.metric('Storage','Session only')
 st.subheader('Toolkit modules')
 items=[('Electrical Calculator','Three-phase current, apparent power and power factor.'),('Cable Voltage Drop','AC/DC voltage-drop calculation using cable R/X or resistance.'),('AC Protection','50/51, 50N/51N, CT conversion and AC voltage protection.'),('DC Traction Protection','750 VDC Third Rail and configurable 1500 VDC Catenary worksheet.'),('TCC & Coordination','IEC inverse curves, definite-time stages and manufacturer-entered DC points.'),('Engineering Notes','Assumptions, review checklist and engineering caveats.')]
 for x,y in items: st.markdown(f'**{x}** — {y}')
 st.warning('All outputs are preliminary engineering aids. Do not use as approved relay settings or construction/commissioning instructions without validated studies, manufacturer documentation and authorized engineering review.')
