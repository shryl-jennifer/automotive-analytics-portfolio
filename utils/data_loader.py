
from pathlib import Path
import pandas as pd
import streamlit as st

BASE_DIR = Path(__file__).resolve().parents[1]

DATA_DIR = BASE_DIR / "data" / "processed"


@st.cache_data
def load_market_data():
    return pd.read_csv(
        DATA_DIR / "market_kpis.csv"
    )


@st.cache_data
def load_registration_data():
    return pd.read_csv(
        DATA_DIR / "car_registrations_clean.csv"
    )
