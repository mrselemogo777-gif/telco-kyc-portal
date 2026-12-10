"""KYC Technical Queries page (KPA 1) with photo upload."""
import os
import streamlit as st
import pandas as pd
import plotly.express as px

from config import KYC_QUERY_CATEGORIES, KYC_PLATFORMS, KYC_STATUSES, KYC_ID_TYPES, PRIORITIES
from models import kyc
from models.base import is_valid_bw_msisdn, is_valid_omang


def render():
    st.header("1. KYC Technical Queries")
    st.caption("Handle, triage and resolve customer KYC issues across all Mascom platforms.")

    tab1, tab2, tab3 = st.tabs(["New Ticket", "Ticket Tracker", "Analytics"])

    # ------------------------------------------------------------------ NEW
    with tab1:
        with st.form("new_kyc", clear_on_submit=True):
            c1, c2 = st.columns(2)
            msisdn = c1.text_input("Customer MSISDN", placeholder="+267 71 234 567")
            name = c1.text_input("Customer Name")
            id_type = c2.selectbox("ID Type", KYC_ID_TYPES)
            id_number = c2.text_input("ID Number")
            c3, c4 = st.columns(2)
            category = c3.selectbox("Category", KYC_QUERY_CATEGORIES)
            platform = c3.selectbox("Platform", KYC_PLATFORMS)
            priority = c4.selectbox("Priority", PRIORITIES)
            assigned = c4.text_input("Assigned To", value=st.session_state.get("user", {}).get("name", ""))
            desc = st.text_area("Description")
            uploaded = st.file_uploader(
                "Upload ID photo (JPG/PNG/PDF)",
                type=["jpg", "jpeg", "png", "pdf"],
                help="Optional. Photo of the customer's Omang/Passport/DL for verification.",
            )
            submitted = st.form_submit_button("Create Ticket", type="primary")

        if submitted:
            if not is_valid_bw_msisdn(msisdn):
                st.error("Invalid MSISDN. Botswana format: +267 7X XXX XXX")
            elif id_type == "Omang" and id_number and not is_valid_omang(id_number):
                st.error("Invalid Omang - must be 9 digits.")
            else:
                # Create ticket first to get ref, then save photo
                ok, msg = kyc.add_kyc_query(msisdn, name, id_type, id_number,
                                            category, platform, priority, desc, assigned)
                if not ok:
                    st.error(msg)
                else:
                    if uploaded is not None:
                        ref = msg.split()[1].replace(".", "")
                        filename, sha = kyc.save_uploaded_photo(uploaded, ref)
                        # Update photo columns on that ticket
                        from database import with_transaction
                        with with_transaction() as cur:
                            cur.execute(
                                "UPDATE kyc_queries SET photo_filename = ?, photo_hash = ? WHERE ticket_ref = ?",
                                (filename, sha, ref),
                            )
                        st.success(f"{msg} | Photo attached ({sha[:12]}…)")
                    else:
                        st.success(msg)
                    st.rerun()

    # ------------------------------------------------------------------ TRACK
    with tab2:
        c1, c2, c3 = st.columns(3)
        status_f = c1.multiselect("Status", KYC_STATUSES, default=[])
        platform_f = c2.multiselect("Platform", KYC_PLATFORMS, default=[])
        search = c3.text_input("Search (MSISDN/ref/name)")

        rows = kyc.list_kyc_queries(
            status=status_f[0] if status_f else None,
            platform=platform_f[0] if platform_f else None,
            search=search or None,
        )

        if rows:
            df = pd.DataFrame([dict(r) for r in rows])
            display_cols = ["ticket_ref", "customer_msisdn", "customer_name", "category",
                            "platform", "priority", "status", "assigned_to", "created_at",
                            "photo_filename"]
            st.dataframe(df[[c for c in display_cols if c in df.columns]],
                         use_container_width=True, hide_index=True)

            st.divider()
            st.subheader("🔍 Ticket detail / photo viewer")
            refs = [r["ticket_ref"] for r in rows]
            sel = st.selectbox("Select ticket to view", refs)
            selected = next((r for r in rows if r["ticket_ref"] == sel), None)
            if selected:
                c1, c2 = st.columns([1, 1])
                with c1:
                    st.markdown(f"**{selected['ticket_ref']}** — {selected['status']}")
                    st.write(f"**Customer:** {selected['customer_name'] or '—'}")
                    st.write(f"**MSISDN:** {selected['customer_msisdn']}")
                    st.write(f"**ID:** {selected['id_type'] or '—'} / {selected['id_number'] or '—'}")
                    st.write(f"**Category:** {selected['category']}")
                    st.write(f"**Platform:** {selected['platform']}")
                    st.write(f"**Priority:** {selected['priority']}")
                    st.write(f"**Description:** {selected['description'] or '—'}")
                    if selected["photo_hash"]:
                        st.markdown(
                            f"<div style='background:#d1fae5;color:#065f46;"
                            f"padding:8px 12px;border-radius:8px;font-weight:600;margin-top:8px;'>"
                            f"✅ KYC Document Verified · SHA-256: {selected['photo_hash'][:24]}…"
                            f"</div>",
                            unsafe_allow_html=True,
                        )
                with c2:
                    photo = selected["photo_filename"]
                    path = os.path.join("data", "uploads", photo) if photo else None
                    if path and os.path.exists(path):
                        ext = photo.rsplit(".", 1)[-1].lower()
                        if ext == "pdf":
                            st.info(f"PDF document: {photo}")
                            with open(path, "rb") as f:
                                st.download_button("⬇ Download PDF", f, file_name=photo)
                        else:
                            st.image(path, caption=f"Uploaded ID: {photo}", use_container_width=True)
                    else:
                        st.info("No photo attached to this ticket.")

            st.divider()
            st.subheader("Update a ticket")
            open_refs = [r["ticket_ref"] for r in rows if r["status"] not in ("Resolved", "Closed")]
            if open_refs:
                with st.form("update_kyc"):
                    c1, c2 = st.columns(2)
                    ref = c1.selectbox("Ticket", open_refs)
                    new_status = c2.selectbox("New Status",
                        ["In Progress", "Pending Customer", "Escalated", "Resolved", "Closed"])
                    note = st.text_input("Resolution note")
                    if st.form_submit_button("Update", type="primary"):
                        ok, msg = kyc.update_kyc_status(ref, new_status, note)
                        (st.success if ok else st.error)(msg)
                        if ok:
                            st.rerun()
            else:
                st.info("No open tickets to update.")
        else:
            st.info("No tickets match filters.")

    # ------------------------------------------------------------------ ANALYTICS
    with tab3:
        stats = kyc.dashboard_stats()
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Total", stats["total"])
        c2.metric("Open", stats["open"])
        c3.metric("Closed", stats["closed"])
        c4.metric("SLA Breaches", stats["breaches"])

        if stats["total"] > 0:
            c1, c2 = st.columns(2)
            with c1:
                df = pd.DataFrame(stats["by_category"])
                if not df.empty:
                    st.plotly_chart(px.bar(df, x="n", y="category", orientation="h",
                                           title="By Category"), use_container_width=True)
            with c2:
                df = pd.DataFrame(stats["by_priority"])
                if not df.empty:
                    st.plotly_chart(px.pie(df, names="priority", values="n", hole=0.4,
                                           title="By Priority"), use_container_width=True)
