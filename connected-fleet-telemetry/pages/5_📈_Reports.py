import streamlit as st, pandas as pd
from database.db import init_db
from database.repository import recent_readings,list_maintenance
from ui import page_header
init_db()
if not st.session_state.get("user"): st.warning("Please sign in from the home page."); st.stop()
u=st.session_state.user
page_header("Reports","Review telemetry trends and download your records.")
rows=recent_readings(u["id"],500)
if rows:
    df=pd.DataFrame(rows)
    st.subheader("Overall health history")
    st.line_chart(df.sort_values("timestamp"),x="timestamp",y="overall_health",color="vehicle_id")
    st.subheader("Telemetry records")
    st.dataframe(df,use_container_width=True,hide_index=True)
    st.download_button("Download telemetry CSV",df.to_csv(index=False).encode("utf-8"),"fleet_telemetry.csv","text/csv")
else: st.info("No telemetry data available yet.")
m=list_maintenance(u["id"])
if m:
    st.subheader("Maintenance report")
    st.download_button("Download maintenance CSV",pd.DataFrame(m).to_csv(index=False).encode("utf-8"),"maintenance_history.csv","text/csv")
