
import streamlit as st
from datetime import datetime
from src.components import section_title, info_card, campaign_card


def show_home():

    # Päivän tervehdys
    current_hour = datetime.now().hour

    if current_hour < 11:
        greeting = "Huomenta, ihana päivä alkaa!"
    elif current_hour < 17:
        greeting = "Hei, ihanaa iltapäivää!"
    else:
        greeting = "Mukavaa iltaa Cafe Helmistä!"

    weekdays = [
        "maanantai", "tiistai", "keskiviikko",
        "torstai", "perjantai", "lauantai", "sunnuntai"
    ]

    today = datetime.now()
    weekday = weekdays[today.weekday()]
    date_text = today.strftime("%d.%m.%Y")

    # Tervetulobanneri
    st.markdown(
        f"""
        <div class="welcome-banner">
            <p><b>CAFE HELMI · {weekday.upper()} {date_text}</b></p>
            <h1>{greeting}</h1>
            <p>Tänään tehdään pieniä herkkuja ja suuria iloja.</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    # Päivän yhteenveto
    section_title(
    "Päivän tilanne ☀️",
    "Pieni katsaus siihen, miten kahvilapäivä on lähtenyt käyntiin."
)

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("Myynti tänään", "486,50 €", "+8,2 %")

    with col2:
        st.metric("Myyntitapahtumat", "42", "+5")

    with col3:
        st.metric("Keskiostos", "11,58 €")

    with col4:
        st.metric("Aktiiviset tilaukset", "6")

    st.divider()

    # Päivän nostot
    left, right = st.columns([1.2, 1])

    with left:
        section_title("✨ Päivän pieni ilo")

        st.markdown(
            """
            <div class="highlight-green">
                <p><b>TÄNÄÄN SUOSITUIN HERKKU</b></p>
                <h2>Korvapuusti</h2>
                <p>Asiakkaiden suosikki on jälleen löytänyt
                tiensä vitriinistä!</p>
            </div>
            """,
            unsafe_allow_html=True
        )

    with right:
        section_title("🎂 Tulevat kakkutilaukset")

        st.markdown(
            """
            <div class="info-card">
                <h3>15.00 · Mansikkakakku</h3>
                <p>12 henkilölle</p>
                <hr>
                <h3>16.30 · Suklaakakku</h3>
                <p>10 henkilölle</p>
                <hr>
                <h3>Huomenna · Vadelmakakku</h3>
                <p>15 henkilölle</p>
            </div>
            """,
            unsafe_allow_html=True
        )

    st.write("")

    # Kampanjanosto
    st.subheader("💗 Kahvilassa tapahtuu")

    campaign_card(
    "Iced Coffee Days",
    "Kaikki jääkahvit -15 % kampanjan ajan."
)

    st.divider()

    st.caption(
        "Huom. Näkymän luvut ja tuotetiedot ovat kuvitteellisia demotietoja."
    )
