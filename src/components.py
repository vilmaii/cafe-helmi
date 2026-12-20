
import streamlit as st


def section_title(title, subtitle=None):
    """Näyttää yhtenäisen osio-otsikon."""

    st.markdown(
        f"""
        <div class="section-heading">
            <h2>{title}</h2>
            {f'<p>{subtitle}</p>' if subtitle else ''}
        </div>
        """,
        unsafe_allow_html=True
    )


def info_card(title, description, color="cream"):
    """Näyttää pienen infokortin."""

    color_classes = {
        "cream": "info-card",
        "pink": "highlight-pink",
        "green": "highlight-green",
    }

    css_class = color_classes.get(color, "info-card")

    st.markdown(
        f"""
        <div class="{css_class}">
            <h3>{title}</h3>
            <p>{description}</p>
        </div>
        """,
        unsafe_allow_html=True
    )


def campaign_card(title, description, label="KÄYNNISSÄ OLEVA KAMPANJA"):
    """Näyttää kampanjanostokortin."""

    st.markdown(
        f"""
        <div class="campaign-card">
            <p><b>{label}</b></p>
            <h2>{title}</h2>
            <p>{description}</p>
        </div>
        """,
        unsafe_allow_html=True
    )
