import streamlit as st
import pandas as pd

PRESETS={
 '750 VDC · Incoming from rectifier': {'nom':750,'uv':85,'uvt':15,'ov':900,'ovt':2,'p50':'Inactive','i1':6000,'t1':200,'i2':9000,'t2':3,'i3':6000,'t3':2},
 '750 VDC · Outgoing feeder': {'nom':750,'uv':85,'uvt':10,'ov':900,'ovt':1,'p50':'Active · dI/dt / delta-I','i1':6000,'t1':100,'i2':9000,'t2':10,'i3':6000,'t3':2},
 '1500 VDC · Catenary (user-defined)': {'nom':1500,'uv':85,'uvt':0,'ov':1650,'ovt':0,'p50':'User-defined','i1':0,'t1':0,'i2':0,'t2':0,'i3':0,'t3':0},
 'Custom DC system': {'nom':750,'uv':85,'uvt':0,'ov':900,'ovt':0,'p50':'User-defined','i1':0,'t1':0,'i2':0,'t2':0,'i3':0,'t3':0},
}

def render():
 from utils.user_guide import show_guide
 show_guide("DC Traction Protection", "Create a preliminary worksheet for DC traction supply protection. 750 VDC presets reflect the supplied project setting tables; 1500 VDC is user-defined unless approved project settings are provided.", ["Select 750 VDC incoming, 750 VDC outgoing feeder, 1500 VDC Catenary, or Custom.", "Confirm nominal voltage and protection location.", "Enter 27/59 voltage thresholds and delays from traction voltage study and requirements.", "Enter DC overcurrent current/time stages from the DC protection study and device manual.", "If applicable, enable dI/dt / delta-I assessment and enter device-specific parameters.", "Enter rated current and feeder/system information requested by the worksheet.", "Calculate, inspect warnings, and export the result."], [("Nominal DC voltage", "Nominal voltage at the protection location; not a substitute for the permitted operating-voltage range."), ("27 threshold (% Un) / delay", "Undervoltage threshold and delay; consider traction operation and transient conditions."), ("59 threshold (V) / delay", "Overvoltage threshold and delay; assess regenerative braking and permitted traction voltage."), ("51P Imax stages / times", "Positive-direction DC overcurrent thresholds and delays from approved study/device configuration."), ("51N Imax- / return threshold", "Negative-direction or return-current function as implemented by equipment; verify manufacturer terminology."), ("dI/dt E/F and delta-I", "Use only when HSCB/relay supports the algorithm; follow manufacturer definitions and units."), ("Rated current", "Use rectifier, bus, or feeder continuous rating appropriate to protection location.")], result="Review calculated voltage thresholds, current/time stages, and screening flags. These values are not an automatic HSCB trip model.", cautions=["Do not copy 750 VDC settings into a 1500 VDC system by scaling voltage alone.", "The 1500 VDC worksheet has no approved preset settings in the supplied source documents.", "Confirm HSCB type, trip algorithm, current sensor, polarity, return circuit, short-circuit study, train load flow, and regenerative conditions.", "Do not interpret 51N as earth-fault protection without checking the specific DC device manual."], example="750 VDC presets use values from the supplied setting document. For 1500 VDC, enter settings from the applicable project study and manufacturer documentation.")
 st.title('DC Traction Protection Assistant')
 st.caption('750 VDC Third Rail · 1500 VDC Catenary / OCS · DC protection and voltage checks')
 st.warning('1500 VDC Catenary is a configurable engineering worksheet only. No project-specific 1500 VDC relay settings were supplied, so no preset setting values are represented as approved.')
 mode=st.selectbox('System / protection location',list(PRESETS)); p=PRESETS[mode]
 a,b,c=st.columns(3)
 with a: un=st.number_input('Nominal DC voltage (V)',min_value=1.,value=float(p['nom']))
 with b: uv=st.number_input('27 DC threshold (% Un)',min_value=1.,max_value=100.,value=float(p['uv']))
 with c: uvt=st.number_input('27 DC delay (s)',min_value=0.,value=float(p['uvt']))
 d,e,f=st.columns(3)
 with d: ov=st.number_input('59 DC threshold (V)',min_value=0.,value=float(p['ov']))
 with e: ovt=st.number_input('59 DC delay (s)',min_value=0.,value=float(p['ovt']))
 with f: st.metric('27 DC threshold',f'{un*uv/100:.1f} V')
 st.markdown('#### DC overcurrent stages')
 g,h,i=st.columns(3)
 with g: imax1=st.number_input('51P Imax+ (A)',min_value=0.,value=float(p['i1']))
 with h: tmax1=st.number_input('51P tImax+ (s)',min_value=0.,value=float(p['t1']))
 with i: imax2=st.number_input('51P Imax++ (A)',min_value=0.,value=float(p['i2']))
 j,k,l=st.columns(3)
 with j: tmax2=st.number_input('51P tImax++ (s)',min_value=0.,value=float(p['t2']))
 with k: iminn=st.number_input('51N Imax- / earth-return threshold (A)',min_value=0.,value=float(p['i3']))
 with l: tminn=st.number_input('51N tImax- (s)',min_value=0.,value=float(p['t3']))
 st.markdown('#### Fast DC fault detection / HSCB')
 q1,q2,q3=st.columns(3)
 with q1: use_didt=st.checkbox('Assess dI/dt stage',value=('Outgoing feeder' in mode))
 with q2: didt_e=st.number_input('dI/dt E (A/s)',min_value=0.,value=1500.)
 with q3: didt_f=st.number_input('dI/dt F (A/s)',min_value=0.,value=1000.)
 q4,q5,q6=st.columns(3)
 with q4: delta_i=st.number_input('Delta-I threshold (A)',min_value=0.,value=5000.)
 with q5: delta_t=st.number_input('Delta-I delay (s)',min_value=0.,value=.02,format='%.3f')
 with q6: stage2_t=st.number_input('Second stage T (s)',min_value=0.,value=.1,format='%.3f')
 q7,q8,q9=st.columns(3)
 with q7: stage2_delta=st.number_input('Second stage Delta-I min (A)',min_value=0.,value=3000.)
 with q8: ids=st.number_input('Ids / current threshold (A)',min_value=0.,value=0.)
 with q9: rated=st.number_input('Feeder / rectifier rated current (A)',min_value=0.,value=4000.)
 if st.button('Calculate DC protection assessment',type='primary'):
  rows=[('27 undervoltage',f'{uv:.1f}% Un',f'{un*uv/100:.1f} V',f'{uvt:g} s'),('59 overvoltage',f'{ov:.1f} V',f'{ov/un*100:.1f}% Un' if un else '-',f'{ovt:g} s'),('51P stage 1',f'{imax1:g} A', 'Imax+',f'{tmax1:g} s'),('51P stage 2',f'{imax2:g} A','Imax++',f'{tmax2:g} s'),('51N / negative current',f'{iminn:g} A','Imax-',f'{tminn:g} s')]
  if use_didt:
   rows.append(('50P dI/dt / delta-I stage 1',f'E={didt_e:g} A/s; F={didt_f:g} A/s',f'delta-I {delta_i:g} A',f'{delta_t:g} s'))
   rows.append(('50P second delta-I stage',f'T={stage2_t:g} s',f'delta-I min {stage2_delta:g} A','Manufacturer logic'))
  st.dataframe(pd.DataFrame(rows,columns=['Function','Setting','Stage / equivalent','Delay']),use_container_width=True,hide_index=True)
  if ov and ov<un: st.error('59 threshold is below nominal voltage; check the input.')
  if ids and rated and ids<rated: st.error('Ids/current threshold is lower than rated current.')
  elif ids and rated: st.metric('Ids / rated current',f'{ids/rated:.2f} ×')
  if mode.startswith('750 VDC'):
   st.info('750 VDC project reference: proposed 59 setting 1.1 Un (825 V) is noted as potentially nuisance-tripping because normal no-load voltage is approximately 840 V; the document proposes 900 V. The preset uses 900 V.')
  st.download_button('Download DC setting worksheet',pd.DataFrame(rows,columns=['Function','Setting','Stage / equivalent','Delay']).to_csv(index=False).encode(),'dc_traction_protection.csv','text/csv')
  st.warning('DC traction protection is not an IEC inverse-time AC relay curve. Validate actual HSCB/relay manufacturer logic, current direction, regenerative braking, train headway, feeder impedance, rail/return circuit, short-circuit study and coordination. No trip curve is inferred from these values.')
 st.caption('750 VDC preset source: Final Design Rev.01A, Tables 2.25–2.30, Sheets 23–24. 1500 VDC values must come from the applicable project study and equipment data.')
