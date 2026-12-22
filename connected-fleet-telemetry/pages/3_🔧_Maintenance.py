import streamlit as st, pandas as pd
from database.db import init_db
from database.repository import list_vehicles,add_maintenance,list_maintenance
from ui import page_header
init_db()
if not st.session_state.get("user"): st.warning("Please sign in from the home page."); st.stop()
u=st.session_state.user
page_header("Maintenance records","Record completed work and plan the next service.")
vehicles=list_vehicles(u["id"])
if not vehicles: st.info("Register a vehicle first."); st.stop()
with st.form("maintenance"):
    vehicle=st.selectbox("Vehicle ID",[v["vehicle_id"] for v in vehicles])
    date=st.date_input("Service date")
    kind=st.selectbox("Maintenance type",["Oil change","Brake inspection","Battery replacement","Tyre replacement","Cooling system","General service","Other"])
    description=st.text_area("Work performed / notes")
    cost=st.number_input("Service cost (₹)",0.0,10000000.0,0.0)
    next_date=st.date_input("Next service due date")
    status=st.selectbox("Status",["Completed","Scheduled","In progress"])
    submit=st.form_submit_button("Save maintenance record",type="primary")
if submit:
    add_maintenance(u["id"],{"vehicle_id":vehicle,"service_date":str(date),"maintenance_type":kind,
      "description":description,"cost":cost,"next_service_date":str(next_date),"status":status})
    st.success("Maintenance record saved.")
rows=list_maintenance(u["id"])
st.subheader("Maintenance history")
if rows: st.dataframe(pd.DataFrame(rows),use_container_width=True,hide_index=True)
else: st.info("No maintenance records added.")
