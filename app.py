import streamlit as st

from database.db import initialize_database

from frontend.purchase_entry import render_purchase_entry

# Create the SQLite schema on first startup, including inside a fresh container.
initialize_database()

st.set_page_config(
    page_title="BhaavWatch",
    page_icon="📊",
    layout="wide"
)

# Define application pages
purchase_entry = st.Page(
    render_purchase_entry,
    title="Purchase Entry",
    icon="🧾"
)

dashboard = st.Page(
    "frontend/dashboard.py",
    title="Business Dashboard",
    icon="📊",
    default=True
)

reports = st.Page(
    "frontend/reports.py",
    title="Financial Reports",
    icon="📈"
)

price_dashboard = st.Page(
    "frontend/price_dashboard.py",
    title="Price Dashboard",
    icon="💰"
)

# Create navigation menu
pages = {
    "BhaavWatch": [
        purchase_entry,
        dashboard,
        reports,
        price_dashboard
    ]
}

navigation = st.navigation(pages)

# Run selected page
navigation.run()