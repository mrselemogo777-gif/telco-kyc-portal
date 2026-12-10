"""Digital KYC Platforms page (KPA 2)."""
import streamlit as st
import pandas as pd
import plotly.express as px

from config import KYC_PLATFORMS
from database import get_connection


def render():
    st.header("2. Digital KYC Platform Support")
    st.caption("Monitor platform health, incidents and support readiness.")

    with get_connection() as conn:
        rows = conn.execute("""
            SELECT platform,
                   COUNT(*) AS total,
                   SUM(CASE WHEN status IN ('Open','In Progress','Pending Customer','Escalated') THEN 1 ELSE 0 END) AS open_ct,
                   SUM(CASE WHEN status IN ('Resolved','Closed') THEN 1 ELSE 0 END) AS resolved_ct
            FROM kyc_queries GROUP BY platform
        """).fetchall()
    df = pd.DataFrame([dict(r) for r in rows]) if rows else pd.DataFrame()

    st.subheader("Platform Overview")
    cols = st.columns(len(KYC_PLATFORMS))
    for i, p in enumerate(KYC_PLATFORMS):
        with cols[i]:
            row = df[df["platform"] == p].iloc[0] if not df.empty and p in df["platform"].values else None
            total = int(row["total"]) if row is not None else 0
            open_ct = int(row["open_ct"]) if row is not None else 0
            status = "OK" if open_ct < 3 else "DEGRADED" if open_ct < 8 else "DOWN"
            st.metric(p, status, f"{total} tickets, {open_ct} open")

    if not df.empty:
        st.divider()
        st.subheader("Open vs Resolved by Platform")
        fig = px.bar(df, x="platform", y=["open_ct", "resolved_ct"], barmode="group",
                     labels={"value": "Tickets", "variable": "Status"},
                     color_discrete_sequence=["#F58220", "#1F8A4C"])
        st.plotly_chart(fig, use_container_width=True)

    st.divider()
    st.subheader("Platform Runbook")
    with st.expander("Digital KYC Portal"):
        st.markdown("1. Verify MSISDN in CRM\n2. Check ID photo upload logs\n3. Re-trigger biometric if score < 80%\n4. Escalate if retry fails 3x")
    with st.expander("MySpache KYC"):
        st.markdown("- Check API latency (<300 ms)\n- Verify user token refresh\n- Inspect logs for sync failures")
    with st.expander("Agent KYC App"):
        st.markdown("- Ensure device online, v3.2+\n- Re-run OCR extraction\n- Confirm agent quota")
    with st.expander("Retail KYC Terminal"):
        st.markdown("- Check network\n- Restart terminal service\n- Verify certificate")
