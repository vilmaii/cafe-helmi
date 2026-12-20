
import streamlit as st
from src.home import show_home
from src.products import show_products
from src.database import initialize_database, seed_products

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Cafe Helmi | Hallintajärjestelmä",
    page_icon="☕",
    layout="wide",
    initial_sidebar_state="expanded"
)

initialize_database()
seed_products()

# --------------------------------------------------
# BRAND COLORS
# --------------------------------------------------

COLORS = {
    "turquoise": "#789A9D",
    "mint": "#C5E5D8",
    "pink": "#EBC9CE",
    "cream": "#F3EBDD",
    "sage": "#DCE6CE",
    "coffee": "#B99A83",
    "brown": "#76513D",

    # Additional brand colors
    "deep_teal": "#093A3E",
    "soft_pink": "#FFD0FB",
    "fresh_green": "#DAFAD9",
}

# --------------------------------------------------
# CUSTOM CSS
# --------------------------------------------------

st.markdown("""
<style>

/* Main background */
.stApp {
    background-color: #F7F5EF;
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background-color: #CBDDCF;
    border-right: 1px solid #587A74;
}

section[data-testid="stSidebar"] h1 {
    color: #76513D;
}

/* Main content */
.block-container {
    padding-top: 2.5rem;
    padding-bottom: 3rem;
    max-width: 1400px;
}

/* Typography */
h1, h2, h3 {
    color: #76513D !important;
}

p, label {
    color: #62574E;
}

/* Welcome banner */
.welcome-banner {
    background-color: #EBC9CE;
    border: 1.5px solid #093A3E;
    padding: 34px 38px;
    border-radius: 18px;
    margin-bottom: 28px;
}

.welcome-banner h1 {
    color: #76513D !important;
    font-size: 34px;
    margin-bottom: 8px;
}

.welcome-banner p {
    color: #76513D !important;
    font-size: 16px;
    margin-bottom: 0;
}

/* Metric cards */
div[data-testid="stMetric"] {
    background-color: #FFFFFF;
    padding: 20px;
    border-radius: 15px;
    border: 1px solid #093A3E;
}

div[data-testid="stMetricLabel"] {
    color: #76513D;
}

div[data-testid="stMetricValue"] {
    color: #76513D;
}

/* Section cards */
.info-card {
    background-color: #FFFFFF;
    border: 1px solid #093A3E;
    border-radius: 16px;
    padding: 22px;
    margin-bottom: 14px;
}

.info-card h3 {
    margin-top: 0;
    font-size: 19px;
}

.info-card p {
    margin-bottom: 6px;
}

/* Highlight cards */
.highlight-teal {
    background-color: #093A3E;
    color: #FFFFFF;
    border-radius: 16px;
    padding: 22px;
}

.highlight-teal h3,
.highlight-teal p {
    color: #FFFFFF !important;
}

.highlight-pink {
    background-color: #FFD0FB;
    border-radius: 16px;
    padding: 22px;
}

.highlight-green {
    background-color: #DAFAD9;
    border-radius: 16px;
    padding: 22px;
}

/* Special highlight cards */
.campaign-card {
    background-color: #FFD0FB;
    border: 1px solid #093A3E;
    border-radius: 16px;
    padding: 22px;
    margin-bottom: 14px;
}

.reminder-card {
    background-color: #DAFAD9;
    border: 1px solid #093A3E;
    border-radius: 16px;
    padding: 22px;
    margin-bottom: 14px;
}

.campaign-card h3,
.reminder-card h3 {
    color: #76513D;
}

.campaign-card p,
.reminder-card p {
    color: #76513D;
}

/* Sidebar navigation buttons */
section[data-testid="stSidebar"] .stButton > button {
    border-radius: 12px;
    min-height: 50px;
    text-align: left;
    padding: 10px 16px;
    font-size: 15px;
    font-weight: 500;
    transition: all 0.2s ease;
}

/* Inactive buttons */
section[data-testid="stSidebar"] .stButton > button[kind="secondary"] {
    background-color: transparent;
    color: #76513D;
    border: 1px solid transparent;
}

/* Hover */
section[data-testid="stSidebar"] .stButton > button:hover {
    background-color: #B5CCBC;
    color: #60432F;
    border-color: #A3BDAF;
}

/* Active button */
section[data-testid="stSidebar"] .stButton > button[kind="primary"] {
    background-color: #F3EBDD;
    color: #76513D;
    border: 1px solid #F3EBDD;
    font-weight: 600;
}

/* Sidebar headings */
section[data-testid="stSidebar"] h1,
section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] h3 {
    color: #76513D !important;
}

/* Sidebar paragraphs and captions */
section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] [data-testid="stCaptionContainer"] {
    color: #76513D !important;
}



/* Dividers */
hr {
    border-color: #E8E3D9;
}

</style>
""", unsafe_allow_html=True)

# --------------------------------------------------
# SIDEBAR NAVIGATION
# --------------------------------------------------


# --------------------------------------------------
# SIDEBAR NAVIGATION
# --------------------------------------------------

if "current_page" not in st.session_state:
    st.session_state.current_page = "Etusivu"

with st.sidebar:

    # Logo
    st.image("assets/logo.png", width=190)


    st.divider()

    st.markdown("### VALIKKO")

    navigation = [
        "Etusivu",
        "Myynti",
        "Tuotteet",
        "Asiakkaat",
        "Tilaukset",
        "Kampanjat",
        "Analyysit ja oivallukset",
    ]

    for page_name in navigation:

        if st.button(
            page_name,
            key=f"nav_{page_name}",
            use_container_width=True,
            type=(
                "primary"
                if st.session_state.current_page == page_name
                else "secondary"
            )
        ):
            st.session_state.current_page = page_name
            st.rerun()

    st.divider()

    st.caption("Pieniä herkkuja, hyviä hetkiä.")
    st.caption("Cafe Helmi · Hallintajärjestelmä")


# --------------------------------------------------

# --------------------------------------------------
# PAGE CONTENT
# --------------------------------------------------

if st.session_state.current_page == "Etusivu":
    show_home()

elif st.session_state.current_page == "Tuotteet":
    show_products()

else:
    st.title(st.session_state.current_page)

    st.info(
        f"{st.session_state.current_page}-osion "
        "toiminnallisuudet rakennetaan myöhemmin."
    )