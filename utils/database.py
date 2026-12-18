
from pathlib import Path
import duckdb
import streamlit as st

BASE_DIR = Path(__file__).resolve().parents[1]

DB_PATH = (
    BASE_DIR
    / "data"
    / "processed"
    / "automotive.duckdb"
)


@st.cache_data
def query_data(sql, params=None):

    with duckdb.connect(
        str(DB_PATH),
        read_only=True
    ) as con:

        if params is None:
            return con.execute(sql).df()

        return con.execute(sql, params).df()
