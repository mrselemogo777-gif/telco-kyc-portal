"""Mascom brand styling — CSS injection for Streamlit."""
import streamlit as st


def apply():
    st.markdown("""
    <style>
    /* Main background: subtle Mascom-cool gradient */
    .stApp {
        background: linear-gradient(135deg, #F0F4F8 0%, #E1E9F0 100%);
    }

    /* Sidebar: Mascom navy, crisp */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0A2E5C 0%, #1E4A8A 100%);
    }
    section[data-testid="stSidebar"] * {
        color: #E8ECF4 !important;
    }
    section[data-testid="stSidebar"] .stRadio label {
        padding: 6px 10px;
        border-radius: 8px;
        transition: background 0.15s ease;
    }
    section[data-testid="stSidebar"] .stRadio label:hover {
        background: rgba(245,130,32,0.15);
    }

    /* Headers */
    h1, h2, h3 {
        color: #0A2E5C !important;
        font-weight: 700 !important;
        letter-spacing: -0.02em;
    }

    /* KPI metric cards */
    div[data-testid="stMetric"] {
        background: #FFFFFF;
        border: 1px solid #E3E8F0;
        border-radius: 12px;
        padding: 16px 18px;
        box-shadow: 0 2px 6px rgba(10,46,92,0.06);
    }
    div[data-testid="stMetricLabel"] {
        color: #6B7896 !important;
        font-size: 0.85rem !important;
        font-weight: 500 !important;
    }
    div[data-testid="stMetricValue"] {
        color: #0A2E5C !important;
        font-weight: 700 !important;
    }

    /* Buttons */
    .stButton > button {
        background: #1E4A8A;
        color: #FFFFFF;
        border: none;
        border-radius: 8px;
        font-weight: 600;
        padding: 8px 18px;
        transition: background 0.15s ease;
    }
    .stButton > button:hover {
        background: #0A2E5C;
        color: #FFFFFF;
    }
    .stButton > button[kind="primary"] {
        background: #F58220;
    }
    .stButton > button[kind="primary"]:hover {
        background: #D96F10;
    }

    /* Dataframes / tables */
    div[data-testid="stDataFrame"] {
        border-radius: 10px;
        overflow: hidden;
        border: 1px solid #E3E8F0;
    }

    /* Forms & inputs */
    .stTextInput input, .stNumberInput input, .stSelectbox div[data-baseweb="select"] {
        border-radius: 8px !important;
    }

    /* Expander */
    details[data-testid="stExpander"] {
        background: #FFFFFF;
        border: 1px solid #E3E8F0;
        border-radius: 10px;
        padding: 4px 8px;
    }

    /* Divider */
    hr {
        border: none;
        border-top: 1px solid #D8DEE9;
        margin: 1rem 0;
    }

    /* Alerts */
    div[data-testid="stAlert"] {
        border-radius: 10px;
    }
    </style>
    """, unsafe_allow_html=True)
