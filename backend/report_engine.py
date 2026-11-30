import pandas as pd
from database.db import get_connection


def get_purchase_data():
    connection = get_connection()

    query = """
    SELECT
        purchases.item_name,
        suppliers.supplier_name,
        purchases.total_amount,
        purchases.purchase_date
    FROM purchases
    LEFT JOIN suppliers
    ON purchases.supplier_id = suppliers.supplier_id
    """

    df = pd.read_sql_query(query, connection)

    connection.close()

    return df


def calculate_total_expenditure():
    df = get_purchase_data()

    if df.empty:
        return 0

    total = df["total_amount"].sum()

    return total


def calculate_monthly_expenditure():
    df = get_purchase_data()

    if df.empty:
        return pd.DataFrame(columns=["month", "total_amount"])

    df["purchase_date"] = pd.to_datetime(df["purchase_date"])

    df["month"] = df["purchase_date"].dt.to_period("M").astype(str)

    monthly_data = df.groupby("month")["total_amount"].sum()

    return monthly_data.reset_index()


def calculate_supplier_expenditure():
    df = get_purchase_data()

    if df.empty:
        return pd.DataFrame(columns=["supplier_name", "total_amount"])

    supplier_data = df.groupby("supplier_name")["total_amount"].sum()

    return supplier_data.reset_index()


def calculate_product_expenditure():
    df = get_purchase_data()

    if df.empty:
        return pd.DataFrame(columns=["item_name", "total_amount"])

    product_data = df.groupby("item_name")["total_amount"].sum()

    return product_data.reset_index()
# Price Assessment Data

def get_price_assessment_data():

    connection = get_connection()

    query = """
    SELECT
        price_assessments.assessment_id,
        price_assessments.purchase_id,
        purchases.item_name,
        suppliers.supplier_name,
        price_assessments.reference_price,
        purchases.unit_price,
        price_assessments.price_difference,
        price_assessments.percentage_difference,
        price_assessments.verdict,
        price_assessments.suggestion
    FROM price_assessments
    JOIN purchases
    ON price_assessments.purchase_id = purchases.purchase_id
    LEFT JOIN suppliers
    ON purchases.supplier_id = suppliers.supplier_id
    """

    df = pd.read_sql_query(query, connection)

    connection.close()

    return df
import streamlit as st
import pandas as pd

from backend.report_engine import (
    get_purchase_data,
    calculate_total_expenditure,
    calculate_monthly_expenditure,
    calculate_supplier_expenditure,
    calculate_product_expenditure
)

from database.db import (
    get_total_suppliers,
    get_total_products
)

st.set_page_config(
    page_title="BhaavWatch Dashboard",
    page_icon="📊",
    layout="wide"
)

st.title("📊 BhaavWatch - Business Dashboard")
st.write("Purchase Management and Financial Reports")

st.divider()

# Retrieve purchase data
df = get_purchase_data()

# Business Overview
st.subheader("Business Overview")

total_expenditure = calculate_total_expenditure()
total_purchases = len(df)
total_suppliers = get_total_suppliers()
total_products = get_total_products()

# Display four business metrics
col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Total Purchase Expenditure",
    f"₹ {total_expenditure:,.2f}"
)

col2.metric(
    "Total Purchases",
    total_purchases
)

col3.metric(
    "Total Suppliers",
    total_suppliers
)

col4.metric(
    "Total Products",
    total_products
)

st.divider()

# Purchase History
st.subheader("Purchase History")

if not df.empty:

    df["purchase_date"] = pd.to_datetime(df["purchase_date"])

    # Date filter
    min_date = df["purchase_date"].min().date()
    max_date = df["purchase_date"].max().date()

    selected_dates = st.date_input(
        "Select purchase date range",
        value=(min_date, max_date)
    )

    # Supplier filter
    suppliers = ["All"] + sorted(
        df["supplier_name"].dropna().unique().tolist()
    )

    selected_supplier = st.selectbox(
        "Select Supplier",
        suppliers
    )

    # Product filter
    products = ["All"] + sorted(
        df["item_name"].dropna().unique().tolist()
    )

    selected_product = st.selectbox(
        "Select Product",
        products
    )

    # Apply filters
    filtered_df = df.copy()

    if isinstance(selected_dates, (tuple, list)) and len(selected_dates) == 2:

        start_date, end_date = selected_dates

        filtered_df = filtered_df[
            (filtered_df["purchase_date"].dt.date >= start_date) &
            (filtered_df["purchase_date"].dt.date <= end_date)
        ]

    if selected_supplier != "All":
        filtered_df = filtered_df[
            filtered_df["supplier_name"] == selected_supplier
        ]

    if selected_product != "All":
        filtered_df = filtered_df[
            filtered_df["item_name"] == selected_product
        ]

    st.write("Filtered Purchase Records")

    st.dataframe(
        filtered_df,
        use_container_width=True
    )

    st.write(
        "Number of matching purchases:",
        len(filtered_df)
    )

else:
    st.info("No purchases available yet.")

st.divider()

# Monthly Expenditure
st.subheader("Monthly Expenditure")

monthly_data = calculate_monthly_expenditure()

if not monthly_data.empty:
    st.bar_chart(
        monthly_data.set_index("month")["total_amount"]
    )
else:
    st.info("No monthly expenditure data available.")

st.divider()

# Supplier-wise Expenditure
st.subheader("Supplier-wise Expenditure")

supplier_data = calculate_supplier_expenditure()

if not supplier_data.empty:
    st.bar_chart(
        supplier_data.set_index("supplier_name")["total_amount"]
    )
else:
    st.info("No supplier data available.")

st.divider()

# Product-wise Expenditure
st.subheader("Product-wise Expenditure")

product_data = calculate_product_expenditure()

if not product_data.empty:
    st.bar_chart(
        product_data.set_index("item_name")["total_amount"]
    )
else:
    st.info("No product data available.")

st.success("BhaavWatch Dashboard Loaded Successfully!")