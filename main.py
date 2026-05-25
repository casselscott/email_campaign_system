import streamlit as st

from app.database.db import initialize_database

from app.ui.dashboard import render_dashboard
from app.ui.campaigns import render_campaign_page
from app.ui.analytics import render_analytics

from streamlit_option_menu import option_menu


# Initialize SQLite Database
initialize_database()


# Streamlit Page Config
st.set_page_config(
    page_title="Bulk Email Campaign System",
    page_icon="📧",
    layout="wide",
    initial_sidebar_state="expanded"
)


# Sidebar Navigation
with st.sidebar:

    selected = option_menu(
        menu_title="Navigation",
        options=[
            "Dashboard",
            "Campaigns",
            "Analytics"
        ],
        icons=[
            "speedometer2",
            "send",
            "bar-chart"
        ],
        menu_icon="cast",
        default_index=0
    )


# Dashboard Page
if selected == "Dashboard":

    render_dashboard()


# Campaigns Page
elif selected == "Campaigns":

    render_campaign_page()


# Analytics Page
elif selected == "Analytics":

    render_analytics()