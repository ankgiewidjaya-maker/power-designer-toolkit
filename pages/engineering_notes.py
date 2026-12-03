import streamlit as st

def render():
 from utils.user_guide import show_guide
 show_guide("Engineering Notes & Review", "Record design assumptions and use a checklist before a calculation is considered for engineering review.", ["Enter a project/reference identifier and select the system.", "Write assumptions, source document/revision, and unresolved items.", "Review each checklist item against the actual design package.", "Save the note to the current session and export the CSV record if required."], [("Project/reference", "Use a non-sensitive project code or document reference."), ("System", "Identify AC MV/LV, 750 VDC, 1500 VDC, or other applicable system."), ("Assumptions / notes", "Record source, revision, calculation basis, exclusions, and follow-up actions."), ("Review checklist", "Tick an item only after the relevant drawing, study, datasheet, or standard has been checked.")], result="Notes are temporary session records and can be exported as CSV. They are not a controlled document-management system.", cautions=["Do not store passwords, personal data, or confidential information in a public deployment.", "A checked item is a user declaration, not automatic verification by the software."])
 st.title('Engineering Notes & Review Checklist')
 st.caption('Session-only notes. Do not enter confidential project information on a public deployment.')
 project=st.text_input('Project / calculation reference',placeholder='Project, document number and revision')
 system=st.selectbox('System',['LV AC','MV AC','750 VDC Third Rail','1500 VDC Catenary','Other'])
 notes=st.text_area('Assumptions, open points and review comments',height=180)
 checks=['Confirm source document number, revision and approval status','Confirm system voltage, earthing and operating configuration','Confirm normal, contingency and N-1 load cases','Use approved short-circuit study values','Confirm CT/VT ratio, class, burden and polarity','Confirm relay make/model, firmware and curve definition','Verify breaker trip/clearing time and interrupting rating','Check coordination/selectivity across operating scenarios','Review applicable IEC/IEEE/PUIL/project requirements','Obtain independent authorized engineering review']
 st.subheader('Design review checklist')
 for x in checks: st.checkbox(x,key='review_'+x)
 if st.button('Save note to current session'):
  st.session_state.setdefault('engineering_notes',[]).append({'Project':project,'System':system,'Notes':notes})
  st.success('Note saved in this browser session only.')
 if st.session_state.get('engineering_notes'):
  st.dataframe(st.session_state['engineering_notes'],use_container_width=True)
  import pandas as pd
  st.download_button('Export notes CSV',pd.DataFrame(st.session_state['engineering_notes']).to_csv(index=False).encode(),'engineering_notes.csv','text/csv')
