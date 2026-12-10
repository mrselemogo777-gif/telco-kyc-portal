"""Telco KYC & Business Support Portal — Streamlit entry point."""
import streamlit as st

st.set_page_config(
    page_title="Telco KYC & Business Support Portal",
    page_icon="🏢",
    layout="wide",
)
st.set_option("client.showSidebarNavigation", False)

from database import init_db, get_connection

init_db()

# Auto-seed if empty (Streamlit Cloud cold start)
with get_connection() as _conn:
    _has_data = _conn.execute("SELECT COUNT(*) FROM kyc_queries").fetchone()[0] > 0
if not _has_data:
    from seed import seed
    seed()

import styles
styles.apply()

from config import APP_NAME, APP_VERSION, DIVISION, LOCATION, CONTACT_CENTER
from models import auth, kyc, qa, reconciliation as rec, sla, software_dev as dev, cx



def _footer():
    st.markdown(
        "<div style='text-align:center;color:#6B7896;font-size:0.8em;"
        "padding-top:24px;border-top:1px solid #E3E8F0;margin-top:32px;'>"
        f"Built for demonstration purposes only · Synthetic data · v{APP_VERSION}</div>",
        unsafe_allow_html=True,
    )


# ----------------------------- Auth gate -----------------------------
if "user" not in st.session_state:
    st.markdown("## 🏢 Telco KYC & Business Support Portal")
    st.caption(f"{DIVISION} · {LOCATION}")
    st.divider()

    col1, col2 = st.columns([2, 1])
    with col1:
        st.markdown("### 🔐 Sign in")
        st.caption("Demo accounts — use any of the following:")
        st.code(
            "intern  / intern123   → Intern\n"
            "officer / officer123  → Business Support Officer\n"
            "lead    / lead123     → Team Lead\n"
            "manager / manager123  → Manager",
            language="text",
        )
        with st.form("login"):
            u = st.text_input("Username")
            p = st.text_input("Password", type="password")
            submitted = st.form_submit_button("Sign in", type="primary", use_container_width=True)
        if submitted:
            user = auth.verify(u.strip(), p)
            if user:
                st.session_state.user = user
                st.rerun()
            else:
                st.error("Invalid credentials.")
    with col2:
        st.markdown("### ℹ️ About")
        st.write(f"**Division:** {DIVISION}")
        st.write(f"**Location:** {LOCATION}")
        st.write(f"**Version:** v{APP_VERSION}")
        st.write("**Contact Center**")
        for k, v in CONTACT_CENTER.items():
            st.write(f"- {k}: **{v}**")
    _footer()
    st.stop()

user = st.session_state.user

# ----------------------------- Sidebar -------------------------------
with st.sidebar:
    st.markdown("## 🏢 Telco KYC")
    st.caption(f"{DIVISION} · {LOCATION}")
    st.success(f"👤 {user['name']}  \n*{user['role']}*")
    st.divider()
    page = st.radio(
        "Navigate",
        [
            "🏠 Dashboard",
            "1. KYC Queries",
            "2. Digital KYC Platforms",
            "3. QA Testing",
            "4. Reconciliations",
            "5. SLA & Escalation",
            "6. Software Development",
            "7. Customer Experience",
        ],
        label_visibility="collapsed",
    )
    st.divider()
    st.caption("**Contact Center**")
    for k, v in CONTACT_CENTER.items():
        st.caption(f"{k}: {v}")
    st.divider()
    if st.button("🚪 Sign out", use_container_width=True):
        st.session_state.pop("user", None)
        st.rerun()
    st.caption(f"v{APP_VERSION}")

# ----------------------------- Router --------------------------------
if page == "🏠 Dashboard":
    st.title("🏠 Business Support Dashboard")
    st.caption(f"Welcome, {user['name']} — {user['role']}")

    kstats = kyc.dashboard_stats()
    qstats = qa.dashboard_stats()
    rstats = rec.dashboard_stats()
    sstats = sla.dashboard_stats()
    dstats = dev.dashboard_stats()
    cstats = cx.dashboard_stats()

    st.subheader("Key Performance Indicators")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("KYC Tickets", kstats["total"], f"{kstats['open']} open")
    c2.metric("QA Pass Rate", f"{qstats['pass_rate']}%", f"{qstats['failed']} failed")
    c3.metric("SLA Compliance", f"{sstats['compliance_pct']}%", f"{sstats['breached']} breached")
    c4.metric("NPS", cstats["nps"]["nps"], f"CSAT {cstats['csat']['csat_pct']}%")

    st.subheader("Division Snapshot")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("KYC Platforms", 4, "Monitored")
    c2.metric("Reconciliations", rstats["total"], f"{rstats['discrepancy']} discrepancies")
    c3.metric("Dev Tasks", dstats["total"], f"{dstats['kanban'].get('Done', 0)} done")
    c4.metric("Customer Feedback", cstats["total_feedback"], "responses")

    st.divider()
    st.subheader("Key Performance Areas")
    st.markdown("""
This portal demonstrates seven operational areas from a Business Support role:

1. **KYC Technical Queries** — handle, triage, resolve customer KYC issues across all platforms (with ID photo upload + SHA-256 verification)
2. **Digital KYC Platforms** — monitor platform health, uptime, incidents
3. **QA Testing** — plan, execute and report telco-specific test outcomes
4. **Reconciliations** — verify KYC↔CRM, Billing↔Finance data integrity
5. **SLA & Escalation** — enforce P1-P4 SLA matrix and tier-1→4 escalation ladder
6. **Software Development** — Kanban board, PR tracking, deploy and bug fix logs
7. **Customer Experience** — track NPS, CSAT, and Voice of Customer

*Use the sidebar to explore each area.*
    """)

elif page == "1. KYC Queries":
    from pages import kyc_queries
    kyc_queries.render()
elif page == "2. Digital KYC Platforms":
    from pages import digital_kyc
    digital_kyc.render()
elif page == "3. QA Testing":
    from pages import qa_testing
    qa_testing.render()
elif page == "4. Reconciliations":
    from pages import reconciliation_page
    reconciliation_page.render()
elif page == "5. SLA & Escalation":
    from pages import sla_escalation
    sla_escalation.render()
elif page == "6. Software Development":
    from pages import software_dev_page
    software_dev_page.render()
elif page == "7. Customer Experience":
    from pages import cx_page
    cx_page.render()

_footer()
