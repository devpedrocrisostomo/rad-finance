from __future__ import annotations

from pathlib import Path

import pandas as pd
import streamlit as st

from src.data_generator import ensure_seed_data
from src.utils import coerce_transactions_dataframe, validate_columns

DATA_PATH = Path("data/vendas.csv")


@st.cache_data(show_spinner=False)
def load_default_data() -> pd.DataFrame:
    return coerce_transactions_dataframe(ensure_seed_data(DATA_PATH))


def read_uploaded_file(uploaded_file) -> tuple[pd.DataFrame | None, list[str]]:
    if uploaded_file is None:
        return None, []
    try:
        if uploaded_file.name.lower().endswith(".csv"):
            df = pd.read_csv(uploaded_file, encoding="utf-8-sig")
        elif uploaded_file.name.lower().endswith((".xlsx", ".xls")):
            df = pd.read_excel(uploaded_file)
        else:
            return None, ["Formato inválido. Envie um arquivo CSV ou Excel."]
    except Exception as exc:
        return None, [f"Não foi possível ler o arquivo: {exc}"]
    missing = validate_columns(df)
    if missing:
        return None, [f"Colunas obrigatórias ausentes: {', '.join(missing)}"]
    try:
        return coerce_transactions_dataframe(df), []
    except Exception as exc:
        return None, [f"O arquivo foi lido, mas contém dados inválidos: {exc}"]
