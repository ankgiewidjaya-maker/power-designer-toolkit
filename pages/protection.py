import streamlit as st
import pandas as pd
from calculations.protection import three_phase_current_kva, iec_inverse_time, pickup_secondary, IEC_CURVES

PROJECT='P1B1-WNL-FIR-SYS-000-00022 · Rev.01A · 07/07/2026'
PRESETS={
 'Incoming Transformer 630 kVA · 20 kV': {'kva':630,'kv':20,'51':20,'tms':.10,'50':300,'51n':80,'tmsn':.05,'50n':100},
 'Incoming Transformer 3.3 MVA · 20 kV': {'kva':3300,'kv':20,'51':105,'tms':.10,'50':1500,'51n':80,'tmsn':.05,'50n':100},
 'Outgoing Transformer 630 kVA · 380 V': {'kva':630,'kv':.38,'51':1050,'tms':.05,'50':16000,'51n':400,'tmsn':.30,'50n':16000},
 'Custom / Other': {'kva':1000,'kv':20,'51':50,'tms':.1,'50':500,'51n':50,'tmsn':.1,'50n':500},
}

def render():
 from utils.user_guide import show_guide
 show_guide("AC Protection Assistant", "Review candidate AC phase and earth-fault overcurrent settings and voltage thresholds using primary-equivalent values.", ["Select the matching transformer/location preset or Custom / Other.", "Confirm transformer rating and voltage; compare calculated rated current with the load study.", "Enter actual maximum load current.", "Enter phase CT primary/secondary ratings from the approved SLD and CT nameplate.", "Enter 51/50 phase settings and curve/TMS from the study or as a candidate for review.", "Enter minimum and maximum phase fault currents from the approved short-circuit study.", "Enter earth-fault pickup, CT data, curve/TMS, and earth-fault study currents.", "Enter 27/59 thresholds and delays, then calculate and export the assessment."], [("Transformer rating / voltage", "Equipment nameplate data; determines the three-phase rated-current reference."), ("Maximum load current", "Maximum operating current for the relevant scenario; do not substitute rated current unless justified."), ("CT primary / secondary", "Actual CT ratio at this protection location. Relay-secondary current is a ratio conversion."), ("51 pickup", "Primary-equivalent pickup current in A; verify it is above expected load but sensitive to minimum fault."), ("TMS / IEC curve", "Use the exact curve family and multiplier supported by relay model and firmware."), ("50 pickup", "Primary-equivalent high-set/instantaneous threshold; assess selectivity and fault reach."), ("51N / 50N", "Earth/residual protection inputs; measurement method and earthing arrangement must match the design."), ("Fault currents", "Minimum and maximum primary fault currents from validated short-circuit calculations."), ("27 / 59", "Voltage thresholds and time delays; verify relay voltage input scaling and project requirements.")], formula=r"I_n=\frac{S}{\sqrt{3}V_{LL}}\qquad I_{sec}=I_{pri}\times\frac{CT_{sec}}{CT_{pri}}", result="Compare pickup against rated/maximum load, relay-secondary equivalent, and estimated inverse-curve times at entered fault currents.", cautions=["Project presets reproduce values from the cited Final Design tables only; they do not provide CT ratio or fault levels.", "Replace placeholder CT values with approved CT data.", "This generic calculation does not prove selectivity, CT performance, breaker duty, directional logic, or relay-specific behavior.", "Do not use results as approved settings without study and authorized review."], example="Incoming transformer 630 kVA / 20 kV preset: 51 = 20 A primary, TMS 0.10 IEC SI; 50 = 300 A; 51N = 80 A, TMS 0.05; 50N = 100 A. Verify location and revision before use.")
 st.title('AC Protection Assistant')
 st.caption('50/51 · 50N/51N · 27/59 · CT conversion · Project reference presets')
 st.info('Project presets reproduce the proposed primary-current settings in Tables 2.20–2.24. CT ratio and fault levels are not specified by those tables and must be entered from approved drawings/studies.')
 preset=st.selectbox('Equipment / project setting',list(PRESETS)); p=PRESETS[preset]
 c1,c2,c3=st.columns(3)
 with c1: kva=st.number_input('Transformer rating (kVA)',min_value=1.,value=float(p['kva']),step=10.)
 with c2: kv=st.number_input('Voltage (kV)',min_value=.001,value=float(p['kv']),format='%.3f')
 with c3: st.metric('Calculated rated current',f'{three_phase_current_kva(kva,kv):,.2f} A')
 st.caption('CT inputs start at 1/1 A only as neutral placeholders. Replace them with the actual CT nameplate / approved SLD ratio before interpreting relay secondary current.')
 st.markdown('#### Phase overcurrent')
 a,b,c,d=st.columns(4)
 with a: pickup=st.number_input('51 pickup (A primary)',min_value=.01,value=float(p['51']))
 with b: tms=st.number_input('51 TMS',min_value=0.,value=float(p['tms']),step=.01,format='%.3f')
 with c: curve=st.selectbox('51 curve',list(IEC_CURVES))
 with d: inst=st.number_input('50 pickup (A primary)',min_value=0.,value=float(p['50']))
 ct1,ct2,ct3=st.columns(3)
 with ct1: ctp=st.number_input('Phase CT primary (A)',min_value=.1,value=1.)
 with ct2: cts=st.selectbox('Phase CT secondary (A)',[1.,5.],index=0)
 with ct3: st.metric('51 relay input',f'{pickup_secondary(pickup,ctp,cts):.3f} A')
 load=st.number_input('Actual maximum load current (A primary)',min_value=0.,value=three_phase_current_kva(kva,kv))
 st.markdown('#### Fault study inputs (enter approved study values)')
 f1,f2=st.columns(2)
 with f1: fmin=st.number_input('Minimum phase fault (A)',min_value=0.,value=0.)
 with f2: fmax=st.number_input('Maximum phase fault (A)',min_value=0.,value=0.)
 st.markdown('#### Earth-fault protection')
 e1,e2,e3,e4=st.columns(4)
 with e1: pickn=st.number_input('51N pickup (A primary)',min_value=.01,value=float(p['51n']))
 with e2: tmsn=st.number_input('51N TMS',min_value=0.,value=float(p['tmsn']),step=.01,format='%.3f')
 with e3: curven=st.selectbox('51N curve',list(IEC_CURVES),key='curve_n')
 with e4: instn=st.number_input('50N pickup (A primary)',min_value=0.,value=float(p['50n']))
 e5,e6=st.columns(2)
 with e5: efmin=st.number_input('Minimum earth fault (A)',min_value=0.,value=0.)
 with e6: efmax=st.number_input('Maximum earth fault (A)',min_value=0.,value=0.)
 x1,x2,x3=st.columns(3)
 with x1: ctep=st.number_input('Earth CT primary (A)',min_value=.1,value=1.)
 with x2: ctes=st.selectbox('Earth CT secondary (A)',[1.,5.],index=0)
 with x3: st.metric('51N relay input',f'{pickup_secondary(pickn,ctep,ctes):.3f} A')
 st.markdown('#### Voltage protection (27 / 59)')
 v1,v2,v3=st.columns(3)
 with v1: uv=st.number_input('27 undervoltage (%)',min_value=1.,max_value=100.,value=80.)
 with v2: uvdelay=st.number_input('27 delay (s)',min_value=0.,value=10.)
 with v3: ov=st.number_input('59 overvoltage (%)',min_value=0.,value=110.)
 if st.button('Calculate AC protection assessment',type='primary'):
  rated=three_phase_current_kva(kva,kv); load_ratio=pickup/rated if rated else 0
  rows=[]
  for label,cur,pk,tm,cv in [('51 at minimum phase fault',fmin,pickup,tms,curve),('51 at maximum phase fault',fmax,pickup,tms,curve),('51N at minimum earth fault',efmin,pickn,tmsn,curven),('51N at maximum earth fault',efmax,pickn,tmsn,curven)]:
   tmv=iec_inverse_time(cur,pk,tm,cv) if cur>0 else None
   rows.append({'Check':label,'Fault current (A)':cur,'Pickup (A)':pk,'Fault/Pickup':round(cur/pk,3) if pk else None,'Operating time (s)':round(tmv,5) if tmv is not None else 'Below pickup / not entered'})
  st.subheader('Assessment results')
  r1,r2,r3=st.columns(3); r1.metric('Transformer rated current',f'{rated:.2f} A'); r2.metric('51 / rated current',f'{load_ratio:.3f} ×'); r3.metric('27 threshold',f'{uv:.1f}% Un')
  if load>0 and pickup<=load: st.error('51 pickup tidak lebih tinggi dari maximum load current. Review setting dan margin operasi.')
  elif load>0: st.success(f'51 pickup / maximum load = {pickup/load:.3f} ×')
  st.dataframe(pd.DataFrame(rows),use_container_width=True,hide_index=True)
  st.write({'50 phase pickup (A primary)':inst,'50N pickup (A primary)':instn,'27 delay (s)':uvdelay,'59 threshold (% Un)':ov,'Phase CT':f'{ctp:g}/{cts:g} A','Earth CT':f'{ctep:g}/{ctes:g} A'})
  report=pd.DataFrame(rows); st.download_button('Download assessment CSV',report.to_csv(index=False).encode(), 'ac_protection_assessment.csv','text/csv')
  st.warning('Preliminary arithmetic only. This tool does not validate relay model behavior, CT saturation/burden, breaker interrupting duty, grading margin, directional logic, or final selectivity. Fault-current values are user inputs, not inferred from the setting document.')
 st.caption(f'Source preset: {PROJECT} · Tables 2.20–2.24, Sheets 20–21.')
