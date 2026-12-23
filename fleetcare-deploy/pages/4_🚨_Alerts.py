import streamlit as st, pandas as pd
from database.db import init_db
from database.repository import list_alerts,resolve_alert
from ui import page_header
init_db()
if not st.session_state.get("user"): st.warning("Please sign in from the home page."); st.stop()
u=st.session_state.user
page_header("Maintenance alerts","Review high-risk conditions and mark alerts as resolved.")
rows=list_alerts(u["id"])
if not rows: st.success("No alerts recorded."); st.stop()
st.dataframe(pd.DataFrame(rows),use_container_width=True,hide_index=True)
pending=[x for x in rows if x["status"]=="Pending"]
if pending:
    chosen=st.selectbox("Select pending alert",pending,format_func=lambda x:f'#{x["id"]} · {x["vehicle_id"]} · {x["severity"]}')
    if st.button("Mark as resolved"):
        resolve_alert(u["id"],chosen["id"]); st.success("Alert resolved."); st.rerun()
