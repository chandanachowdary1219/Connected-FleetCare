import streamlit as st
from database.db import init_db
from auth import login, register_user, logout, current_user
from ui import page_header

st.set_page_config(page_title="FleetCare | Fleet Telemetry", page_icon="🚗", layout="wide")
init_db()

if "user" not in st.session_state:
    st.session_state.user = None

if st.session_state.user:
    st.sidebar.title("🚗 FleetCare")
    st.sidebar.caption(f"Signed in as {st.session_state.user['username']}")
    st.sidebar.page_link("app.py", label="🏠 Overview")
    st.sidebar.page_link("pages/1_🚘_Vehicles.py", label="🚘 Vehicles")
    st.sidebar.page_link("pages/2_📡_Telemetry.py", label="📡 Telemetry")
    st.sidebar.page_link("pages/3_🔧_Maintenance.py", label="🔧 Maintenance")
    st.sidebar.page_link("pages/4_🚨_Alerts.py", label="🚨 Alerts")
    st.sidebar.page_link("pages/5_📈_Reports.py", label="📈 Reports")
    if st.sidebar.button("Log out", use_container_width=True):
        logout()
        st.rerun()
    from database.repository import dashboard_summary, list_vehicles, recent_readings
    page_header("Fleet overview", "Monitor vehicle condition and maintenance risk.")
    summary = dashboard_summary(st.session_state.user["id"])
    cols = st.columns(4)
    for col, label, value in zip(cols, ["Registered vehicles", "Healthy", "Medium risk", "High risk"],
                                 [summary["total"], summary["low"], summary["medium"], summary["high"]]):
        col.metric(label, value)
    st.subheader("Fleet status")
    vehicles = list_vehicles(st.session_state.user["id"])
    if vehicles:
        import pandas as pd
        st.dataframe(pd.DataFrame(vehicles), use_container_width=True, hide_index=True)
    else:
        st.info("No vehicles yet. Open Vehicles and register your first vehicle.")
    st.subheader("Latest telemetry")
    readings = recent_readings(st.session_state.user["id"], limit=10)
    if readings:
        import pandas as pd
        st.dataframe(pd.DataFrame(readings), use_container_width=True, hide_index=True)
    else:
        st.info("No telemetry readings yet. Add a reading or run the simulator.")
else:
    page_header("FleetCare", "Connected Fleet Telemetry & Condition-Based Maintenance")
    st.write("Register vehicles, enter sensor readings, review health scores and manage maintenance.")
    tab1, tab2 = st.tabs(["Sign in", "Create account"])
    with tab1:
        with st.form("login_form"):
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            submitted = st.form_submit_button("Sign in", type="primary")
        if submitted:
            user = login(username, password)
            if user:
                st.session_state.user = user
                st.rerun()
            else:
                st.error("Invalid username or password.")
    with tab2:
        with st.form("register_form"):
            username = st.text_input("Choose username", key="reg_user")
            email = st.text_input("Email (optional)")
            password = st.text_input("Create password", type="password", key="reg_pass")
            confirm = st.text_input("Confirm password", type="password")
            submitted = st.form_submit_button("Create account")
        if submitted:
            ok, message = register_user(username, email, password, confirm)
            if ok:
                st.success(message + " You can now sign in.")
            else:
                st.error(message)
