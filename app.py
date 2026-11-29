import streamlit as st

st.set_page_config(
    page_title="BhaavWatch",
    page_icon="📊",
    layout="wide"
)

# Define application pages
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
        dashboard,
        reports,
        price_dashboard
    ]
}

navigation = st.navigation(pages)

# Run selected page
navigation.run()