
import streamlit as st
from pydantic import ValidationError

from backend.purchase_service import create_purchase


def render_purchase_entry():

    # ---------------- PAGE STYLING ----------------
    st.markdown(
        """
        <style>
        .main-header {
            font-size: 2rem;
            font-weight: 750;
            color: #17324D;
            margin-bottom: 4px;
        }

        .sub-header {
            color: #68788A;
            font-size: 0.95rem;
            margin-bottom: 24px;
        }

        .section-heading {
            color: #17324D;
            font-size: 1.15rem;
            font-weight: 650;
            margin-top: 12px;
            margin-bottom: 10px;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    # ---------------- PAGE HEADER ----------------
    st.markdown(
        '<div class="main-header">Purchase Entry</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="sub-header">'
        'Record purchases accurately and keep your business data organized.'
        '</div>',
        unsafe_allow_html=True,
    )

    # ---------------- SESSION STATE ----------------
    if "purchases" not in st.session_state:
        st.session_state.purchases = []

    # ---------------- PURCHASE FORM ----------------
    st.markdown(
        '<div class="section-heading">Purchase details</div>',
        unsafe_allow_html=True,
    )

    with st.form("purchase_entry_form", clear_on_submit=False):

        col1, col2 = st.columns(2)

        with col1:

            item_name = st.text_input(
                "Item name *",
                placeholder="e.g. Cooking Oil",
            )

            supplier_name = st.text_input(
                "Supplier name *",
                placeholder="e.g. Ramesh Traders",
            )

            quantity = st.number_input(
                "Quantity *",
                min_value=0.01,
                value=1.0,
                step=1.0,
            )

        with col2:

            unit_choice = st.selectbox(
                "Unit *",
                [
                    "kg",
                    "gram",
                    "litre",
                    "ml",
                    "piece",
                    "packet",
                    "box",
                    "dozen",
                    "quintal",
                    "Other",
                ],
            )

            if unit_choice == "Other":

                unit = st.text_input(
                    "Enter unit *",
                    placeholder="e.g. bag",
                )

            else:
                unit = unit_choice

            total_amount = st.number_input(
                "Total purchase amount (₹) *",
                min_value=0.01,
                value=100.0,
                step=10.0,
            )

            purchase_date = st.date_input(
                "Purchase date"
            )

        st.caption("* Required fields")

        submitted = st.form_submit_button(
            "Save purchase",
            type="primary",
            use_container_width=True,
        )

    # ---------------- FORM VALIDATION ----------------
    if submitted:

        # Remove unnecessary spaces
        item_name = item_name.strip()
        supplier_name = supplier_name.strip()
        unit = unit.strip()

        # Check required fields before calling Pydantic
        if not item_name:
            st.error("Please enter an item name.")

        elif not supplier_name:
            st.error("Please enter a supplier name.")

        elif not unit:
            st.error("Please enter a valid unit.")

        elif quantity <= 0:
            st.error("Quantity must be greater than zero.")

        elif total_amount <= 0:
            st.error("Purchase amount must be greater than zero.")

        else:

            purchase_data = {
                "item_name": item_name,
                "supplier_name": supplier_name,
                "quantity": quantity,
                "unit": unit,
                "total_amount": total_amount,
                "purchase_date": purchase_date,
                "source_type": "manual",
                "language": "en",
            }

            try:

                purchase = create_purchase(purchase_data)

                st.session_state.purchases.append(purchase)
                st.session_state.latest_purchase = purchase

                st.success("Purchase recorded successfully!")

            except ValidationError as error:

                for issue in error.errors():
                    field = ".".join(
                        str(part) for part in issue["loc"]
                    )

                    st.error(
                        f"{field}: {issue['msg']}"
                    )

            except (ValueError, TypeError) as error:

                st.error(str(error))

    # ---------------- LATEST PURCHASE ----------------
    latest = st.session_state.get("latest_purchase")

    if latest:

        st.markdown("---")
        st.markdown("### Latest purchase")

        metric1, metric2, metric3 = st.columns(3)

        metric1.metric(
            "Item",
            latest["item_name"],
        )

        metric2.metric(
            "Quantity",
            f'{latest["quantity"]:g} {latest["unit"]}',
        )

        metric3.metric(
            "Unit price",
            f'₹{latest["unit_price"]:,.2f}',
        )

    # ---------------- PURCHASE HISTORY ----------------
    if st.session_state.purchases:

        st.markdown("---")
        st.markdown("### Recent purchases")

        recent_purchases = [
            {
                "Item": p["item_name"],
                "Supplier": p["supplier_name"],
                "Quantity": f'{p["quantity"]:g} {p["unit"]}',
                "Total (₹)": p["total_amount"],
                "Unit price (₹)": p["unit_price"],
                "Date": p["purchase_date"],
            }
            for p in reversed(st.session_state.purchases)
        ]

        st.dataframe(
            recent_purchases,
            use_container_width=True,
            hide_index=True,
        )
