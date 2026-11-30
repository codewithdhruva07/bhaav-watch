
import sys
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from database.db import get_connection
from backend.price_engine import analyze_purchase
from backend.negotiation_engine import (
    generate_negotiation_suggestion,
    get_negotiation_phrase,
)


st.set_page_config(
    page_title="BhaavWatch - Price Intelligence",
    page_icon="📊",
    layout="wide"
)


def load_purchase_history():
    """Load actual purchase prices from the SQLite database."""
    connection = get_connection()

    try:
        query = """
            SELECT
                item_name,
                unit,
                unit_price,
                purchase_date
            FROM purchases
            WHERE item_name IS NOT NULL
              AND unit_price IS NOT NULL
            ORDER BY purchase_date
        """

        return pd.read_sql_query(query, connection)

    finally:
        connection.close()


st.title("📊 BhaavWatch")
st.subheader("Price Intelligence & Negotiation Engine")

st.info(
    "Reference prices from the existing market CSV are sample data, "
    "not live market quotes. Historical references are calculated "
    "from your own saved purchases."
)

st.divider()

# ---------------- PRICE ANALYSIS ----------------

st.header("Analyze Your Purchase")

col1, col2, col3 = st.columns(3)

with col1:
    item_name = st.text_input(
        "Product name",
        placeholder="Example: Cooking Oil, Apple, Sugar"
    )

with col2:
    purchase_price = st.number_input(
        "Purchase price per unit (₹)",
        min_value=0.0,
        value=0.0,
        step=1.0
    )

with col3:
    unit = st.text_input(
        "Unit",
        value="kg",
        help="Enter the matching unit, such as kg, litre, piece or packet."
    )

reference_price_override = st.number_input(
    "Optional reference price per unit (₹)",
    min_value=0.0,
    value=0.0,
    step=1.0,
    help=(
        "Enter a reference price if you have one. "
        "Leave at zero to use available market or historical data."
    )
)

language = st.selectbox(
    "Negotiation language",
    ["English", "Kannada", "Hindi"]
)

if st.button("Analyze Price", type="primary"):
    if not item_name.strip():
        st.warning("Please enter a product name.")

    elif purchase_price <= 0:
        st.warning("Please enter a purchase price greater than zero.")

    elif not unit.strip():
        st.warning("Please enter the purchase unit.")

    else:
        try:
            result = analyze_purchase(
                item_name=item_name.strip(),
                purchase_price=purchase_price,
                unit=unit.strip(),
                reference_price_override=(
                    reference_price_override
                    if reference_price_override > 0
                    else None
                )
            )

            suggestion = generate_negotiation_suggestion(result)

            st.session_state["latest_price_analysis"] = result
            st.session_state["latest_negotiation"] = suggestion
            st.session_state["latest_negotiation_language"] = language

        except (ValueError, TypeError) as error:
            st.error(f"Could not analyse this purchase: {error}")


# Display the most recent analysis
result = st.session_state.get("latest_price_analysis")
suggestion = st.session_state.get("latest_negotiation")

if result:
    st.divider()
    st.header("Purchase Analysis")

    metric1, metric2, metric3 = st.columns(3)

    metric1.metric(
        "Your Purchase Price",
        f"₹{result['purchase_price']:.2f} / {result['unit']}"
    )

    if result["reference_price"] is not None:
        metric2.metric(
            "Reference Price",
            f"₹{result['reference_price']:.2f} / {result['unit']}"
        )

        metric3.metric(
            "Difference",
            f"₹{result['difference']:.2f}",
            (
                f"{result['percentage']:+.2f}%"
                if result["percentage"] is not None
                else None
            )
        )

        st.caption(
            f"Reference source: {result['reference_source']}"
        )

    else:
        metric2.metric("Reference Price", "Unavailable")
        metric3.metric("Difference", "Unavailable")

        st.info(
            "This product was accepted, but no matching market or "
            "historical reference is available yet. You can enter an "
            "optional reference price above and analyse again."
        )

    st.subheader("Price Verdict")

    if result["verdict"] == "Above reference price":
        st.warning(result["verdict"])
    elif result["verdict"] == "Below reference price":
        st.success(result["verdict"])
    elif result["verdict"] == "Within reference range":
        st.info(result["verdict"])
    else:
        st.warning(result["verdict"])

    st.subheader("Negotiation Suggestion")
    st.write(suggestion["suggestion"])

    if suggestion["target_price"] is not None:
        st.metric(
            "Suggested Target Price",
            f"₹{suggestion['target_price']:.2f} / {result['unit']}"
        )

    st.subheader("Negotiation Phrase")

    phrase = get_negotiation_phrase(
        st.session_state.get(
            "latest_negotiation_language", "English"
        ).lower(),
        suggestion["target_price"]
    )

    st.write(phrase)


# ---------------- DATABASE PRICE HISTORY ----------------

st.divider()
st.header("📈 Price History & Trends")

try:
    history = load_purchase_history()

    if history.empty:
        st.info(
            "No saved purchase records are available for price history yet."
        )

    else:
        history["purchase_date"] = pd.to_datetime(
            history["purchase_date"], errors="coerce"
        )

        history["unit_price"] = pd.to_numeric(
            history["unit_price"], errors="coerce"
        )

        history = history.dropna(
            subset=["item_name", "purchase_date", "unit_price"]
        )

        products = sorted(
            history["item_name"].dropna().unique().tolist(),
            key=lambda value: value.casefold()
        )

        if products:
            selected_item = st.selectbox(
                "Choose product for price history",
                products
            )

            item_history = history[
                history["item_name"].str.casefold()
                == selected_item.casefold()
            ].copy()

            units = sorted(
                item_history["unit"].dropna().unique().tolist()
            )

            if units:
                selected_unit = st.selectbox(
                    "Choose purchase unit",
                    units
                )

                item_history = item_history[
                    item_history["unit"] == selected_unit
                ].sort_values("purchase_date")

                if not item_history.empty:
                    chart = px.line(
                        item_history,
                        x="purchase_date",
                        y="unit_price",
                        markers=True,
                        title=(
                            f"{selected_item.title()} "
                            f"Purchase Price Trend"
                        ),
                        labels={
                            "purchase_date": "Purchase Date",
                            "unit_price": f"Price per {selected_unit} (₹)"
                        }
                    )

                    st.plotly_chart(
                        chart,
                        use_container_width=True
                    )

                    st.subheader("Price Summary")

                    average_price = item_history["unit_price"].mean()
                    highest_price = item_history["unit_price"].max()
                    lowest_price = item_history["unit_price"].min()

                    metric1, metric2, metric3 = st.columns(3)

                    metric1.metric(
                        "Average Purchase Price",
                        f"₹{average_price:.2f}/{selected_unit}"
                    )

                    metric2.metric(
                        "Highest Price",
                        f"₹{highest_price:.2f}/{selected_unit}"
                    )

                    metric3.metric(
                        "Lowest Price",
                        f"₹{lowest_price:.2f}/{selected_unit}"
                    )

                    if len(item_history) >= 2:
                        first_price = item_history["unit_price"].iloc[0]
                        latest_price = item_history["unit_price"].iloc[-1]
                        price_change = latest_price - first_price

                        st.metric(
                            "Change Since First Record",
                            f"₹{price_change:.2f}/{selected_unit}",
                            f"{price_change:+.2f}"
                        )

                    st.subheader("Purchase History")

                    display_history = item_history.copy()

                    display_history["purchase_date"] = (
                        display_history["purchase_date"]
                        .dt.strftime("%d-%m-%Y")
                    )

                    display_history = display_history.rename(
                        columns={
                            "purchase_date": "Date",
                            "item_name": "Product",
                            "unit": "Unit",
                            "unit_price": "Purchase Price (₹)"
                        }
                    )

                    st.dataframe(
                        display_history[
                            ["Date", "Product", "Unit", "Purchase Price (₹)"]
                        ],
                        use_container_width=True,
                        hide_index=True
                    )

                else:
                    st.info("No history is available for this product and unit.")

            else:
                st.info("No purchase units are available for this product.")

        else:
            st.info("No products are available in the purchase database.")

except Exception as error:
    st.error(f"Unable to load price history: {error}")
