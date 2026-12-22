
import streamlit as st
from datetime import date, time, timedelta

from src.database import (
    get_connection,
    get_customers,
    add_customer,
    add_customer_order,
    get_cake_orders,
    update_order_status,
    get_product_variants,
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

    # --------------------------------------------------
    # SESSION STATE
    # --------------------------------------------------

    if "cake_form_version" not in st.session_state:
        st.session_state["cake_form_version"] = 0

    if "order_cart" not in st.session_state:
        st.session_state["order_cart"] = []

    form_version = st.session_state["cake_form_version"]



    # --------------------------------------------------
    # PAGE HEADER
    # --------------------------------------------------

    st.title("Tilaukset")
    st.caption("Hallitse asiakkaiden ennakkotilauksia ja tulevia noutoja.")

    if "order_saved_message" in st.session_state:
        st.success(st.session_state.pop("order_saved_message"))

    customers = get_customers()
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
    # ORDER TABS
    # --------------------------------------------------

    new_order_tab, existing_orders_tab = st.tabs([
        "＋ Uusi tilaus",
        "▦ Tilausten hallinta"
    ])

    with new_order_tab:

        left_col, right_col = st.columns([1.5, 1], gap="xlarge")

        with left_col:

            # --------------------------------------------------
            # CUSTOMER
            # --------------------------------------------------

            st.markdown("### Asiakkaan tiedot")

            customer_type = st.radio(
                "Asiakas",
                ["Valitse olemassa oleva", "Lisää uusi asiakas"],
                horizontal=True,
                key=f"customer_type_{form_version}"
            )

            customer_id = None

            if customer_type == "Valitse olemassa oleva":

                if customers:

                    customer_options = {
                        f"{customer[1]} {customer[2]} · {customer[3]}": customer[0]
                        for customer in customers
                    }

                    selected_customer = st.selectbox(
                        "Valitse asiakas",
                        options=list(customer_options.keys()),
                        key=f"customer_{form_version}"
                    )

                    customer_id = customer_options[selected_customer]

                else:
                    st.info(
                        "Asiakasrekisterissä ei ole vielä asiakkaita. "
                        "Valitse Lisää uusi asiakas."
                    )

            else:

                customer_first_name = st.text_input(
                    "Etunimi",
                    key=f"first_name_{form_version}"
                )

                customer_last_name = st.text_input(
                    "Sukunimi",
                    key=f"last_name_{form_version}"
                )

                customer_phone = st.text_input(
                    "Puhelinnumero",
                    key=f"phone_{form_version}"
                )

                customer_email = st.text_input(
                    "Sähköposti",
                    key=f"email_{form_version}"
                )

            st.divider()

            # --------------------------------------------------
            # PRODUCT SELECTION
            # --------------------------------------------------

            st.markdown("### Lisää tuotteita tilaukseen")

            connection = get_connection()

            products = connection.execute("""
                SELECT
                    product_id,
                    name,
                    category,
                    description,
                    price
                FROM products
                WHERE available = 1
                AND preorder_available = 1
                ORDER BY category, name
            """).fetchall()

            connection.close()

            if not products:

                st.warning("Ennakkotilattavia tuotteita ei löytynyt.")

            else:

                categories = sorted(set(product[2] for product in products))

                selected_category = st.radio(
                    "Tuotekategoria",
                    categories,
                    horizontal=True,
                    key=f"category_{form_version}"
                )

                category_products = [
                    product for product in products
                    if product[2] == selected_category
                ]

                product_options = {
                    product[1]: product
                    for product in category_products
                }

                selected_product_name = st.selectbox(
                    "Valitse tuote",
                    list(product_options.keys()),
                    key=f"product_{form_version}"
                )

                selected_product = product_options[selected_product_name]

                product_id = selected_product[0]
                product_description = selected_product[3]
                product_price = selected_product[4]

                if product_description:
                    st.caption(product_description)

                # --------------------------------------------------
                # PRODUCT VARIANT
                # --------------------------------------------------

                variants = get_product_variants(product_id, "preorder")

                selected_variant = None
                servings = None

                variant_key = f"selected_variant_{form_version}_{product_id}"

                if variants:

                    variant_options = {
                        variant[1]: variant
                        for variant in variants
                    }

                    # Alustetaan oletusvalinta
                    if (
                        variant_key not in st.session_state
                        or st.session_state[variant_key] not in variant_options
                    ):
                        st.session_state[variant_key] = variants[0][1]

                    st.markdown("**Valitse tuotteen vaihtoehto**")

                    button_columns = st.columns(len(variants))

                    for index, variant in enumerate(variants):

                        variant_name = variant[1]

                        with button_columns[index]:

                            is_selected = (
                                st.session_state[variant_key] == variant_name
                            )

                            if st.button(
                                variant_name,
                                key=f"variant_button_{form_version}_{product_id}_{index}",
                                use_container_width=True,
                                type="primary" if is_selected else "secondary"
                            ):
                                st.session_state[variant_key] = variant_name
                                st.rerun()

                    selected_variant_name = st.session_state[variant_key]
                    selected_variant = variant_options[selected_variant_name]

                    variant_id = selected_variant[0]
                    product_option = selected_variant[1]
                    servings = (
                        selected_variant[2]
                        if selected_variant[3] == "henkilöä"
                        else None
                    )
                    unit_price = selected_variant[4]

                    st.caption(
                        f"Tuotteen hinta: {unit_price:.2f} €"
                    )

                else:

                    variant_id = None
                    product_option = "1 kpl"
                    unit_price = product_price

                    st.caption(
                        f"Tuotteen hinta: {unit_price:.2f} € / kpl"
                    )

                # --------------------------------------------------
                # QUANTITY AND ADD TO CART
                # --------------------------------------------------

                quantity = st.number_input(
                    "Määrä",
                    min_value=1,
                    max_value=99,
                    value=1,
                    step=1,
                    key=f"add_quantity_{form_version}_{product_id}"
                )

                st.markdown(
                    f"**Rivin hinta: {unit_price * quantity:.2f} €**"
                )

                if st.button(
                    "＋ Lisää tuote tilaukseen",
                    use_container_width=True,
                    type="primary",
                    key=f"add_product_{form_version}"
                ):

                    item_key = (
                        f"{product_id}_{variant_id}"
                        if variant_id is not None
                        else f"{product_id}_standard"
                    )

                    existing_item = next(
                        (
                            item for item in st.session_state["order_cart"]
                            if item["item_key"] == item_key
                        ),
                        None
                    )

                    if existing_item:

                        existing_item["quantity"] += quantity
                        existing_item["line_total"] = (
                            existing_item["quantity"] * existing_item["unit_price"]
                        )

                    else:

                        st.session_state["order_cart"].append({
                            "item_key": item_key,
                            "product_id": product_id,
                            "product_name": selected_product_name,
                            "product_option": product_option,
                            "servings": servings,
                            "quantity": quantity,
                            "unit_price": unit_price,
                            "line_total": unit_price * quantity,
                        })

                    st.rerun()

        st.divider()

        with right_col:

            # --------------------------------------------------
            # SHOPPING CART
            # --------------------------------------------------

            st.markdown("### Tilauksen tuotteet")

            cart = st.session_state["order_cart"]

            if not cart:

                st.info(
                    "Tilauksessa ei ole vielä tuotteita. "
                    "Lisää tuotteita yllä olevasta valikosta."
                )

            else:

                for item in cart:

                    item_key = item["item_key"]

                    with st.container(border=True):

                        name_col, quantity_col, remove_col = st.columns(
                            [2, 1, 0.6]
                        )

                        with name_col:

                            st.markdown(f"**{item['product_name']}**")

                            st.caption(item["product_option"])

                            st.caption(
                                f"{item['unit_price']:.2f} € / vaihtoehto"
                            )

                        with quantity_col:

                            new_quantity = st.number_input(
                                "Määrä",
                                min_value=1,
                                max_value=99,
                                value=item["quantity"],
                                key=f"cart_quantity_{item_key}"
                            )

                            item["quantity"] = new_quantity
                            item["line_total"] = (
                                new_quantity * item["unit_price"]
                            )

                        with remove_col:

                            st.write("")

                            if st.button(
                                "✕",
                                key=f"remove_{item_key}",
                                help="Poista tuote tilauksesta"
                            ):

                                st.session_state["order_cart"] = [
                                    cart_item
                                    for cart_item in cart
                                    if cart_item["item_key"] != item_key
                                ]

                                st.rerun()

                        st.markdown(
                            f"**Rivin yhteensä: {item['line_total']:.2f} €**"
                        )

            # TOTAL
            cart_total = sum(
                item["line_total"]
                for item in cart
            )

            st.markdown(
                f"""
                <div class="info-card">
                    <p style="margin-bottom: 5px; background-color: rgba(255, 255, 255, 0.5) !important;">
                        TILAUKSEN KOKONAISHINTA
                    </p>
                    <h2 style="margin: 0;">
                        {cart_total:.2f} €
                    </h2>
                    <p style="margin-top: 5px;">
                        {sum(item['quantity'] for item in cart)} tuotetta
                    </p>
                </div>
                """,
                unsafe_allow_html=True
            )

        st.divider()

        with right_col:

            # --------------------------------------------------
            # PICKUP DETAILS
            # --------------------------------------------------

            st.markdown("### Noutotiedot")

            col1, col2 = st.columns(2)

            with col1:

                pickup_date = st.date_input(
                    "Noutopäivä",
                    min_value=date.today(),
                    key=f"pickup_date_{form_version}"
                )

            with col2:

                pickup_time = st.time_input(
                    "Noutoaika",
                    value=time(12, 0),
                    key=f"pickup_time_{form_version}"
                )

            special_requests = st.text_area(
                "Erityistoiveet",
                placeholder=(
                    "Esim. gluteeniton, onnitteluteksti "
                    "tai koristelutoive..."
                ),
                key=f"special_requests_{form_version}"
            )

            # --------------------------------------------------
            # SAVE ORDER
            # --------------------------------------------------

            if st.button(
                "Tallenna tilaus",
                use_container_width=True,
                type="primary"
            ):

                if not st.session_state["order_cart"]:

                    st.error("Lisää tilaukseen vähintään yksi tuote.")
                    st.stop()

                if customer_type == "Lisää uusi asiakas":

                    if (
                        not customer_first_name.strip()
                        or not customer_last_name.strip()
                        or not customer_phone.strip()
                    ):
                        st.error(
                            "Täytä vähintään etunimi, sukunimi "
                            "ja puhelinnumero."
                        )
                        st.stop()

                    customer_id = add_customer(
                        customer_first_name,
                        customer_last_name,
                        customer_phone,
                        customer_email
                    )

                elif customer_id is None:

                    st.error("Valitse asiakas ennen tallentamista.")
                    st.stop()

                # Tallennetaan kaikki tuotteet yhtenä tilauksena
                add_customer_order(
                    customer_id=customer_id,
                    items=st.session_state["order_cart"],
                    pickup_date=pickup_date.isoformat(),
                    pickup_time=pickup_time.strftime("%H:%M"),
                    special_requests=special_requests
                )

                st.session_state["order_cart"] = []

                st.session_state["cake_form_version"] = (
                    form_version + 1
                )

                st.session_state["order_saved_message"] = (
                    "Tilaus tallennettu onnistuneesti! 💚"
                )

                st.rerun()


            _, clear_col = st.columns([3, 3])

            with clear_col:
                if st.button(
                    "*Tyhjennä tilausluonnos*",
                    key="clear_order_cart",
                    type="tertiary"
                ):
                    st.session_state["order_cart"] = []
                    st.rerun()

        st.divider()

    # --------------------------------------------------
    # ORDER LIST
    # --------------------------------------------------
    with existing_orders_tab:
        calendar_col, orders_col = st.columns([1.2, 1], gap="large")

        with calendar_col:
            st.markdown("### Viikkokalenteri")

            if "calendar_week_offset" not in st.session_state:
                st.session_state["calendar_week_offset"] = 0

            nav_col1, nav_col2, nav_col3 = st.columns([1, 2, 1])

            with nav_col1:
                if st.button("← Edellinen", key="prev_week"):
                    st.session_state["calendar_week_offset"] -= 1
                    st.rerun()

            with nav_col2:
                if st.button("Tämä viikko", key="current_week"):
                    st.session_state["calendar_week_offset"] = 0
                    st.rerun()

            with nav_col3:
                if st.button("Seuraava →", key="next_week"):
                    st.session_state["calendar_week_offset"] += 1
                    st.rerun()

            if "selected_calendar_day" not in st.session_state:
                st.session_state["selected_calendar_day"] = None

            today = date.today()
            monday = today - timedelta(days=today.weekday())
            monday += timedelta(
                weeks=st.session_state["calendar_week_offset"]
            )

            sunday = monday + timedelta(days=6)

            st.caption(
                f"{monday.strftime('%d.%m.')} – {sunday.strftime('%d.%m.%Y')}"
            )

            st.divider()

            weekdays = [
                "Ma", "Ti", "Ke", "To", "Pe", "La", "Su"
            ]

            day_columns = st.columns(7, gap="small")

            for day_offset, weekday in enumerate(weekdays):
                current_day = monday + timedelta(days=day_offset)

                day_orders = [
                    order for order in orders
                    if order[6] == current_day.isoformat()
                ]

                with day_columns[day_offset]:
                    st.markdown(f"**{weekday}**")

                    is_selected = (
                        st.session_state["selected_calendar_day"]
                        == current_day.isoformat()
                    )

                    if current_day == today:
                        day_label = f"● {current_day.day}" if is_selected else f"◉ {current_day.day}"
                    else:
                        day_label = f"● {current_day.day}" if is_selected else str(current_day.day)

                    if st.button(
                        day_label,
                        key=f"calendar_day_{current_day.isoformat()}",
                        use_container_width=True,
                        type="primary" if is_selected else "secondary"
                    ):
                        if is_selected:
                            st.session_state["selected_calendar_day"] = None
                        else:
                            st.session_state["selected_calendar_day"] = current_day.isoformat()

                        st.rerun()

                    st.caption(f"{len(day_orders)} tilausta")

                    for order in day_orders:
                        st.caption(f"🕒 {order[7]}")

        with orders_col:
            st.markdown("### Tilauslista")
            selected_day = st.session_state.get("selected_calendar_day")
            if selected_day:
                selected_date = date.fromisoformat(selected_day)
                st.subheader(f"Tilaukset {selected_date.strftime('%d.%m.%Y')}")
            else:
                st.subheader("Kaikki tilaukset")

            search_col, filter_col = st.columns([1.5, 1])

            with search_col:

                search_term = st.text_input(
                    "Hae tilausta",
                    placeholder="Asiakkaan nimi tai tuote..."
                )

            with filter_col:

                selected_status = st.selectbox(
                    "Suodata tilan mukaan",
                    ["Kaikki tilat"] + ORDER_STATUSES
                )

            filtered_orders = orders

            selected_day = st.session_state.get("selected_calendar_day")

            if selected_day:
                filtered_orders = [
                    order for order in filtered_orders
                    if order[6] == selected_day
                ]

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
                        product_names,
                        servings,
                        pickup_date,
                        pickup_time,
                        special_requests,
                        total_price,
                        status
                    ) = order

                    with st.container(border=True, key=f"order_card_{order_id}"):

                        top_col, status_col = st.columns([2, 1])

                        with top_col:

                            st.markdown(
                                f"**Tilaus #{order_id}**"
                            )

                            st.caption(
                                f"{first_name} {last_name}"
                            )

                        with status_col:

                            st.markdown(f"**{status}**")

                        st.write(f"**Tuotteet:** {product_names}")

                        detail_col1, detail_col2 = st.columns(2)

                        detail_col1.write(f"📅 {pickup_date}")
                        detail_col2.write(f"🕒 {pickup_time}")

                        st.write(f"**Tilauksen hinta:** {total_price:.2f} €")

                        st.caption(f"Puhelin: {phone}")

                        if special_requests:
                            st.caption(
                                f"Erityistoiveet: {special_requests}"
                            )

                        with st.expander("Päivitä tilauksen tila"):

                            new_status = st.selectbox(
                                "Tilauksen uusi tila",
                                ORDER_STATUSES,
                                index=(
                                    ORDER_STATUSES.index(status)
                                    if status in ORDER_STATUSES else 0
                                ),
                                key=f"status_{order_id}"
                            )

                            if st.button(
                                "Tallenna tila",
                                key=f"update_{order_id}"
                            ):

                                update_order_status(order_id, new_status)

                                st.toast("Tilauksen tila päivitetty!")

                                st.rerun()
