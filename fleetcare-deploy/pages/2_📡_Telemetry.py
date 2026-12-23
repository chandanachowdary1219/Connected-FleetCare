import streamlit as st, pandas as pd
from database.db import init_db
from database.repository import list_vehicles,save_reading
from health_calculator import analyze_health
from vehicle_simulator import generate_reading
from aws.aws_integration import send_to_sqs,publish_alert
from ui import page_header
init_db()
if not st.session_state.get("user"): st.warning("Please sign in from the home page."); st.stop()
u=st.session_state.user
page_header("Telemetry analysis","Enter sensor data manually or generate a simulated vehicle reading.")
vehicles=list_vehicles(u["id"])
if not vehicles: st.info("Register a vehicle first in Vehicle management."); st.stop()
ids=[v["vehicle_id"] for v in vehicles]
vehicle=st.selectbox("Choose vehicle",ids)
mode=st.radio("Input method",["Manual entry","Simulate sensor reading"],horizontal=True)
if mode=="Manual entry":
    with st.form("reading"):
        a,b=st.columns(2)
        temp=a.number_input("Engine temperature (°C)",0.0,200.0,85.0)
        battery=b.number_input("Battery voltage (V)",0.0,30.0,12.5)
        speed=a.number_input("Vehicle speed (km/h)",0.0,300.0,50.0)
        rpm=b.number_input("Engine RPM",0,10000,2000)
        oil=a.number_input("Oil pressure (PSI)",0.0,150.0,35.0)
        mileage=b.number_input("Mileage (km/l)",0.0,100.0,15.0)
        hours=a.number_input("Engine operating hours",0.0,100000.0,250.0)
        submit=st.form_submit_button("Analyze and save reading",type="primary")
    values={"engine_temp":temp,"battery_voltage":battery,"speed":speed,"rpm":rpm,"oil_pressure":oil,"mileage":mileage,"engine_hours":hours} if submit else None
else:
    scenario=st.selectbox("Simulation scenario",["normal","overheating","battery","degrading"])
    submit=st.button("Generate, analyze and save reading",type="primary")
    values=generate_reading(vehicle,scenario) if submit else None
if submit and values:
    result=analyze_health(values)
    ts=save_reading(u["id"],vehicle,values,result)
    payload={"vehicle_id":vehicle,"timestamp":ts,**values,**result}
    try: aws_status=send_to_sqs(payload)
    except Exception as e: aws_status=f"AWS SQS error: {e}"
    st.success("Reading analyzed and saved locally.")
    a,b,c,d=st.columns(4)
    a.metric("Engine health",f'{result["engine_health"]}%')
    b.metric("Thermal health",f'{result["thermal_health"]}%')
    c.metric("Duty-cycle health",f'{result["duty_health"]}%')
    d.metric("Overall health",f'{result["overall_health"]}%')
    if result["risk_tier"]=="HIGH":
        st.error("HIGH RISK — "+result["recommendation"])
        try: st.info(publish_alert(vehicle,"; ".join(result["issues"])+". "+result["recommendation"]))
        except Exception as e: st.warning(f"SNS error: {e}")
    elif result["risk_tier"]=="MEDIUM": st.warning("MEDIUM RISK — "+result["recommendation"])
    else: st.success("LOW RISK — "+result["recommendation"])
    st.write("Detected conditions:",", ".join(result["issues"]))
    st.caption(aws_status)
