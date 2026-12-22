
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

COLORS = {
    # Brand colors
    "turquoise": "#C5DEDC",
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

    # Buttons
    "button": "#F3EBDD",
    "button_hover": "#D8E3DF",
    "button_hover_border": "#CBDDCF",
}

# --------------------------------------------------
# CUSTOM CSS
# --------------------------------------------------

st.markdown("""
<style>

/* ==================================================
   GENERAL LAYOUT
================================================== */

/* Main background */
.stApp {
    background-color: #F7F0EB;
}

/* Main content width and spacing */
.block-container {
    padding-top: 2.5rem;
    padding-bottom: 3rem;
    max-width: 1200px;
}

/* ==================================================
   TYPOGRAPHY
================================================== */

h1, h2, h3 {
    color: #333333 !important;
}

p, label {
    color: #666666;
}

/* ==================================================
   SIDEBAR
   Näitä sääntöjä ei muuteta.
================================================== */

section[data-testid="stSidebar"] {
    background-color: #CBDDCF;
    border-right: 1px solid #587A74;
}

section[data-testid="stSidebar"] h1,
section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] h3 {
    color: #333333 !important;
}

section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] [data-testid="stCaptionContainer"] {
    color: #555555 !important;
}

section[data-testid="stSidebar"] [data-testid="stImage"] {
    display: flex;
    justify-content: center;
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

/* Inactive navigation buttons */
section[data-testid="stSidebar"] .stButton > button[kind="secondary"] {
    background-color: transparent;
    color: #333333;
    border: 1px solid transparent;
}

/* Active navigation button */
section[data-testid="stSidebar"] .stButton > button[kind="primary"] {
    background-color: #F3EBDD;
    color: #333333;
    border: 1px solid #F3EBDD;
    font-weight: 600;
}

/* Navigation hover */
section[data-testid="stSidebar"] .stButton > button:hover {
    background-color: #B5CCBC;
    color: #333333;
    border-color: #A3BDAF;
}

/* ==================================================
   MAIN CONTENT BUTTONS
================================================== */

.stApp [data-testid="stMain"] .stButton button {
    border-radius: 12px !important;
    min-height: 46px;
    padding: 10px 16px;
    font-size: 15px;
    font-weight: 500;
    color: #333333 !important;
    box-shadow: none !important;
    transition: all 0.2s ease;
}

/* Normal buttons */
.stApp [data-testid="stMain"] .stButton button[kind="secondary"] {
    background-color: #CBDDCF !important;
    border: 1px solid #CBDDCF !important;
}

/* Päätoimintopainikkeet */
.stApp [data-testid="stMain"] .stButton button[kind="primary"] {
    background-color: #C5DEDC !important;
    border: 1px solid #C5DEDC !important;
    color: #333333 !important;
    font-weight: 600;
    transition: all 0.2s ease;
}

/* Hover*/
.stApp [data-testid="stMain"] .stButton button[kind="primary"]:hover {
    background-color: #D8E3DF !important;
    border: 1.5px solid #A3BDAF !important;
    color: #333333 !important;
}


/* ==================================================
   FORM FIELDS
================================================== */

/* Text inputs and number inputs */
.stApp [data-testid="stMain"] [data-testid="stTextInput"] input,
.stApp [data-testid="stMain"] [data-testid="stNumberInput"] input {
    background-color: #FFFFFF !important;
    color: #333333 !important;
}

/* Text area */
.stApp [data-testid="stMain"] [data-testid="stTextArea"] textarea {
    background-color: #FFFFFF !important;
    color: #333333 !important;
}

/* Date and time inputs */
.stApp [data-testid="stMain"] [data-testid="stDateInput"] input,
.stApp [data-testid="stMain"] [data-testid="stTimeInput"] input {
    background-color: #FFFFFF !important;
    color: #333333 !important;
}

/* ==================================================
   SELECTBOX – WHITE SELECTED FIELD
================================================== */

div[data-baseweb="select"] > div {
    background: #FFFFFF !important;
    background-color: #FFFFFF !important;
    border: 1px solid #D8E3DF !important;
    box-shadow: none !important;
}

/* Text inside selected field */
div[data-baseweb="select"] span {
    color: #333333 !important;
}

/* Dropdown arrow */
div[data-baseweb="select"] svg {
    color: #666666 !important;
    fill: #666666 !important;
}

/* Dropdown menu */
[data-baseweb="popover"] [role="listbox"] {
    background-color: #FFFFFF !important;
}

/* Dropdown options */
[data-baseweb="popover"] [role="option"] {
    background-color: #FFFFFF !important;
    color: #333333 !important;
}

/* Dropdown hover */
[data-baseweb="popover"] [role="option"]:hover {
    background-color: #F7F0EB !important;
}

/* ==================================================
   CARDS
================================================== */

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

/* Order list cards */
.stApp [class*="st-key-order_card_"] {
    background-color: rgba(255, 255, 255, 0.5) !important;
    border-radius: 12px !important;
    padding: 4px 10px !important;
    margin-bottom: 8px !important;
    box-shadow: 0 2px 8px rgba(80, 65, 55, 0.04) !important;
}

/* Remove visible border from order cards */
.stApp [class*="st-key-order_card_"] [data-testid="stVerticalBlockBorderWrapper"] {
    border: none !important;
    background-color: transparent !important;
    box-shadow: none !important;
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

/* Campaign cards */
.campaign-card {
    background-color: #F0ECCE;
    border: 1px solid #9C9087;
    border-radius: 20px;
    padding: 24px;
    margin-bottom: 18px;
    box-shadow: 0 4px 18px rgba(80, 65, 55, 0.06);
}

/* ==================================================
   CHECKLIST AND DIVIDERS
================================================== */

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

hr {
    border-color: #D8E3DF;
}

/* Kakun kokovalintojen oma tyyli */
.stApp [data-testid="stMain"] div[class*="st-key-size_"] button {
    border-radius: 12px !important;
    min-height: 65px !important;
    transition: all 0.2s ease;
}

/* Valittu kakun koko */
.stApp [data-testid="stMain"] div[class*="st-key-variant_button_"] button[kind="primary"] {
    background-color: #E6F0F0 !important;
    border: 2px solid #C5E5D8 !important;
    color: #333333 !important;
    font-weight: 600 !important;
}

/* Valitsemattomat koot */
.stApp [data-testid="stMain"] div[class*="st-key-variant_button_"] button[kind="secondary"] {
    background-color: #FFFFFF !important;
    border: 1px solid #D8E3DF !important;
    color: #333333 !important;
}

/* Hiiren osoitin valinnan päällä */
.stApp [data-testid="stMain"] div[class*="st-key-variant_button_"] button:hover {
    background-color: #D8E3DF !important;
    border-color: #A3BDAF !important;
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
