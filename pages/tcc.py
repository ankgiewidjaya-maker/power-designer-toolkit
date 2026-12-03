import streamlit as st
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from calculations.protection import IEC_CURVES, iec_inverse_time

def render():
 from utils.user_guide import show_guide
 show_guide("TCC & Protection Coordination", "Visualize generic IEC inverse curves, definite-time stages, or user-entered DC manufacturer curve points.", ["Choose IEC inverse-time, definite-time, or DC user-entered points.", "For IEC, enter primary pickup, TMS, curve family, and current range.", "For definite-time, edit each stage pickup and delay.", "For DC, enter at least two current/time points from manufacturer data or a validated study.", "Plot the curve and review the coordination checklist.", "Export curve points where available."], [("Pickup current", "Primary current at which the inverse curve starts operating."), ("TMS", "Time multiplier for the selected generic IEC curve."), ("Current range", "Positive plotting range above pickup; it is not a fault study."), ("Definite-time stages", "Each row is one protection stage with pickup current and intentional delay."), ("DC current/time points", "Actual points from manufacturer characteristic data; no extrapolation beyond entered points.")], result="Read current on the horizontal logarithmic axis and operating time on the vertical logarithmic axis. Compare curves only on a consistent primary-current basis.", cautions=["Generic IEC curves are not a substitute for relay-specific curves and tolerances.", "Add relay error, CT error/saturation, breaker clearing time, and grading margin separately.", "DC HSCB behavior may be algorithmic and cannot be represented fully by simple IEC inverse curves.", "A visual plot alone does not prove selectivity."])
 st.title('TCC & Protection Coordination')
 st.caption('Plot IEC inverse-time characteristic and compare user-entered protection stages')
 st.info('This is a generic IEC curve visualization. Manufacturer tolerances, relay operating time, breaker opening time, CT errors and coordination margin are not automatically included.')
 mode=st.radio('Curve model',['IEC inverse-time curve','Definite-time stages','DC user-entered points'],horizontal=True)
 if mode=='IEC inverse-time curve':
  a,b,c=st.columns(3)
  with a: pickup=st.number_input('Pickup current (A)',min_value=.01,value=100.)
  with b: tms=st.number_input('TMS',min_value=.001,value=.1)
  with c: curve=st.selectbox('IEC curve',list(IEC_CURVES))
  lo,hi=st.columns(2)
  with lo: xmin=st.number_input('Minimum current (A)',min_value=.01,value=110.)
  with hi: xmax=st.number_input('Maximum current (A)',min_value=.02,value=10000.)
  if st.button('Plot IEC curve',type='primary'):
   if xmax<=max(xmin,pickup): st.error('Maximum current must exceed minimum current and pickup.')
   else:
    currents=np.geomspace(max(xmin,pickup*1.001),xmax,250); times=[iec_inverse_time(float(x),pickup,tms,curve) for x in currents]
    fig,ax=plt.subplots(); ax.loglog(currents,times,label=f'{curve} · TMS {tms:g}'); ax.set_xlabel('Current (A primary)'); ax.set_ylabel('Operating time (s)'); ax.grid(True,which='both',alpha=.3); ax.legend(); st.pyplot(fig)
    st.download_button('Download curve points CSV',pd.DataFrame({'Current_A':currents,'Time_s':times}).to_csv(index=False).encode(),'tcc_curve.csv','text/csv')
 elif mode=='Definite-time stages':
  data=st.data_editor(pd.DataFrame({'Stage':['50','51 backup'],'Pickup_A':[1000.,400.],'Delay_s':[.1,.4]}),num_rows='dynamic',use_container_width=True)
  if st.button('Plot definite-time stages',type='primary'):
   fig,ax=plt.subplots()
   for _,r in data.iterrows():
    if r.Pickup_A>0 and r.Delay_s>0: ax.loglog([r.Pickup_A,r.Pickup_A*100],[r.Delay_s,r.Delay_s],label=str(r.Stage))
   ax.set_xlabel('Current (A primary)'); ax.set_ylabel('Operating time (s)'); ax.grid(True,which='both',alpha=.3); ax.legend(); st.pyplot(fig)
 else:
  st.write('Masukkan pasangan titik arus dan waktu dari kurva pabrikan / hasil studi. Interpolasi log-log hanya untuk visualisasi di antara titik yang dimasukkan.')
  data=st.data_editor(pd.DataFrame({'Current_A':[1000.,3000.,6000.,9000.],'Time_s':[1.,.5,.2,.1]}),num_rows='dynamic',use_container_width=True)
  if st.button('Plot DC manufacturer points',type='primary'):
   data=data.dropna().sort_values('Current_A')
   if len(data)<2 or (data[['Current_A','Time_s']]<=0).any().any(): st.error('Masukkan minimal dua titik positif.')
   else:
    fig,ax=plt.subplots(); ax.loglog(data.Current_A,data.Time_s,'o-'); ax.set_xlabel('Current (A)'); ax.set_ylabel('Operating time (s)'); ax.grid(True,which='both',alpha=.3); st.pyplot(fig)
    st.caption('Tidak mengekstrapolasi di luar titik input. Ini bukan model algoritma HSCB atau validasi proteksi DC.')
    st.download_button('Download curve points CSV',data.to_csv(index=False).encode(),'dc_curve_points.csv','text/csv')
 st.markdown('#### Coordination review checklist')
 for item in ['Verify minimum and maximum fault current at each relay location','Verify upstream/downstream time grading margin','Include relay tolerance and breaker clearing time','Check CT saturation, burden and transient performance','Check normal load, inrush and N-1 operating conditions','Confirm manufacturer-specific curves and logic','Review directional / earth-fault / DC current direction logic']: st.checkbox(item,key='coord_'+item)
