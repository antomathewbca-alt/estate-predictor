
import json
import pandas as pd
import streamlit as st


from pathlib import Path
import base64

from modules.auth import (
    init_users_db,
    show_login,
    logout
)

from modules.dashboard import show_dashboard

from modules.predictor import (
    load_model,
    predict_price
)

from modules.nearby import get_nearby_places

from modules.history import (
    init_db,
    save_prediction,
    read_history
)

from modules.paths import (
    HOUSE_DATA,
    PLACES_DATA,
    METRICS_PATH
)


# =====================================
# PAGE CONFIGURATION
# =====================================

st.set_page_config(
    page_title="EstateAI",
    page_icon="🏠",
    layout="wide",
    initial_sidebar_state="expanded"
)

BASE_DIR = Path(__file__).resolve().parent


# =====================================
# LOAD EXTERNAL CSS
# =====================================

def load_css():

    css_path = (
        BASE_DIR / "assets" / "style.css"
    )

    if css_path.exists():

        st.markdown(
            f"<style>{css_path.read_text(encoding='utf-8')}</style>",
            unsafe_allow_html=True
        )


load_css()

# =====================================
# BACKGROUND IMAGE
# =====================================

def set_background():

    image_path = BASE_DIR / "assets" / "background.png"

    if image_path.exists():

        encoded = base64.b64encode(
            image_path.read_bytes()
        ).decode()

        st.markdown(
            f"""
            <style>
            .stApp {{
                background-image:
                    linear-gradient(
                        rgba(255,255,255,0.85),
                        rgba(255,255,255,0.85)
                    ),
                    url("data:image/jpeg;base64,{encoded}");

                background-size: cover;
                background-position: center;
                background-repeat: no-repeat;
                background-attachment: fixed;
            }}
            </style>
            """,
            unsafe_allow_html=True
        )

set_background()


# =====================================
# AUTHENTICATION
# =====================================

init_users_db()
init_db()

if "user" not in st.session_state:

    st.session_state["user"] = None


if st.session_state["user"] is None:

    show_login()
    st.stop()


user = st.session_state["user"]


# =====================================
# LOAD DATA AND MODEL
# =====================================

@st.cache_resource
def get_model():

    return load_model()


@st.cache_data
def get_data():

    return pd.read_csv(HOUSE_DATA)


try:

    df = get_data()
    model = get_model()

except Exception as error:

    st.error(str(error))
    st.stop()


# =====================================
# SIDEBAR
# =====================================

logo_path = (
    BASE_DIR / "assets" / "logo.png"
)

if logo_path.exists():

    st.sidebar.image(
        str(logo_path),
        width=100
    )

st.sidebar.title("EstateAI")

st.sidebar.write(
    "Welcome, " + user["name"]
)

st.sidebar.caption(user["email"])

st.sidebar.divider()

page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Price Prediction",
        "Nearby Places",
        "Prediction History",
        "Model Performance",
        "My Profile",
        "About Project"
    ]
)

st.sidebar.divider()

st.sidebar.button(
    "Logout",
    on_click=logout
)


# =====================================
# DASHBOARD
# =====================================

if page == "Dashboard":

    show_dashboard()


# =====================================
# PRICE PREDICTION
# =====================================

elif page == "Price Prediction":

    st.title("🏠 House Price Prediction")

    st.write(
        "Enter your property details below."
    )

    col1, col2 = st.columns(2)

    with col1:

        state = st.selectbox(
            "Region",
            sorted(
                df["state"].dropna().unique()
            )
        )

    with col2:

        locations = sorted(
            df[df["state"] == state]
            ["location"].dropna().unique()
        )

        location = st.selectbox(
            "Location",
            locations,
            key=f"location_{state}"
        )

    with st.form("prediction_form"):

        col1, col2 = st.columns(2)

        with col1:

            area_type = st.selectbox(
                "Area Type",
                sorted(
                    df["area_type"]
                    .dropna().unique()
                )
            )

            sqft = st.number_input(
                "Total Square Feet",
                min_value=420,
                max_value=6500,
                value=1200
            )

        with col2:

            bhk = st.number_input(
                "Bedrooms (BHK)",
                1, 5, 2
            )

            bath = st.number_input(
                "Bathrooms",
                1, 6, 2
            )

        balcony = st.number_input(
            "Balconies",
            0, 4, 1
        )

        predict = st.form_submit_button(
            "Predict Property Price"
        )

    if predict:

        try:

            price = predict_price(
                model,
                state,
                location,
                area_type,
                sqft,
                bhk,
                bath,
                balcony
            )

            save_prediction(
                state,
                location,
                area_type,
                sqft,
                bhk,
                bath,
                balcony,
                price,
                user_id=user["id"]
            )

            st.success(
                "Prediction completed successfully!"
            )

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Estimated Price",
                f"₹{price:,.2f} Lakh"
            )

            col2.metric(
                "Total Price",
                f"₹{price * 100000:,.0f}"
            )

            col3.metric(
                "Price per Sq.ft",
                f"₹{price * 100000 / sqft:,.0f}"
            )

            st.balloons()

        except Exception as error:

            st.error(str(error))

    st.caption(
        "Educational estimate based on synthetic data."
    )


# =====================================
# NEARBY PLACES
# =====================================

elif page == "Nearby Places":

    st.title("📍 Explore Nearby Places")

    state = st.selectbox(
        "Region",
        sorted(
            df["state"].dropna().unique()
        )
    )

    location = st.selectbox(
        "Property Location",
        sorted(
            df[df["state"] == state]
            ["location"].dropna().unique()
        )
    )

    places_df = pd.read_csv(PLACES_DATA)

    categories = ["All"] + sorted(
        places_df["category"]
        .dropna().unique().tolist()
    )

    category = st.selectbox(
        "Facility Category",
        categories
    )

    radius = st.slider(
        "Search Radius (km)",
        1, 50, 10
    )

    if st.button("Search Nearby Facilities"):

        try:

            places = get_nearby_places(
                state,
                location,
                category,
                radius
            )

            if places.empty:

                st.warning(
                    "No nearby facilities found."
                )

            else:

                st.metric(
                    "Facilities Found",
                    len(places)
                )

                st.map(
                    places[[
                        "latitude",
                        "longitude"
                    ]]
                )

                st.dataframe(
                    places[[
                        "name",
                        "category",
                        "distance_km"
                    ]],
                    use_container_width=True
                )

        except Exception as error:

            st.error(str(error))

    st.caption(
        "Distances are approximate straight-line "
        "distances, not road travel distances."
    )


# =====================================
# PERSONAL PREDICTION HISTORY
# =====================================

elif page == "Prediction History":

    st.title("📋 My Prediction History")

    history = read_history(user["id"])

    if history.empty:

        st.info(
            "You have no previous predictions."
        )

    else:

        col1, col2 = st.columns(2)

        col1.metric(
            "Total Predictions",
            len(history)
        )

        col2.metric(
            "Average Predicted Price",
            f"₹{history['predicted_price'].mean():.2f} L"
        )

        st.dataframe(
            history.drop(columns=["user_id"]),
            use_container_width=True
        )

        st.download_button(
            "Download My History",
            history.drop(
                columns=["user_id"]
            ).to_csv(index=False),
            file_name="my_predictions.csv",
            mime="text/csv"
        )


# =====================================
# MODEL PERFORMANCE
# =====================================

elif page == "Model Performance":

    st.title("📊 Machine Learning Performance")

    if METRICS_PATH.exists():

        with open(METRICS_PATH) as file:

            metrics = json.load(file)

        st.subheader(
            metrics["best_model"]
        )

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "MAE",
            f'{metrics["mae"]:.2f}'
        )

        col2.metric(
            "RMSE",
            f'{metrics["rmse"]:.2f}'
        )

        col3.metric(
            "R² Score",
            f'{metrics["r2"]:.3f}'
        )

        comparison = pd.DataFrame(
            metrics["model_comparison"]
        ).T

        st.bar_chart(
            comparison["validation_mae"]
        )

        st.caption(
            "Lower validation MAE is better."
        )

    else:

        st.warning("Train the model first.")


# =====================================
# USER PROFILE
# =====================================

elif page == "My Profile":

    st.title("👤 My Profile")

    st.write("Full Name:", user["name"])

    st.write("Email:", user["email"])

    st.write("Account ID:", user["id"])

    history = read_history(user["id"])

    st.metric(
        "My Total Predictions",
        len(history)
    )


# =====================================
# ABOUT PROJECT
# =====================================

elif page == "About Project":

    st.title("About EstateAI")

    st.write("""
    EstateAI is a House Price Prediction system
    developed as a BCA Artificial Intelligence project.

    Main features:

    - Machine learning property valuation
    - Secure password hashing
    - User registration and login
    - Personal prediction history
    - Nearby facility analysis
    - Model performance dashboard
    - Interactive maps

    Technologies:

    Python, Streamlit, Scikit-learn,
    Pandas and SQLite.
    """)

    st.warning(
        "The project uses synthetic housing data "
        "and approximate geographic coordinates."
    )


# =====================================
# FOOTER
# =====================================

st.markdown(
    """
    <div class="footer">
        EstateAI | House Price Prediction System
        | BCA AI Project
    </div>
    """,
    unsafe_allow_html=True
)
