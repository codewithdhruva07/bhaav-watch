
import streamlit as st

from frontend.purchase_entry import render_purchase_entry


st.set_page_config(
    page_title="Bhaav Watch | Purchase Manager",
    page_icon="🧾",
    layout="wide",
    initial_sidebar_state="collapsed",
)

render_purchase_entry()
