import pandas as pd
import plotly.express as px
import sys
from pathlib import Path

import streamlit as st

# Make the project root available for backend imports
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from backend.price_engine import analyze_purchase
from backend.negotiation_engine import (
    generate_negotiation_suggestion,
    get_negotiation_phrase,
)


st.set_page_config(
    page_title="Bhaav Watch - Price Intelligence",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Bhaav Watch")
st.subheader("Price Intelligence & Negotiation Engine")

st.info(
    "Market reference prices shown here are sample data "
    "for demonstration. They are not live market quotes."
)

st.divider()

st.header("Analyze Your Purchase")

col1, col2 = st.columns(2)

with col1:
    item_name = st.text_input(
        "Product name",
        value="tomato",
        help="Try tomato, rice, or onion."
    )

with col2:
    purchase_price = st.number_input(
        "Purchase price per kg (₹)",
        min_value=0.0,
        value=35.0,
        step=1.0
    )

language = st.selectbox(
    "Negotiation language",
    ["English", "Kannada", "Hindi"]
)

if st.button("Analyze Price", type="primary"):
    if not item_name.strip():
        st.warning("Please enter a product name.")
    else:
        result = analyze_purchase(
            item_name.strip(),
            purchase_price
        )

        suggestion = generate_negotiation_suggestion(result)

        st.divider()
        st.header("Purchase Analysis")

        metric1, metric2, metric3 = st.columns(3)

        metric1.metric(
            "Your Purchase Price",
            f"₹{result['purchase_price']:.2f}"
        )

        if result["reference_price"] is not None:
            metric2.metric(
                "Reference Price",
                f"₹{result['reference_price']:.2f}"
            )

            metric3.metric(
                "Difference",
                f"₹{result['difference']:.2f}",
                f"{result['percentage']}%"
            )
        else:
            metric2.metric("Reference Price", "Unavailable")
            metric3.metric("Difference", "Unavailable")

        st.subheader("Price Verdict")

        if result["verdict"] == "Above reference price":
            st.warning(result["verdict"])
        elif result["verdict"] == "Below reference price":
            st.success(result["verdict"])
        elif result["verdict"] == "Within reference range":
            st.info(result["verdict"])
        else:
            st.error(result["verdict"])

        st.subheader("Negotiation Suggestion")
        st.write(suggestion["suggestion"])

        if suggestion["target_price"] is not None:
            st.metric(
                "Suggested Target Price",
                f"₹{suggestion['target_price']:.2f} per kg"
            )

        st.subheader("Negotiation Phrase")

        phrase = get_negotiation_phrase(
            language.lower(),
            suggestion["target_price"]
        )

        st.write(phrase)

st.divider()
st.header("📈 Price History & Trends")

history_path = PROJECT_ROOT / "data" / "price_history.csv"

if history_path.exists():
    history = pd.read_csv(
        history_path,
        encoding="utf-8-sig"
    )

    history["date"] = pd.to_datetime(history["date"])

    selected_item = st.selectbox(
        "Choose product for price history",
        sorted(history["canonical_item"].unique())
    )

    item_history = history[
        history["canonical_item"] == selected_item
    ].sort_values("date")

    if not item_history.empty:
        chart = px.line(
            item_history,
            x="date",
            y=["purchase_price", "reference_price"],
            markers=True,
            title=f"{selected_item.title()} Price Trend",
            labels={
                "date": "Date",
                "value": "Price per kg (₹)",
                "variable": "Price Type"
            }
        )

        st.plotly_chart(
            chart,
            use_container_width=True
        )

        st.subheader("Price Summary")

        prices = item_history["purchase_price"]

        average_price = prices.mean()
        highest_price = prices.max()
        lowest_price = prices.min()

        first_price = prices.iloc[0]
        latest_price = prices.iloc[-1]

        price_change = latest_price - first_price

        metric1, metric2, metric3 = st.columns(3)

        metric1.metric(
            "Average Purchase Price",
            f"₹{average_price:.2f}/kg"
        )

        metric2.metric(
            "Highest Price",
            f"₹{highest_price:.2f}/kg"
        )

        metric3.metric(
            "Lowest Price",
            f"₹{lowest_price:.2f}/kg"
        )

        st.metric(
            "Change Since First Record",
            f"₹{price_change:.2f}/kg",
            f"{price_change:+.2f} ₹/kg"
        )

        if price_change > 0:
            st.warning("Purchase price has increased.")
        elif price_change < 0:
            st.success("Purchase price has decreased.")
        else:
            st.info("Purchase price has remained unchanged.")


        st.caption(
            "Demo history only. Replace with verified "
            "purchase and reference price records."
        )
        
else:
    st.warning("Price history file is not available.")
st.subheader("Purchase History")

display_history = item_history.copy()

display_history["date"] = (
    display_history["date"].dt.strftime("%d-%m-%Y")
)

display_history = display_history.rename(
    columns={
        "date": "Date",
        "canonical_item": "Product",
        "purchase_price": "Purchase Price (₹/kg)",
        "reference_price": "Reference Price (₹/kg)"
    }
)

st.dataframe(
    display_history,
    use_container_width=True,
    hide_index=True
)