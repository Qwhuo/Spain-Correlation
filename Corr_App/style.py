import base64
from pathlib import Path

import streamlit as st


APP_DIR = Path(__file__).resolve().parent


def apply_style():
    css_path = APP_DIR / "style.css"
    css = css_path.read_text(encoding="utf-8")

    st.markdown(
        f"<style>{css}</style>",
        unsafe_allow_html=True
    )
    image_path = APP_DIR / "assets" / "leaves.png"
    if not image_path.exists():
        return
    encoded = base64.b64encode(
        image_path.read_bytes()
    ).decode("ascii")

    st.markdown(
        f"""
        <style>
        [data-testid="stAppViewContainer"]::before,
        [data-testid="stAppViewContainer"]::after {{
            content: "";
            position: fixed;

            width: 100%;
            height: 100%;

            background-image:
                url("data:image/png;base64,{encoded}");

            background-size: cover;
            background-repeat: no-repeat;

            pointer-events: none;
            opacity: 0.05;
            z-index: 1;
        }}

        [data-testid="stAppViewContainer"]::before {{
            top: 0;
            right: 0;
            object-fit: cover
        }}
        </style>
        """,
        unsafe_allow_html=True
    )
