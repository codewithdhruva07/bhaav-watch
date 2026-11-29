
import streamlit as st
from datetime import date
from pydantic import ValidationError
from streamlit_mic_recorder import speech_to_text

from backend.purchase_service import create_purchase
from backend.voice_processor import parse_purchase_transcript
from backend.bill_reader import extract_text_from_image, parse_bill_text


# ==================================================
# SAVE PURCHASE
# ==================================================

def save_purchase(purchase_data):

    try:
        purchase = create_purchase(purchase_data)

        st.session_state.purchases.append(purchase)
        st.session_state.latest_purchase = purchase

        return True, None

    except ValidationError as error:

        messages = [
            f"{'.'.join(str(part) for part in issue['loc'])}: {issue['msg']}"
            for issue in error.errors()
        ]

        return False, messages

    except (ValueError, TypeError) as error:

        return False, [str(error)]


# ==================================================
# MAIN PURCHASE ENTRY PAGE
# ==================================================

def render_purchase_entry():

    # --------------------------------------------------
    # STYLING
    # --------------------------------------------------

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

        .voice-card, .bill-card {
            background-color: #F3F7FB;
            padding: 18px;
            border-radius: 12px;
            border: 1px solid #DCE6F0;
            margin-bottom: 12px;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    # --------------------------------------------------
    # SESSION STATE
    # --------------------------------------------------

    defaults = {
        "purchases": [],
        "latest_purchase": None,

        "voice_parsed_purchase": None,
        "voice_revision": 0,
        "voice_transcript_input": "",
        "last_mic_transcript": None,
        "mic_revision": 0,
        "voice_reset_pending": False,

        "bill_ocr_text": None,
        "bill_parsed_purchase": None,
        "bill_revision": 0,
    }

    for key, value in defaults.items():

        if key not in st.session_state:
            st.session_state[key] = value

    # Reset voice widgets before creating them.
    if st.session_state.voice_reset_pending:

        st.session_state.voice_transcript_input = ""
        st.session_state.last_mic_transcript = None
        st.session_state.voice_parsed_purchase = None

        st.session_state.voice_reset_pending = False

    # --------------------------------------------------
    # HEADER
    # --------------------------------------------------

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

    # ==================================================
    # 1. VOICE PURCHASE ENTRY
    # ==================================================

    st.markdown(
        '<div class="section-heading">Voice purchase entry</div>',
        unsafe_allow_html=True,
    )

    st.caption(
        "Record your purchase using your microphone or enter "
        "the purchase description manually."
    )

    st.markdown('<div class="voice-card">', unsafe_allow_html=True)

    st.markdown("#### 🎙️ Record your purchase")

    st.caption(
        "Speak clearly in English. Your speech will be converted "
        "into text automatically."
    )

    mic_transcript = speech_to_text(
        language="en-IN",
        start_prompt="🎙️ Start recording",
        stop_prompt="⏹️ Stop recording",
        just_once=True,
        use_container_width=True,
        key=f"purchase_voice_recorder_{st.session_state.mic_revision}",
    )

    st.markdown("</div>", unsafe_allow_html=True)

    if mic_transcript:

        if mic_transcript != st.session_state.last_mic_transcript:

            st.session_state.voice_transcript_input = mic_transcript
            st.session_state.last_mic_transcript = mic_transcript

    transcript = st.text_area(
        "Purchase description",
        placeholder=(
            "Example: I purchased 10 kg cooking oil "
            "from Ramesh Traders for 1500 rupees"
        ),
        key="voice_transcript_input",
        height=90,
    )

    if st.button(
        "Extract purchase details",
        type="primary",
        key="extract_voice_purchase",
        use_container_width=True,
    ):

        if not transcript.strip():

            st.warning("Please record or enter a purchase description first.")

        else:

            parsed = parse_purchase_transcript(
                transcript,
                language="en",
            )

            st.session_state.voice_parsed_purchase = parsed
            st.session_state.voice_revision += 1

            st.rerun()

    # --------------------------------------------------
    # VOICE REVIEW
    # --------------------------------------------------

    parsed = st.session_state.voice_parsed_purchase

    if parsed:

        st.markdown("---")
        st.markdown("### Review voice purchase details")

        st.warning(
            "Please verify the extracted information before saving."
        )

        if parsed["missing_fields"]:

            st.info(
                "Information still needed: "
                + ", ".join(parsed["missing_fields"])
            )

        revision = st.session_state.voice_revision

        with st.form(f"voice_review_form_{revision}"):

            col1, col2 = st.columns(2)

            with col1:

                voice_item = st.text_input(
                    "Item name *",
                    value=parsed.get("item_name") or "",
                    key=f"voice_item_{revision}",
                )

                voice_supplier = st.text_input(
                    "Supplier name *",
                    value=parsed.get("supplier_name") or "",
                    key=f"voice_supplier_{revision}",
                )

                voice_quantity = st.number_input(
                    "Quantity *",
                    min_value=0.0,
                    value=float(parsed.get("quantity") or 0.0),
                    step=1.0,
                    key=f"voice_quantity_{revision}",
                )

            with col2:

                voice_unit = st.text_input(
                    "Unit *",
                    value=parsed.get("unit") or "",
                    key=f"voice_unit_{revision}",
                )

                voice_amount = st.number_input(
                    "Total purchase amount (₹) *",
                    min_value=0.0,
                    value=float(parsed.get("total_amount") or 0.0),
                    step=10.0,
                    key=f"voice_amount_{revision}",
                )

                voice_date = st.date_input(
                    "Purchase date",
                    key=f"voice_date_{revision}",
                )

            st.caption("* Required fields")

            voice_submitted = st.form_submit_button(
                "Confirm and save purchase",
                type="primary",
                use_container_width=True,
            )

        if voice_submitted:

            if not voice_item.strip():

                st.error("Please enter an item name.")

            elif not voice_supplier.strip():

                st.error("Please enter a supplier name.")

            elif not voice_unit.strip():

                st.error("Please enter a valid unit.")

            elif voice_quantity <= 0:

                st.error("Quantity must be greater than zero.")

            elif voice_amount <= 0:

                st.error("Purchase amount must be greater than zero.")

            else:

                purchase_data = {
                    "item_name": voice_item.strip(),
                    "supplier_name": voice_supplier.strip(),
                    "quantity": voice_quantity,
                    "unit": voice_unit.strip(),
                    "total_amount": voice_amount,
                    "purchase_date": voice_date,
                    "source_type": "voice",
                    "language": parsed.get("language", "en"),
                }

                success, errors = save_purchase(purchase_data)

                if success:

                    st.session_state.voice_reset_pending = True
                    st.session_state.mic_revision += 1

                    st.success("Voice purchase saved successfully!")
                    st.rerun()

                else:

                    for error in errors:
                        st.error(error)

    # ==================================================
    # 2. BILL IMAGE SCANNING
    # ==================================================

    st.markdown("---")

    st.markdown(
        '<div class="section-heading">Bill image scanning</div>',
        unsafe_allow_html=True,
    )

    st.caption(
        "Upload a purchase bill. Bhaav Watch will read the bill "
        "and identify the purchase details automatically."
    )

    st.markdown('<div class="bill-card">', unsafe_allow_html=True)

    st.markdown("#### 🧾 Upload your purchase bill")

    bill_revision = st.session_state.bill_revision

    uploaded_bill = st.file_uploader(
        "Choose a bill image",
        type=["png", "jpg", "jpeg"],
        key=f"bill_upload_{bill_revision}",
    )

    if st.button(
        "Scan bill and extract details",
        type="primary",
        use_container_width=True,
        key=f"scan_bill_{bill_revision}",
    ):

        if uploaded_bill is None:

            st.warning("Please upload a bill image first.")

        else:

            try:

                uploaded_bill.seek(0)

                with st.spinner("Reading bill and extracting information..."):

                    extracted_text = extract_text_from_image(uploaded_bill)

                    if extracted_text:

                        parsed_bill = parse_bill_text(extracted_text)

                        st.session_state.bill_ocr_text = extracted_text
                        st.session_state.bill_parsed_purchase = parsed_bill

                        # IMPORTANT:
                        # Generate fresh widget keys after every scan.
                        st.session_state.bill_revision += 1

                        st.rerun()

                    else:

                        st.warning(
                            "No readable text found. "
                            "Please upload a clearer bill image."
                        )

            except Exception as error:

                st.error(f"Bill scanning failed: {error}")

    st.markdown("</div>", unsafe_allow_html=True)

    # ==================================================
    # 3. BILL EXTRACTION REVIEW
    # ==================================================

    bill_parsed = st.session_state.bill_parsed_purchase

    if bill_parsed:

        st.markdown("---")
        st.markdown("### Recognized bill information")

        st.text_area(
            "Original text extracted from your bill",
            value=st.session_state.bill_ocr_text or "",
            height=140,
            disabled=True,
            key=f"bill_ocr_display_{st.session_state.bill_revision}",
        )

        # Temporary diagnostic preview.
        with st.expander("View automatically extracted field values"):

            st.json(bill_parsed)

        st.markdown("### Review extracted purchase details")

        st.success(
            "The extracted values are ready for review. "
            "Correct any mistakes before saving."
        )

        if bill_parsed.get("missing_fields"):

            st.warning(
                "Could not identify: "
                + ", ".join(bill_parsed["missing_fields"])
            )

        if bill_parsed.get("purchase_date") is None:

            st.info(
                "The bill date was not recognized. "
                "Please select the correct date manually."
            )

        revision = st.session_state.bill_revision

        with st.form(f"bill_review_form_{revision}"):

            bill_col1, bill_col2 = st.columns(2)

            with bill_col1:

                bill_item = st.text_input(
                    "Item name *",
                    value=bill_parsed.get("item_name") or "",
                    key=f"bill_item_{revision}",
                )

                bill_supplier = st.text_input(
                    "Supplier name *",
                    value=bill_parsed.get("supplier_name") or "",
                    key=f"bill_supplier_{revision}",
                )

                bill_quantity = st.number_input(
                    "Quantity *",
                    min_value=0.0,
                    value=float(bill_parsed.get("quantity") or 0.0),
                    step=1.0,
                    key=f"bill_quantity_{revision}",
                )

            with bill_col2:

                bill_unit = st.text_input(
                    "Unit *",
                    value=bill_parsed.get("unit") or "",
                    key=f"bill_unit_{revision}",
                )

                bill_amount = st.number_input(
                    "Total purchase amount (₹) *",
                    min_value=0.0,
                    value=float(bill_parsed.get("total_amount") or 0.0),
                    step=10.0,
                    key=f"bill_amount_{revision}",
                )

                bill_date = st.date_input(
                    "Purchase date",
                    value=bill_parsed.get("purchase_date") or date.today(),
                    key=f"bill_date_{revision}",
                )

            st.caption(
                "* Required fields. All extracted information can be edited."
            )

            bill_submitted = st.form_submit_button(
                "Verify and save bill purchase",
                type="primary",
                use_container_width=True,
            )

        if bill_submitted:

            if not bill_item.strip():

                st.error("Please enter an item name.")

            elif not bill_supplier.strip():

                st.error("Please enter a supplier name.")

            elif not bill_unit.strip():

                st.error("Please enter a valid unit.")

            elif bill_quantity <= 0:

                st.error("Quantity must be greater than zero.")

            elif bill_amount <= 0:

                st.error("Purchase amount must be greater than zero.")

            else:

                bill_purchase_data = {
                    "item_name": bill_item.strip(),
                    "supplier_name": bill_supplier.strip(),
                    "quantity": bill_quantity,
                    "unit": bill_unit.strip(),
                    "total_amount": bill_amount,
                    "purchase_date": bill_date,
                    "source_type": "bill",
                    "language": "en",
                }

                success, errors = save_purchase(bill_purchase_data)

                if success:

                    st.session_state.bill_ocr_text = None
                    st.session_state.bill_parsed_purchase = None
                    st.session_state.bill_revision += 1

                    st.success("Bill purchase saved successfully!")
                    st.rerun()

                else:

                    for error in errors:
                        st.error(error)

    # ==================================================
    # 4. MANUAL PURCHASE ENTRY
    # ==================================================

    st.markdown("---")

    st.markdown(
        '<div class="section-heading">Manual purchase entry</div>',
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

            purchase_date = st.date_input("Purchase date")

        st.caption("* Required fields")

        submitted = st.form_submit_button(
            "Save purchase",
            type="primary",
            use_container_width=True,
        )

    if submitted:

        item_name = item_name.strip()
        supplier_name = supplier_name.strip()
        unit = unit.strip()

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

            success, errors = save_purchase(purchase_data)

            if success:

                st.success("Purchase recorded successfully!")
                st.rerun()

            else:

                for error in errors:
                    st.error(error)

    # ==================================================
    # 5. LATEST PURCHASE
    # ==================================================

    latest = st.session_state.latest_purchase

    if latest:

        st.markdown("---")
        st.markdown("### Latest purchase")

        metric1, metric2, metric3 = st.columns(3)

        metric1.metric("Item", latest["item_name"])

        metric2.metric(
            "Quantity",
            f'{latest["quantity"]:g} {latest["unit"]}',
        )

        metric3.metric(
            "Unit price",
            f'₹{latest["unit_price"]:,.2f}',
        )

    # ==================================================
    # 6. PURCHASE HISTORY
    # ==================================================

    if st.session_state.purchases:

        st.markdown("---")
        st.markdown("### Recent purchases")

        recent_purchases = [
            {
                "Item": purchase["item_name"],
                "Supplier": purchase["supplier_name"],
                "Quantity": (
                    f'{purchase["quantity"]:g} {purchase["unit"]}'
                ),
                "Total (₹)": purchase["total_amount"],
                "Unit price (₹)": purchase["unit_price"],
                "Date": purchase["purchase_date"],
                "Source": purchase["source_type"],
            }
            for purchase in reversed(st.session_state.purchases)
        ]

        st.dataframe(
            recent_purchases,
            use_container_width=True,
            hide_index=True,
        )
