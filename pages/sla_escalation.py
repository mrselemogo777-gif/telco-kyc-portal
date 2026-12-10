"""SLA & Escalation page (competencies: SLA mgmt + escalation mgmt)."""
import streamlit as st
import pandas as pd
import plotly.express as px

from config import PRIORITIES, ESCALATION_TIERS
from models import sla


def render():
    st.header("5. SLA Management & Escalation")
    st.caption("Track SLA compliance across P1-P4 priorities; manage tier-1 to 4 escalations.")

    stats = sla.dashboard_stats()
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total SLA Events", stats["total"])
    c2.metric("Met", stats["met"])
    c3.metric("Breached", stats["breached"])
    c4.metric("Compliance", f"{stats['compliance_pct']}%")

    if stats["by_priority"]:
        df = pd.DataFrame(stats["by_priority"])
        st.plotly_chart(px.bar(df, x="priority", y="n", title="SLA Events by Priority",
                               color_discrete_sequence=["#0A2E5C"]), use_container_width=True)

    st.divider()
    tab1, tab2 = st.tabs(["SLA Events", "Escalations"])

    with tab1:
        c1, c2 = st.columns(2)
        tt = c1.selectbox("Ticket Type", ["(all)", "KYC", "QA", "Complaint", "Recon"])
        prio = c2.selectbox("Priority", ["(all)"] + PRIORITIES)
        events = sla.list_sla_events(
            ticket_type=None if tt == "(all)" else tt,
            priority=None if prio == "(all)" else prio,
        )
        if events:
            rows = []
            for e in events:
                d = dict(e)
                d["computed_status"] = sla.sla_status_for_event(e)
                rows.append(d)
            df = pd.DataFrame(rows)
            st.dataframe(df[["ticket_ref", "ticket_type", "priority", "computed_status",
                             "response_due", "resolution_due", "resolved_at"]],
                         use_container_width=True, hide_index=True)
        else:
            st.info("No SLA events.")

    with tab2:
        st.subheader("Escalation Ladder")
        for tier, info in ESCALATION_TIERS.items():
            st.write(f"**Tier {tier}:** {info['from_role']} -> {info['to_role']}")

        st.divider()
        with st.form("new_escalation"):
            c1, c2 = st.columns(2)
            ticket_ref = c1.text_input("Ticket Ref", placeholder="KYC-202611-0001")
            current_role = c2.selectbox("Current Role",
                ["Intern", "Business Support Officer", "Team Lead", "Manager"])
            reason = st.text_area("Escalation Reason")
            if st.form_submit_button("Escalate", type="primary"):
                ok, msg = sla.escalate_ticket(ticket_ref, current_role, reason)
                (st.success if ok else st.error)(msg)
                if ok:
                    st.rerun()

        st.divider()
        st.subheader("Recent Escalations")
        escs = sla.list_escalations()
        if escs:
            st.dataframe(pd.DataFrame([dict(e) for e in escs]), use_container_width=True, hide_index=True)
        else:
            st.info("No escalations yet.")
