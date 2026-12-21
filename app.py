
import streamlit as st
from src.home import show_home
from src.products import show_products
from src.database import initialize_database, seed_products
from src.orders import show_orders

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

# --------------------------------------------------
# BRAND COLORS
# --------------------------------------------------

COLORS = {
    # Brand colors
    "turquoise": "#82AFB0",
    "mint": "#C5E5D8",
    "blue": "#C9D4EB",
    "pink": "#F3DDE2",
    "sage": "#D8E3DF",
    "deep_teal": "#093A3E",

    # Backgrounds
    "background": "#F7F0EB",
    "sidebar": "#CBDDCF",
    "card": "#FFFFFF",
    "cream": "#F3EBDD",
    "mint_light": "#E3FFF5",

    # Text
    "text": "#333333",
    "text_secondary": "#666666",
    "text_muted": "#888888",

    # Interactions
    "button_hover": "#B5CCBC",
    "button_hover_border": "#A3BDAF",
}

# --------------------------------------------------
# CUSTOM CSS
# --------------------------------------------------

st.markdown("""
<style>

/* Main background */
.stApp {
    background-color: #F7F0EB;
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background-color: #CBDDCF;
    border-right: 1px solid #587A74;
}

section[data-testid="stSidebar"] h1 {
    color: #333333;
}

/* Main content */
.block-container {
    padding-top: 2.5rem;
    padding-bottom: 3rem;
    max-width: 1200px;
}

/* Typography */
h1, h2, h3 {
    color: #333333 !important;
}

p, label {
    color: #666666;
}

/* Welcome banner */
.welcome-banner {
    background-color: #FFF9F5;
    border: 1.5px solid #9C9087;
    padding: 34px 38px;
    border-radius: 18px;
    margin-bottom: 28px;
}

.welcome-banner h1 {
    color: #333333 !important;
    font-size: 34px;
    margin-bottom: 8px;
}

.welcome-banner p {
    color: #555555 !important;
    font-size: 16px;
    margin-bottom: 0;
}


/* Metric cards */
div[data-testid="stMetric"] {
    background-color: #FFFFFF;
    padding: 22px;
    border-radius: 20px;
    border: none;
    box-shadow: 0 4px 18px rgba(80, 65, 55, 0.07);
}

/* White cards */
.info-card {
    background-color: #FFFFFF;
    border: none;
    border-radius: 20px;
    padding: 24px;
    margin-bottom: 18px;
    box-shadow: 0 4px 18px rgba(80, 65, 55, 0.07);
}

/* Mint cards */
.reminder-card {
    background-color: #E3FFF5;
    border: none;
    border-radius: 20px;
    padding: 24px;
    margin-bottom: 18px;
    box-shadow: 0 4px 18px rgba(80, 65, 55, 0.07);
}

/* Yellow accent cards */
.campaign-card {
    background-color: #F0ECCE;
    border: 1px solid #9C9087;
    border-radius: 20px;
    padding: 24px;
    margin-bottom: 18px;
    box-shadow: 0 4px 18px rgba(80, 65, 55, 0.06);
}

/* Home checklist */
div[data-testid="stCheckbox"] label p {
    color: #333333 !important;
    font-size: 15px !important;
    font-weight: 500 !important;
}

div[data-testid="stCheckbox"] label {
    align-items: center;
}

div[data-testid="stVerticalBlockBorderWrapper"] {
    background-color: #FFFFFF;
    border-radius: 18px;
    border: 1px solid #E5EDE8;
    padding: 14px 18px;
    box-shadow: 0 4px 16px rgba(80, 65, 55, 0.05);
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
    color: #333333;
    border: 1px solid transparent;
}

/* Hover */
section[data-testid="stSidebar"] .stButton > button:hover {
    background-color: #B5CCBC;
    color: #333333;
    border-color: #A3BDAF;
}

/* Active button */
section[data-testid="stSidebar"] .stButton > button[kind="primary"] {
    background-color: #F3EBDD;
    color: #333333;
    border: 1px solid #F3EBDD;
    font-weight: 600;
}

/* Sidebar headings */
section[data-testid="stSidebar"] h1,
section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] h3 {
    color: #333333 !important;
}

/* Sidebar paragraphs and captions */
section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] [data-testid="stCaptionContainer"] {
    color: #555555 !important;
}

/* Dividers */
hr {
    border-color: #D8E3DF;
}

section[data-testid="stSidebar"] [data-testid="stImage"] {
    display: flex;
    justify-content: center;
}

/* Main content buttons */
div[data-testid="stMain"] .stButton > button {
    border-radius: 12px;
    min-height: 50px;
    text-align: center;
    padding: 10px 16px;
    font-size: 15px;
    font-weight: 500;
    transition: all 0.2s ease;
    box-shadow: none;
}

/* Normal buttons */
div[data-testid="stMain"] .stButton > button[kind="secondary"] {
    background-color: transparent;
    color: #333333;
    border: 1px solid transparent;
}

/* Hover */
div[data-testid="stMain"] .stButton > button:hover {
    background-color: #B5CCBC;
    color: #333333;
    border-color: #A3BDAF;
}

/* Primary buttons */
div[data-testid="stMain"] .stButton > button[kind="primary"] {
    background-color: #F3EBDD;
    color: #333333;
    border: 1px solid #F3EBDD;
    font-weight: 600;
}

/* Primary button hover */
div[data-testid="stMain"] .stButton > button[kind="primary"]:hover {
    background-color: #B5CCBC;
    border-color: #A3BDAF;
}

</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# SIDEBAR NAVIGATION
# --------------------------------------------------

if "current_page" not in st.session_state:
    st.session_state.current_page = "Etusivu"

with st.sidebar:


    # Logo
    st.image("assets/logo.png", width=300)

    st.divider()

    st.markdown("")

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

    st.markdown(
    """
    <div style="text-align: center; margin-top: 8px;">
        <p style="
            font-family: inherit;
            font-size: 11px;
            font-weight: 400;
            letter-spacing: 0.3px;
            color: #666666;
            margin-top: 0;
        ">
            CAFE HELMI · HALLINTAJÄRJESTELMÄ
        </p>
    </div>
    """,
    unsafe_allow_html=True
)


# --------------------------------------------------
# PAGE CONTENT
# --------------------------------------------------

if st.session_state.current_page == "Etusivu":
    show_home()

elif st.session_state.current_page == "Tuotteet":
    show_products()

elif st.session_state.current_page == "Tilaukset":
    show_orders()

else:
    st.title(st.session_state.current_page)

    st.info(
        f"{st.session_state.current_page}-osion "
        "toiminnallisuudet rakennetaan myöhemmin."
    )
