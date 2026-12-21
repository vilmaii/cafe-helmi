import streamlit as st
from datetime import date, time

from src.database import (
    get_connection,
    get_customers,
    add_customer,
    add_cake_order,
    get_cake_orders,
    update_order_status,
)


ORDER_STATUSES = [
    "Odottaa vahvistusta",
    "Vahvistettu",
    "Valmistuksessa",
    "Valmis",
    "Noudettu",
    "Peruutettu",
]


def show_orders():

    st.title("Kakkuvaraukset")
    st.caption("Hallitse asiakkaiden kakkuvarauksia ja tulevia noutoja.")

    # --------------------------------------------------
    # LOAD DATA
    # --------------------------------------------------

    customers = get_customers()

    connection = get_connection()
    products = connection.execute(
        """
        SELECT product_id, name, price
        FROM products
        WHERE available = 1
        ORDER BY name
        """
    ).fetchall()
    connection.close()

    orders = get_cake_orders()

    # --------------------------------------------------
    # SUMMARY
    # --------------------------------------------------

    st.subheader("Tilausten yhteenveto")

    status_counts = {
        status: sum(1 for order in orders if order[10] == status)
        for status in ORDER_STATUSES
    }

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Kaikki tilaukset", len(orders))
    col2.metric("Odottaa vahvistusta", status_counts["Odottaa vahvistusta"])
    col3.metric("Valmistuksessa", status_counts["Valmistuksessa"])
    col4.metric("Valmiina", status_counts["Valmis"])

    st.divider()

    # --------------------------------------------------
    # ADD CUSTOMER
    # --------------------------------------------------

    with st.expander("＋ Lisää uusi asiakas"):

        with st.form("new_customer_form"):

            first_name = st.text_input("Etunimi")
            last_name = st.text_input("Sukunimi")
            phone = st.text_input("Puhelinnumero")
            email = st.text_input("Sähköposti")

            submitted_customer = st.form_submit_button(
                "Tallenna asiakas",
                use_container_width=True
            )

            if submitted_customer:

                if not first_name.strip() or not last_name.strip() or not phone.strip():
                    st.error("Täytä vähintään etunimi, sukunimi ja puhelinnumero.")

                else:
                    add_customer(
                        first_name,
                        last_name,
                        phone,
                        email
                    )

                    st.toast("Asiakas tallennettu!")
                    st.rerun()

    # --------------------------------------------------
    # ADD NEW ORDER
    # --------------------------------------------------

    with st.expander("＋ Luo uusi kakkuvaraus", expanded=False):

        if not customers:
            st.info("Lisää ensin asiakas, jotta voit luoda tilauksen.")

        elif not products:
            st.info("Tuotevalikoimassa ei ole tällä hetkellä saatavilla olevia tuotteita.")

        else:

            customer_options = {
                f"{customer[1]} {customer[2]} · {customer[3]}": customer[0]
                for customer in customers
            }

            product_options = {
                product[1]: (product[0], product[2])
                for product in products
            }

            with st.form("new_order_form"):

                selected_customer = st.selectbox(
                    "Asiakas",
                    options=list(customer_options.keys())
                )

                selected_product = st.selectbox(
                    "Kakkutuote",
                    options=list(product_options.keys())
                )

                servings = st.number_input(
                    "Henkilömäärä",
                    min_value=1,
                    max_value=100,
                    value=10,
                    step=1
                )

                col1, col2 = st.columns(2)

                with col1:
                    pickup_date = st.date_input(
                        "Noutopäivä",
                        min_value=date.today()
                    )

                with col2:
                    pickup_time = st.time_input(
                        "Noutoaika",
                        value=time(12, 0)
                    )

                special_requests = st.text_area(
                    "Erityistoiveet",
                    placeholder="Esim. gluteeniton, onnitteluteksti tai koristelutoive..."
                )

                product_id, product_price = product_options[selected_product]
                total_price = product_price * servings

                st.caption(
                    f"Arvioitu kokonaishinta: **{total_price:.2f} €** "
                    f"({product_price:.2f} € / henkilö)"
                )

                submitted_order = st.form_submit_button(
                    "Tallenna kakkuvaraus",
                    use_container_width=True
                )

                if submitted_order:

                    customer_id = customer_options[selected_customer]

                    add_cake_order(
                        customer_id=customer_id,
                        product_id=product_id,
                        product_name=selected_product,
                        servings=servings,
                        pickup_date=pickup_date.isoformat(),
                        pickup_time=pickup_time.strftime("%H:%M"),
                        special_requests=special_requests,
                        total_price=total_price
                    )

                    st.toast("Kakkuvaraus tallennettu!")
                    st.rerun()

    st.divider()

    # --------------------------------------------------
    # ORDER LIST
    # --------------------------------------------------

    st.subheader("Kaikki kakkuvaraukset")

    search_col, filter_col = st.columns([1.5, 1])

    with search_col:
        search_term = st.text_input(
            "Hae tilausta",
            placeholder="Asiakkaan nimi tai kakun nimi..."
        )

    with filter_col:
        selected_status = st.selectbox(
            "Suodata tilan mukaan",
            ["Kaikki tilat"] + ORDER_STATUSES
        )

    filtered_orders = orders

    if search_term:
        filtered_orders = [
            order for order in filtered_orders
            if search_term.lower() in (
                f"{order[1]} {order[2]} {order[4]}"
            ).lower()
        ]

    if selected_status != "Kaikki tilat":
        filtered_orders = [
            order for order in filtered_orders
            if order[10] == selected_status
        ]

    if not filtered_orders:
        st.info("Hakuehdoilla ei löytynyt tilauksia.")

    else:

        for order in filtered_orders:

            (
                order_id,
                first_name,
                last_name,
                phone,
                product_name,
                servings,
                pickup_date,
                pickup_time,
                special_requests,
                total_price,
                status
            ) = order

            with st.container(border=True):

                top_col, status_col = st.columns([2, 1])

                with top_col:
                    st.markdown(f"**{product_name}**")
                    st.caption(
                        f"#{order_id} · {first_name} {last_name}"
                    )

                with status_col:
                    st.markdown(f"**{status}**")

                detail_col1, detail_col2, detail_col3 = st.columns(3)

                detail_col1.write(f"📅 {pickup_date}")
                detail_col2.write(f"🕒 {pickup_time}")
                detail_col3.write(f"👥 {servings} henkilöä")

                st.write(f"**Hinta:** {total_price:.2f} €")
                st.caption(f"Puhelin: {phone}")

                if special_requests:
                    st.caption(f"Erityistoiveet: {special_requests}")

                with st.expander("Päivitä tilauksen tila"):

                    new_status = st.selectbox(
                        "Tilauksen uusi tila",
                        ORDER_STATUSES,
                        index=ORDER_STATUSES.index(status)
                        if status in ORDER_STATUSES else 0,
                        key=f"status_{order_id}"
                    )

                    if st.button(
                        "Tallenna tila",
                        key=f"update_{order_id}"
                    ):

                        update_order_status(order_id, new_status)
                        st.toast("Tilauksen tila päivitetty!")
                        st.rerun()