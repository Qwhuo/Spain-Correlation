import streamlit as st
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

from style import apply_style
from plot_builder import PlotBuilder
apply_style()
APP_DIR = Path(__file__).resolve().parent

st.header("Guess The Correlation")
st.markdown("#### The weather data was gather from open API https://open-meteo.com\n")
st.markdown("""You may choose any Spanish city from a list below and desired amount of observations.
By default, data is 30-day freshness.
You'll see a scatterplot (*matplotlib used*), and your task is to guess the `correlation coefficient` **R** between two randomly chosen variables.
You may see the formula below:
""")
st.latex(r"\frac{\sum_{i=1}^n{(x_i - x_{avg})\cdot(y_i - y_{avg})}}{\sqrt{\sum_{i=1}^n{(x_i - x_{avg})}^2 \cdot \sum_{i=1}^n{(y_i - y_{avg})}^2}}")
st.write()
st.write("--" * 30)
st.write()

user_city = st.text_input("Enter City Name: ", placeholder="e.g. Barcelona", value="barcelona", max_chars=100, required=True).strip().lower()
user_amt = st.slider("Amount of observations: ", min_value=10, max_value=1000, value=30, step=5, key="user_amount")

if "PB" not in st.session_state:
    st.session_state.PB = None

if st.button("Create"):
    st.session_state.PB = PlotBuilder(city=user_city, amount=user_amt)

if st.session_state.PB is not None:
    PB = st.session_state.PB
    scatter_plt = PB.build_plot()
    st.pyplot(scatter_plt)
    plt.close(scatter_plt)
    st.markdown("### Enter supposed correlation coefficient:")
    cn1, cn2 = st.columns(2)
    with cn1:
        guess = st.number_input("R:", min_value=-1.0, max_value=1.0, value=0.0, step=0.01, key="guess")
    with cn2:
        submit_button = st.button("Submit")
    if submit_button:
        real_coef = PB.count_corr()
        prec = abs(real_coef - guess)

        if prec < 0.05:
            st.success("Very close!")
        elif prec < 0.15:
            st.warning("Good")
        else:
            st.error("Not really close")

        st.markdown(f"#### Real Correlation Coefficient: {real_coef:.5f}")
