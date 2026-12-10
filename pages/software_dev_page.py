"""Software Development page (KPA 6)."""
import streamlit as st
import pandas as pd

from config import DEV_BOARD_COLUMNS, DEV_PRIORITIES
from models import software_dev as dev


def render():
    st.header("6. Software Development")
    st.caption("Sprint Kanban, pull request tracking, deployment log and bug fix tracking.")

    stats = dev.dashboard_stats()
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Tasks", stats["total"])
    c2.metric("With PR", stats["with_pr"])
    c3.metric("In Production", stats["in_prod"])
    c4.metric("Bug Fixes", stats["bug_fixes"])

    st.divider()
    st.subheader("Kanban Board")
    cols = st.columns(4)
    for i, status in enumerate(DEV_BOARD_COLUMNS):
        with cols[i]:
            st.markdown(f"### {status}")
            tasks = dev.list_tasks(board_status=status)
            if not tasks:
                st.caption("_empty_")
            for t in tasks:
                with st.container():
                    st.markdown(f"**{t['task_ref']}** - {t['title']}")
                    st.caption(f"Priority: {t['priority']} | {t['assigned_to'] or 'unassigned'}")
                    if t["pr_ref"]:
                        st.caption(f"PR: {t['pr_ref']}")
                    if t["deploy_env"]:
                        st.caption(f"Deploy: {t['deploy_env']}")
                    if t["bug_ref"]:
                        st.caption(f"Bug: {t['bug_ref']}")

    st.divider()
    with st.expander("Create Task", expanded=False):
        with st.form("new_task", clear_on_submit=True):
            c1, c2 = st.columns(2)
            title = c1.text_input("Title")
            priority = c1.selectbox("Priority", DEV_PRIORITIES)
            assigned = c2.text_input("Assigned To")
            status = c2.selectbox("Status", DEV_BOARD_COLUMNS)
            desc = st.text_area("Description")
            if st.form_submit_button("Create", type="primary"):
                if not title:
                    st.error("Title required.")
                else:
                    ok, msg = dev.add_task(title, desc, priority, assigned, status)
                    (st.success if ok else st.error)(msg)
                    if ok:
                        st.rerun()
