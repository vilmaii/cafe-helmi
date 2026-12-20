
import streamlit as st
import pandas as pd
from src.database import (
    get_connection,
    add_product,
    update_product,
)


def show_products():

    st.title("🍰 Tuotteet")
    st.write(
        "Hallitse Cafe Helmin tuotevalikoimaa, hintoja "
        "ja tuotteiden kannattavuutta."
    )

    if "product_saved" in st.session_state:
        saved_name = st.session_state.pop("product_saved")

        st.toast(
            f"{saved_name} tallennettiin onnistuneesti!",
            icon="✅"
)

    if "product_error" in st.session_state:
        error_message = st.session_state.pop("product_error")
        st.toast(error_message, icon="⚠️")

    if "product_updated" in st.session_state:
        updated_name = st.session_state.pop("product_updated")
        st.toast(
            f"Tuotteen {updated_name} tiedot päivitettiin!",
            icon="✅"
        )


    # HAETAAN TUOTTEET TIETOKANNASTA
    connection = get_connection()

    products = pd.read_sql_query(
        """
        SELECT
            product_id,
            name AS 'Tuote',
            category AS 'Kategoria',
            price AS 'Myyntihinta (€)',
            production_cost AS 'Valmistuskustannus (€)',
            available AS 'Saatavuus'
        FROM products
        ORDER BY category, name
        """,
        connection
    )

    connection.close()

    # KANNATTAVUUDEN LASKENTA
    products["Kate (€)"] = (
        products["Myyntihinta (€)"]
        - products["Valmistuskustannus (€)"]
    )

    products["Kate (%)"] = (
        products["Kate (€)"]
        / products["Myyntihinta (€)"]
        * 100
    )

    # YHTEENVETO
    st.subheader("Tuotevalikoiman yhteenveto")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Tuotteita yhteensä", len(products))

    with col2:
        available = (products["Saatavuus"] == 1).sum()
        st.metric("Saatavilla", available)

    with col3:
        average_margin = products["Kate (%)"].mean()
        st.metric("Keskimääräinen kate", f"{average_margin:.1f} %")

    st.divider()

    # TUOTELISTA JA SUODATTIMET
    st.subheader("Tuotevalikoima")

    filter_col1, filter_col2 = st.columns(2)

    with filter_col1:
        availability_filter = st.selectbox(
            "Suodata saatavuuden mukaan",
            ["Kaikki", "Saatavilla", "Ei saatavilla"]
        )

    with filter_col2:
        category_filter = st.selectbox(
            "Suodata kategorian mukaan",
            [
                "Kaikki kategoriat",
                "Kakut",
                "Makeat leivonnaiset",
                "Pienet leivonnaiset",
                "Suolaiset",
                "Juomat"
            ]
        )

    # SUODATUSTEN KÄSITTELY
    filtered_products = products.copy()

    if availability_filter == "Saatavilla":
        filtered_products = filtered_products[
            filtered_products["Saatavuus"] == 1
        ]

    elif availability_filter == "Ei saatavilla":
        filtered_products = filtered_products[
            filtered_products["Saatavuus"] == 0
        ]

    if category_filter != "Kaikki kategoriat":
        filtered_products = filtered_products[
            filtered_products["Kategoria"] == category_filter
        ]

    # MUUTETAAN SAATAVUUS TEKSTIKSI
    filtered_products["Saatavuus"] = (
        filtered_products["Saatavuus"].map({
            1: "Saatavilla",
            0: "Ei saatavilla"
        })
    )

    # EI SAATAVILLA OLEVIEN TUOTTEIDEN MUOTOILU
    def style_unavailable(row):
        if row["Saatavuus"] == "Ei saatavilla":
            return [
                "color: #888888; background-color: #F1F1F1; font-style: italic;"
            ] * len(row)

        return [""] * len(row)

    # NÄYTETÄÄN TUOTTEET
    if not filtered_products.empty:

        styled_products = (
            filtered_products
            .drop(columns=["product_id"])
            .style
            .apply(style_unavailable, axis=1)
            .format({
                "Myyntihinta (€)": "{:.2f} €",
                "Valmistuskustannus (€)": "{:.2f} €",
                "Kate (€)": "{:.2f} €",
                "Kate (%)": "{:.1f} %"
            })
        )

        st.dataframe(
            styled_products,
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info("Valituilla suodattimilla ei löytynyt tuotteita.")


    st.caption(
        "Huom. Tuotteet ja niiden hinnat ovat kuvitteellisia demotietoja. "
        "Kate on tässä laskettu myyntihinnan ja valmistuskustannuksen erotuksena."
    )


    # YLLÄPIDON TYÖKALUT
    st.divider()
    st.subheader("⚙️ Ylläpidon työkalut")

    with st.expander("➕ Lisää uusi tuote"):

        # Lomakkeen oletusarvot

        with st.form("add_product_form", clear_on_submit=True):

            name = st.text_input(
                "Tuotteen nimi",
                key="new_product_name"
            )

            category = st.selectbox(
                "Kategoria",
                [
                    "Kakut",
                    "Makeat leivonnaiset",
                    "Pienet leivonnaiset",
                    "Suolaiset",
                    "Juomat"
                ],
                key="new_product_category"
            )

            description = st.text_input(
                "Tuotekuvaus",
                key="new_product_description"
            )

            col1, col2 = st.columns(2)

            with col1:
                price = st.number_input(
                    "Myyntihinta (€)",
                    min_value=0.01,
                    value=4.00,
                    step=0.10,
                    key="new_product_price"
                )

            with col2:
                production_cost = st.number_input(
                    "Valmistuskustannus (€)",
                    min_value=0.00,
                    value=1.00,
                    step=0.10,
                    key="new_product_cost"
                )

            
            submitted = st.form_submit_button("Tallenna tuote")

            if submitted:
                if not name.strip():
                    st.error("Anna tuotteelle nimi.")

                elif production_cost > price:
                    st.error(
                        "Valmistuskustannus ei voi olla suurempi "
                        "kuin myyntihinta."
                    )

                else:
                    try:
                        success = add_product(
                            name.strip(),
                            category,
                            description.strip(),
                            price,
                            production_cost
                        )

                        if success:
                            st.session_state["product_saved"] = name.strip()
                        else:
                            st.session_state["product_error"] = (
                                f"Tuote '{name}' löytyy jo tuotevalikoimasta."
                            )

                        st.rerun()

                    except Exception as error:
                        st.error(
                            f"Tuotteen tallentaminen epäonnistui: {error}"
                        )

    
    # TUOTTEEN MUOKKAAMINEN
    with st.expander("✏️ Muokkaa tuotetta"):

        connection = get_connection()

        editable_products = pd.read_sql_query(
            """
            SELECT *
            FROM products
            ORDER BY name
            """,
            connection
        )

        connection.close()

        if not editable_products.empty:

            product_options = {
                row["name"]: row["product_id"]
                for _, row in editable_products.iterrows()
            }

            selected_name = st.selectbox(
                "Valitse muokattava tuote",
                list(product_options.keys()),
                key="edit_product_select"
            )

            selected_id = product_options[selected_name]

            selected_product = editable_products[
                editable_products["product_id"] == selected_id
            ].iloc[0]

            with st.form("edit_product_form"):

                new_name = st.text_input(
                    "Tuotteen nimi",
                    value=selected_product["name"]
                )

                categories = [
                    "Kakut",
                    "Makeat leivonnaiset",
                    "Pienet leivonnaiset",
                    "Suolaiset",
                    "Juomat"
                ]

                new_category = st.selectbox(
                    "Kategoria",
                    categories,
                    index=categories.index(selected_product["category"])
                    if selected_product["category"] in categories else 0
                )

                new_description = st.text_input(
                    "Tuotekuvaus",
                    value=selected_product["description"] or ""
                )

                col1, col2 = st.columns(2)

                with col1:
                    new_price = st.number_input(
                        "Myyntihinta (€)",
                        min_value=0.01,
                        value=float(selected_product["price"]),
                        step=0.10
                    )

                with col2:
                    new_cost = st.number_input(
                        "Valmistuskustannus (€)",
                        min_value=0.00,
                        value=float(selected_product["production_cost"]),
                        step=0.10
                    )

                new_available = st.checkbox(
                    "Tuote on saatavilla",
                    value=bool(selected_product["available"])
                )

                update_submitted = st.form_submit_button(
                    "Tallenna muutokset"
                )

                if update_submitted:

                    if not new_name.strip():
                        st.error("Anna tuotteelle nimi.")

                    elif new_cost > new_price:
                        st.error(
                            "Valmistuskustannus ei voi olla suurempi "
                            "kuin myyntihinta."
                        )

                    else:
                        update_product(
                            selected_id,
                            new_name.strip(),
                            new_category,
                            new_description.strip(),
                            new_price,
                            new_cost,
                            int(new_available)
                        )

                        st.session_state["product_updated"] = new_name.strip()
                        st.rerun()

        else:
            st.info("Tuotevalikoimassa ei ole tuotteita.")