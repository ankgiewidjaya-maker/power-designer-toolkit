import streamlit as st
from pages import dashboard, electrical_calculator, cable_voltage_drop, protection, dc_traction, tcc, engineering_notes

st.set_page_config(page_title='Power Designer Toolkit', page_icon='⚡', layout='wide')
st.markdown('''<style>
.block-container{padding-top:1.5rem;max-width:1500px} section[data-testid="stSidebar"]{background:#101d30}
section[data-testid="stSidebar"] *{color:#eef3f8!important} div[data-testid="stMetric"]{background:#f2f5f8;padding:14px;border-radius:10px}
</style>''', unsafe_allow_html=True)
with st.sidebar:
    st.title('⚡ Power Designer')
    st.caption('ENGINEERING TOOLKIT · v0.3.0')
    page=st.radio('MODULES',['Dashboard','Electrical Calculator','Cable Voltage Drop','AC Protection','DC Traction Protection','TCC & Coordination','Engineering Notes'])
    st.divider(); st.caption('Session-only workspace · No cloud database')
if page=='Dashboard': dashboard.render()
elif page=='Electrical Calculator': electrical_calculator.render()
elif page=='Cable Voltage Drop': cable_voltage_drop.render()
elif page=='AC Protection': protection.render()
elif page=='DC Traction Protection': dc_traction.render()
elif page=='TCC & Coordination': tcc.render()
else: engineering_notes.render()
st.divider(); st.caption('Power Designer Toolkit v0.3.0 · Preliminary engineering aid · Verify all inputs, equipment data and project requirements.')
