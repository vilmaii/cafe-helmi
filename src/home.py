
import streamlit as st
from pathlib import Path
import base64
from datetime import datetime


def show_home():

    # --------------------------------------------------
    # PÄIVÄMÄÄRÄ JA TERVEHDYS
    # --------------------------------------------------

    now = datetime.now()

    weekdays = [
        "maanantai", "tiistai", "keskiviikko",
        "torstai", "perjantai", "lauantai", "sunnuntai"
    ]

    weekday = weekdays[now.weekday()]
    date_text = now.strftime("%d.%m.%Y")

    if now.hour < 11:
        greeting = "Huomenta!"
        subtitle = "Uusi päivä, tuoreet herkut ja hyvät kohtaamiset."
    elif now.hour < 17:
        greeting = "Ihanaa päivää!"
        subtitle = "Pidetään huolta siitä, että jokainen hetki maistuu hyvältä."
    else:
        greeting = "Mukavaa iltaa!"
        subtitle = "Kiitos tämän päivän pienistä ja suurista onnistumisista."

    heart_path = Path("assets/heart.svg")
    heart_base64 = base64.b64encode(
        heart_path.read_bytes()
    ).decode("utf-8")

    # --------------------------------------------------
    # TERVETULOA
    # --------------------------------------------------

    st.html(f"""
        <style>
            .home-hero {{
                background: linear-gradient(110deg, #FFF9F5 0%, #F3E9E5 100%);
                border-radius: 24px;
                padding: 32px 38px;
                margin-bottom: 26px;
                display: flex;
                align-items: center;
                justify-content: space-between;
                gap: 24px;
                box-shadow: 0 8px 26px rgba(80, 65, 55, 0.06);
            }}

            .home-hero .eyebrow {{
                color: #7A8980;
                font-size: 11px;
                font-weight: 700;
                letter-spacing: 2px;
                margin-bottom: 12px;
            }}

            .home-hero h1 {{
                color: #333333;
                font-size: 38px;
                margin: 0 0 8px 0;
                font-weight: 650;
            }}

            .home-hero .subtitle {{
                color: #68635F;
                font-size: 15px;
                margin: 0;
            }}

            .home-hero img {{
                width: 112px;
                height: 112px;
                object-fit: contain;
                flex-shrink: 0;
            }}

            .home-section-label {{
                color: #75867C;
                font-size: 11px;
                font-weight: 700;
                letter-spacing: 1.8px;
                margin: 0 0 12px 0;
            }}

            .home-panel {{
                background: #FFFFFF;
                border-radius: 20px;
                padding: 23px;
                box-shadow: 0 6px 22px rgba(80, 65, 55, 0.055);
                margin-bottom: 18px;
            }}

            .home-panel h3 {{
                color: #333333;
                font-size: 19px;
                margin: 0 0 5px 0;
            }}

            .home-muted {{
                color: #88817C;
                font-size: 13px;
                margin: 0;
            }}

            .home-stat {{
                background: #E3FFF5;
                border-radius: 17px;
                padding: 17px 19px;
                height: 100%;
            }}

            .home-stat.pink {{
                background: #F8E9EC;
            }}

            .home-stat.blue {{
                background: #E9EEF8;
            }}

            .home-stat .number {{
                color: #333333;
                font-size: 27px;
                font-weight: 700;
                margin: 5px 0 2px 0;
            }}

            .home-stat .label {{
                color: #696966;
                font-size: 12px;
                margin: 0;
            }}

            .order-row {{
                display: flex;
                justify-content: space-between;
                align-items: center;
                gap: 12px;
                padding: 14px 0;
                border-bottom: 1px solid #F0EFEC;
            }}

            .order-row:last-child {{
                border-bottom: none;
                padding-bottom: 0;
            }}

            .order-name {{
                color: #333333;
                font-weight: 600;
                font-size: 14px;
                margin-bottom: 4px;
            }}

            .order-detail {{
                color: #88817C;
                font-size: 12px;
            }}

            .order-status {{
                font-size: 11px;
                font-weight: 600;
                padding: 6px 10px;
                border-radius: 20px;
                white-space: nowrap;
            }}

            .status-ready {{
                background: #E3FFF5;
                color: #477363;
            }}

            .status-wait {{
                background: #F8EED5;
                color: #8A7441;
            }}

            .status-progress {{
                background: #E9EEF8;
                color: #5D7199;
            }}

            .campaign-strip {{
                background: #F0ECCE;
                border-radius: 18px;
                padding: 19px 22px;
                margin-top: 6px;
            }}

            .campaign-strip p {{
                color: #6E664B;
                font-size: 12px;
                margin: 0 0 5px 0;
            }}

            .campaign-strip h3 {{
                color: #494531;
                font-size: 18px;
                margin: 0 0 4px 0;
            }}

            .campaign-strip span {{
                color: #6E664B;
                font-size: 13px;
            }}
        </style>

        <div class="home-hero">
            <div>
                <p class="eyebrow">CAFE HELMI &nbsp;·&nbsp; {weekday.upper()} {date_text}</p>
                <h1>{greeting}</h1>
                <p class="subtitle">{subtitle}</p>
            </div>
            <img src="data:image/svg+xml;base64,{heart_base64}">
        </div>
    """)

    # --------------------------------------------------
    # PÄIVÄN TILANNE
    # --------------------------------------------------

    st.markdown(
        '<p class="home-section-label">TYÖPÄIVÄN TILANNE</p>',
        unsafe_allow_html=True
    )

    stat1, stat2, stat3 = st.columns(3)

    with stat1:
        st.html("""
            <div class="home-stat">
                <p class="home-muted">TÄNÄÄN</p>
                <p class="number">6</p>
                <p class="label">Aktiivista kakkutilausta</p>
            </div>
        """)

    with stat2:
        st.html("""
            <div class="home-stat pink">
                <p class="home-muted">NOUTAMATTA</p>
                <p class="number">2</p>
                <p class="label">Tilausta odottaa noutoa</p>
            </div>
        """)

    with stat3:
        st.html("""
            <div class="home-stat blue">
                <p class="home-muted">ASIAKKAAT</p>
                <p class="number">42</p>
                <p class="label">Palveltua tänään</p>
            </div>
        """)

    st.write("")

    # --------------------------------------------------
    # PÄÄSISÄLTÖ
    # --------------------------------------------------

    left, right = st.columns([1.35, 0.85], gap="large")

    with left:

        st.markdown(
            '<p class="home-section-label">TÄNÄÄN KAHVILASSA</p>',
            unsafe_allow_html=True
        )

        st.html("""
            <div class="home-panel">
                <h3>🎂 Tulevat kakkutilaukset</h3>
                <p class="home-muted">Pidä päivän noudot helposti silmällä.</p>

                <div class="order-row">
                    <div>
                        <div class="order-name">Mansikkakakku</div>
                        <div class="order-detail">12 henkilölle · klo 15.00</div>
                    </div>
                    <span class="order-status status-ready">Valmistelussa</span>
                </div>

                <div class="order-row">
                    <div>
                        <div class="order-name">Suklaakakku</div>
                        <div class="order-detail">10 henkilölle · klo 16.30</div>
                    </div>
                    <span class="order-status status-wait">Odottaa</span>
                </div>

                <div class="order-row">
                    <div>
                        <div class="order-name">Vadelmakakku</div>
                        <div class="order-detail">15 henkilölle · huomenna</div>
                    </div>
                    <span class="order-status status-progress">Työn alla</span>
                </div>
            </div>
        """)

        st.markdown(
            '<p class="home-section-label">PÄIVÄN MUISTILISTA</p>',
            unsafe_allow_html=True
        )

        if "home_tasks" not in st.session_state:
            st.session_state.home_tasks = {
                "Tarkista päivän kakkutilaukset": False,
                "Täydennä kahvilan vitriini": False,
                "Valmistele päivän erikoiskahvit": False,
                "Tarkista huomisen noudot": False,
            }

        with st.container(border=True):
            completed = 0
            total = len(st.session_state.home_tasks)

            for task, done in list(st.session_state.home_tasks.items()):
                st.session_state.home_tasks[task] = st.checkbox(
                    task,
                    value=done,
                    key=f"home_task_{task}"
                )

                if st.session_state.home_tasks[task]:
                    completed += 1

            st.progress(completed / total if total else 0)
            st.caption(f"{completed}/{total} tehtävää valmiina")

    with right:

        st.markdown(
            '<p class="home-section-label">PIKATOIMINNOT</p>',
            unsafe_allow_html=True
        )

        st.markdown("### Mitä tehdään seuraavaksi?")
        st.caption("Aloita uusi työtehtävä nopeasti.")

        if st.button("＋  Uusi kakkutilaus", use_container_width=True, type="primary"):
            st.session_state.current_page = "Tilaukset"
            st.rerun()

        if st.button("＋  Lisää uusi asiakas", use_container_width=True):
            st.session_state.current_page = "Asiakkaat"
            st.rerun()

        if st.button("⌕  Etsi asiakasta", use_container_width=True):
            st.session_state.current_page = "Asiakkaat"
            st.rerun()

        if st.button("▤  Katso kaikki tilaukset", use_container_width=True):
            st.session_state.current_page = "Tilaukset"
            st.rerun()

        st.write("")

        st.html("""
            <div class="campaign-strip">
                <p>💗 &nbsp; KAHVILASSA TAPAHTUU</p>
                <h3>Iced Coffee Days</h3>
                <span>Kaikki jääkahvit -15 % kampanjan ajan.</span>
            </div>
        """)

    st.write("")

    st.caption(
        "Cafe Helmi · Näkymän luvut, tilaukset ja tehtävät ovat "
        "kuvitteellisia demotietoja."
    )
