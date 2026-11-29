import streamlit as st
import pandas as pd

from backend.report_engine import (
    calculate_total_expenditure,
    calculate_monthly_expenditure,
    calculate_supplier_expenditure,
    calculate_product_expenditure
)

# Page configuration
st.set_page_config(
    page_title="BhaavWatch Financial Reports",
    page_icon="📈",
    layout="wide"
)

# Page title
st.title("📈 BhaavWatch - Financial Reports")

st.write("Detailed Purchase Expenditure Analysis")

st.divider()

# Total Expenditure
total = calculate_total_expenditure()

st.metric(
    "Total Purchase Expenditure",
    f"₹ {total:,.2f}"
)

st.divider()

# Monthly Report
st.header("1. Monthly Expenditure Report")

monthly_data = calculate_monthly_expenditure()

if not monthly_data.empty:

    st.dataframe(monthly_data, use_container_width=True)

    st.bar_chart(
        monthly_data.set_index("month")["total_amount"]
    )

else:
    st.info("No monthly records available.")

st.divider()

# Supplier Report
st.header("2. Supplier-wise Expenditure Report")

supplier_data = calculate_supplier_expenditure()

if not supplier_data.empty:

    st.dataframe(supplier_data, use_container_width=True)

    st.bar_chart(
        supplier_data.set_index("supplier_name")["total_amount"]
    )

else:
    st.info("No supplier records available.")

st.divider()

# Product Report
st.header("3. Product-wise Expenditure Report")

product_data = calculate_product_expenditure()

if not product_data.empty:

    st.dataframe(product_data, use_container_width=True)

    st.bar_chart(
        product_data.set_index("item_name")["total_amount"]
    )

else:
    st.info("No product records available.")

st.divider()

# Download Report
st.header("4. Download Financial Reports")

if not monthly_data.empty:

    csv_data = monthly_data.to_csv(index=False)

    st.download_button(
        label="Download Monthly Report",
        data=csv_data,
        file_name="monthly_expenditure.csv",
        mime="text/csv"
    )

st.success("Financial Reports Generated Successfully!")