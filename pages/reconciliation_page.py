"""Reconciliations page (KPA 4)."""
import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import date

from config import RECON_SOURCES, RECON_TARGETS
from models import reconciliation as rec


def render():
    st.header("4. Reconciliations & Application Monitoring")
    st.caption("Reconcile data across source and target systems; monitor application health.")

    tab1, tab2 = st.tabs(["Run Recon", "History"])

    with tab1:
        with st.form("new_recon", clear_on_submit=True):
            c1, c2, c3 = st.columns(3)
            recon_date = c1.date_input("Recon Date", value=date.today())
            source = c2.selectbox("Source System", RECON_SOURCES)
            target = c3.selectbox("Target System", RECON_TARGETS)
            c1, c2 = st.columns(2)
            records_source = c1.number_input("Records (Source)", min_value=0, value=10000, step=1)
            records_target = c2.number_input("Records (Target)", min_value=0, value=10000, step=1)
            notes = st.text_input("Notes")
            if st.form_submit_button("Run Reconciliation", type="primary"):
                ok, msg = rec.add_reconciliation(
                    recon_date.isoformat(), source, target,
                    records_source, records_target,
                    st.session_state.get("user", {}).get("name", "system"),
                    notes,
                )
                (st.success if ok else st.error)(msg)
                if ok:
                    st.rerun()

    with tab2:
        stats = rec.dashboard_stats()
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Total Recons", stats["total"])
        c2.metric("Balanced", stats["balanced"])
        c3.metric("Warning", stats["warning"])
        c4.metric("Discrepancy", stats["discrepancy"])

        rows = rec.list_reconciliations()
        if rows:
            st.dataframe(pd.DataFrame([dict(r) for r in rows]), use_container_width=True, hide_index=True)

            if stats["recent"]:
                df = pd.DataFrame(stats["recent"]).sort_values("recon_date")
                fig = px.line(df, x="recon_date", y="variance", color="status", markers=True,
                              title="Variance over Time")
                st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No reconciliations yet.")
