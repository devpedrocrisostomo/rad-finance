from __future__ import annotations

from datetime import date
from typing import Any

import pandas as pd


REQUIRED_COLUMNS = [
    "ID da Transação", "Data", "Cliente", "Cidade", "Produto", "Categoria",
    "Quantidade", "Valor Unitário", "Valor Total", "Status", "Assessor",
]


def format_currency(value: float) -> str:
    formatted = f"R$ {value:,.2f}"
    return formatted.replace(",", "X").replace(".", ",").replace("X", ".")


def format_compact_currency(value: float) -> str:
    absolute = abs(value)
    if absolute >= 1_000_000_000:
        return f"R$ {value / 1_000_000_000:.2f} bi".replace(".", ",")
    if absolute >= 1_000_000:
        return f"R$ {value / 1_000_000:.1f} mi".replace(".", ",")
    if absolute >= 1_000:
        return f"R$ {value / 1_000:.1f} mil".replace(".", ",")
    return format_currency(value)


def format_percent(value: float) -> str:
    return f"{value:.1f}%".replace(".", ",")


def normalize_text(value: Any) -> str:
    return str(value).strip().casefold()


def validate_columns(df: pd.DataFrame) -> list[str]:
    return [column for column in REQUIRED_COLUMNS if column not in df.columns]


def coerce_transactions_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    data = df.copy()
    missing = validate_columns(data)
    if missing:
        raise ValueError(f"Colunas obrigatórias ausentes: {', '.join(missing)}")
    data["Data"] = pd.to_datetime(data["Data"], errors="coerce")
    for column in ["Quantidade", "Valor Unitário", "Valor Total"]:
        data[column] = pd.to_numeric(data[column], errors="coerce")
    for column in ["ID da Transação", "Cliente", "Cidade", "Produto", "Categoria", "Status", "Assessor"]:
        data[column] = data[column].astype(str).str.strip()
    data = data.dropna(subset=["Data", "Quantidade", "Valor Unitário", "Valor Total"])
    data = data[(data["Quantidade"] > 0) & (data["Valor Unitário"] >= 0)]
    return data.sort_values("Data").reset_index(drop=True)


def get_date_bounds(df: pd.DataFrame) -> tuple[date, date]:
    return df["Data"].min().date(), df["Data"].max().date()


def apply_filters(
    df: pd.DataFrame,
    start_date: date,
    end_date: date,
    cities: list[str],
    categories: list[str],
    products: list[str],
    statuses: list[str],
    advisors: list[str],
    search: str,
) -> pd.DataFrame:
    filtered = df[(df["Data"].dt.date >= start_date) & (df["Data"].dt.date <= end_date)].copy()
    dimensions = {
        "Cidade": cities,
        "Categoria": categories,
        "Produto": products,
        "Status": statuses,
        "Assessor": advisors,
    }
    for column, values in dimensions.items():
        if values:
            filtered = filtered[filtered[column].isin(values)]
    if search:
        term = normalize_text(search)
        searchable = filtered[["ID da Transação", "Cliente", "Cidade", "Produto", "Categoria", "Status", "Assessor"]].astype(str)
        mask = searchable.apply(lambda column: column.str.casefold().str.contains(term, na=False), axis=0).any(axis=1)
        filtered = filtered[mask]
    return filtered.reset_index(drop=True)


def monthly_aum_series(df: pd.DataFrame) -> pd.DataFrame:
    active = df[df["Status"] == "Ativo"].copy()
    if active.empty:
        return pd.DataFrame(columns=["Mês", "Captação", "AUM"])
    monthly = (
        active.assign(Mês=active["Data"].dt.to_period("M").dt.to_timestamp())
        .groupby("Mês", as_index=False)["Valor Total"]
        .sum()
        .rename(columns={"Valor Total": "Captação"})
        .sort_values("Mês")
    )
    monthly["AUM"] = monthly["Captação"].cumsum()
    return monthly


def calculate_kpis(df: pd.DataFrame) -> dict[str, float | int | str]:
    empty = {
        "operations": 0, "aum": 0.0, "average_ticket": 0.0, "aum_growth": 0.0,
        "net_inflow": 0.0, "active_clients": 0, "top_asset": "-",
    }
    if df.empty:
        return empty
    active = df[df["Status"] == "Ativo"]
    if active.empty:
        return {**empty, "operations": int(len(df))}
    aum = float(active["Valor Total"].sum())
    active_clients = int(active["Cliente"].nunique())
    monthly = monthly_aum_series(df)
    net_inflow = float(monthly.iloc[-1]["Captação"]) if not monthly.empty else 0.0
    growth = 0.0
    if len(monthly) >= 2:
        previous_aum = float(monthly.iloc[-2]["AUM"])
        current_aum = float(monthly.iloc[-1]["AUM"])
        if previous_aum:
            growth = ((current_aum - previous_aum) / previous_aum) * 100
    top_asset = active.groupby("Produto")["Valor Total"].sum().sort_values(ascending=False).index[0]
    return {
        "operations": int(len(df)),
        "aum": aum,
        "average_ticket": aum / max(active_clients, 1),
        "aum_growth": growth,
        "net_inflow": net_inflow,
        "active_clients": active_clients,
        "top_asset": top_asset,
    }


def summarize_filters(filters: dict[str, Any]) -> list[str]:
    summary = []
    for label, value in filters.items():
        if isinstance(value, list):
            summary.append(f"{label}: {', '.join(value) if value else 'Todos'}")
        else:
            summary.append(f"{label}: {value if value else 'Todos'}")
    return summary
