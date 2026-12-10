"""Customer Experience page (KPA 7 — CX passion point)."""
import streamlit as st
import pandas as pd
import plotly.express as px

from config import FEEDBACK_CHANNELS, FEEDBACK_CATEGORIES
from models import cx


def render():
    st.header("7. Customer Experience")
    st.caption("NPS, CSAT and Voice of Customer — the passion behind Business Support.")

    stats = cx.dashboard_stats()
    nps = stats["nps"]
    csat = stats["csat"]

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Feedback", stats["total_feedback"])
    c2.metric("NPS", nps["nps"])
    c3.metric("CSAT", f"{csat['csat_pct']}%")
    c4.metric("Promoters", nps["promoters"])

    st.divider()
    tab1, tab2, tab3 = st.tabs(["NPS / CSAT", "Voice of Customer", "Record Feedback"])

    with tab1:
        c1, c2 = st.columns(2)
        with c1:
            nps_df = pd.DataFrame([
                {"Type": "Promoters", "n": nps["promoters"]},
                {"Type": "Passives", "n": nps["passives"]},
                {"Type": "Detractors", "n": nps["detractors"]},
            ])
            if nps_df["n"].sum() > 0:
                st.plotly_chart(px.pie(nps_df, names="Type", values="n", hole=0.5,
                                       title="NPS Distribution",
                                       color_discrete_map={"Promoters": "#1F8A4C",
                                                           "Passives": "#F58220",
                                                           "Detractors": "#C4261D"}),
                                use_container_width=True)
        with c2:
            csat_df = pd.DataFrame([
                {"Score": f"{k} star", "n": v} for k, v in csat["counts"].items()
            ])
            if csat_df["n"].sum() > 0:
                st.plotly_chart(px.bar(csat_df, x="Score", y="n", title="CSAT Distribution",
                                       color_discrete_sequence=["#0A2E5C"]),
                                use_container_width=True)

        if stats["top_categories"]:
            df = pd.DataFrame(stats["top_categories"])
            st.plotly_chart(px.bar(df, x="n", y="category", orientation="h",
                                   title="Feedback Volume by Category",
                                   color_discrete_sequence=["#1E4A8A"]),
                            use_container_width=True)

    with tab2:
        verbatims = cx.recent_verbatims(limit=20)
        if not verbatims:
            st.info("No verbatim feedback yet.")
        else:
            for v in verbatims:
                with st.container():
                    st.markdown(f"> *\"{v['verbatim']}\"*")
                    st.caption(f"- {v['channel']} | {v['category']} | NPS {v['nps_score']} | CSAT {v['csat_score']}")

    with tab3:
        with st.form("new_feedback", clear_on_submit=True):
            c1, c2 = st.columns(2)
            msisdn = c1.text_input("Customer MSISDN")
            channel = c1.selectbox("Channel", FEEDBACK_CHANNELS)
            category = c2.selectbox("Category", FEEDBACK_CATEGORIES)
            nps_score = c2.slider("NPS (0-10)", 0, 10, 7)
            csat_score = c1.slider("CSAT (1-5)", 1, 5, 3)
            verbatim = st.text_area("Verbatim (optional)")
            if st.form_submit_button("Record Feedback", type="primary"):
                ok, msg = cx.add_feedback(msisdn, channel, category, nps_score, csat_score, verbatim)
                (st.success if ok else st.error)(msg)
                if ok:
                    st.rerun()
