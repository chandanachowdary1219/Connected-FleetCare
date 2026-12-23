import streamlit as st
from database.db import init_db
from database.repository import add_vehicle,list_vehicles,delete_vehicle
from ui import page_header
init_db()
if not st.session_state.get("user"): st.warning("Please sign in from the home page."); st.stop()
u=st.session_state.user
page_header("Vehicle management","Register and manage vehicles in your fleet.")
with st.form("add_vehicle"):
    a,b=st.columns(2)
    vehicle_id=a.text_input("Vehicle ID",placeholder="V101")
    registration=b.text_input("Registration number",placeholder="TS09AB1234")
    model=a.text_input("Vehicle model",placeholder="Tata Nexon")
    vehicle_type=b.selectbox("Vehicle type",["Car","Truck","Bus","Van","Two-wheeler","Other"])
    fuel=a.selectbox("Fuel type",["Petrol","Diesel","Electric","Hybrid","CNG","Other"])
    year=b.number_input("Manufacturing year",1980,2035,2023)
    odo=a.number_input("Odometer (km)",0.0,10000000.0,0.0)
    service=b.date_input("Last service date")
    submitted=st.form_submit_button("Add vehicle",type="primary")
if submitted:
    try:
        if not vehicle_id.strip() or not registration.strip() or not model.strip(): st.error("Vehicle ID, registration number and model are required.")
        else:
            add_vehicle(u["id"],{"vehicle_id":vehicle_id.strip(),"registration_no":registration.strip(),"model":model.strip(),
              "vehicle_type":vehicle_type,"fuel_type":fuel,"year":int(year),"odometer_km":odo,"last_service_date":str(service)})
            st.success("Vehicle registered."); st.rerun()
    except Exception as e: st.error(f"Could not add vehicle: {e}")
st.subheader("Registered vehicles")
rows=list_vehicles(u["id"])
if rows: st.dataframe(rows,use_container_width=True,hide_index=True)
else: st.info("No vehicles registered yet.")
if rows:
    choice=st.selectbox("Select vehicle to remove",[x["vehicle_id"] for x in rows])
    if st.button("Delete selected vehicle"):
        delete_vehicle(u["id"],choice); st.success("Vehicle and its related records deleted."); st.rerun()
