
import streamlit as st
import pandas as pd
import json

from pathlib import Path
from html import escape

BASE_DIR = Path(__file__).resolve().parents[1]


def show_dashboard():

    user = st.session_state.get("user")

    if not user:
        st.stop()

    name = escape(user["name"])

    st.markdown(
        f"""
        <div class="welcome-banner">
            <h1>Welcome, {name}!</h1>
            <p>Explore smarter property valuation
            with EstateAI.</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    house_path = (
        BASE_DIR / "dataset" /
        "Real_Estate_House_Data.csv"
    )

    places_path = (
        BASE_DIR / "dataset" /
        "nearby_places.csv"
    )

    df = pd.read_csv(house_path)
    places = pd.read_csv(places_path)

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Property Records",
        f"{len(df):,}"
    )

    col2.metric(
        "Regions",
        df["state"].nunique()
    )

    col3.metric(
        "Locations",
        df[["state", "location"]]
        .drop_duplicates().shape[0]
    )

    col4.metric(
        "Nearby Facilities",
        len(places)
    )

    st.divider()

    left, right = st.columns(2)

    with left:

        st.subheader("Average Property Price")

        average_price = df.groupby(
            "state"
        )["price"].mean()

        st.bar_chart(average_price)

        st.caption("Average price in lakh INR")

    with right:

        st.subheader("Properties by Region")

        property_count = df[
            "state"
        ].value_counts()

        st.bar_chart(property_count)

    st.divider()

    st.subheader("Machine Learning Performance")

    metrics_path = (
        BASE_DIR / "models" / "metrics.json"
    )

    if metrics_path.exists():

        with open(metrics_path) as file:
            metrics = json.load(file)

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Best Model",
            metrics.get("best_model", "Unknown")
        )

        col2.metric(
            "R² Score",
            f"{metrics.get('r2', 0):.3f}"
        )

        col3.metric(
            "MAE",
            f"{metrics.get('mae', 0):.2f} L"
        )

    st.info(
        "Select Price Prediction from the sidebar "
        "to estimate a property value."
    )

    st.caption(
        "Statistics are based on synthetic "
        "educational datasets."
    )
