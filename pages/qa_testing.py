"""QA Testing page (KPA 3)."""
import streamlit as st
import pandas as pd
import plotly.express as px

from config import KYC_PLATFORMS, QA_TEST_TYPES, QA_RESULTS, QA_SEVERITIES
from models import qa


def render():
    st.header("3. Digital Platforms QA Testing")
    st.caption("Plan, execute and report QA test outcomes across all digital KYC platforms.")

    tab1, tab2 = st.tabs(["Log Test", "Analytics"])

    with tab1:
        with st.form("new_qa", clear_on_submit=True):
            c1, c2 = st.columns(2)
            platform = c1.selectbox("Platform", KYC_PLATFORMS)
            test_type = c1.selectbox("Test Type", QA_TEST_TYPES)
            test_name = c2.text_input("Test Name")
            tester = c2.text_input("Tester", value=st.session_state.get("user", {}).get("name", ""))
            c3, c4 = st.columns(2)
            result = c3.selectbox("Result", QA_RESULTS)
            severity = c4.selectbox("Severity", QA_SEVERITIES)
            notes = st.text_area("Notes")
            if st.form_submit_button("Log Test", type="primary"):
                if not test_name:
                    st.error("Test name required.")
                else:
                    ok, msg = qa.add_qa_test(platform, test_name, test_type, result, severity, tester, notes)
                    (st.success if ok else st.error)(msg)
                    if ok:
                        st.rerun()

        st.divider()
        st.subheader("Recent Tests")
        rows = qa.list_qa_tests()
        if rows:
            df = pd.DataFrame([dict(r) for r in rows])
            st.dataframe(df, use_container_width=True, hide_index=True)
        else:
            st.info("No tests logged yet.")

    with tab2:
        stats = qa.dashboard_stats()
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Total Tests", stats["total"])
        c2.metric("Pass Rate", f"{stats['pass_rate']}%")
        c3.metric("Failed", stats["failed"])
        c4.metric("Critical Fails", stats["critical_fails"])

        if stats["total"] > 0 and stats["by_platform"]:
            df = pd.DataFrame(stats["by_platform"])
            fig = px.bar(df, x="platform", y="n", color="result", barmode="stack",
                         title="Results by Platform",
                         color_discrete_map={"Pass": "#1F8A4C", "Fail": "#C4261D",
                                             "Blocked": "#F58220", "Skipped": "#6B7896"})
            st.plotly_chart(fig, use_container_width=True)
