from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from src.utils import monthly_aum_series

GOLD = "#C9A86A"
NAVY = "#14233B"
EMERALD = "#2FA37A"
PLATINUM = "#B8C1CC"
AMBER = "#D68A3A"
RED = "#C95B64"
PALETTE = [GOLD, EMERALD, "#5C7DAA", AMBER, "#8C77B8", PLATINUM]


def _active(df: pd.DataFrame) -> pd.DataFrame:
    active = df[df["Status"] == "Ativo"]
    return active if not active.empty else df


def _layout(fig: go.Figure, height: int = 390) -> go.Figure:
    fig.update_layout(
        height=height,
        margin=dict(l=16, r=16, t=56, b=18),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#D9E0E8", family="Segoe UI"),
        title_font=dict(color="#F4F1EA", size=17),
        legend=dict(bgcolor="rgba(0,0,0,0)"),
        hoverlabel=dict(bgcolor=NAVY, font_color="#FFFFFF"),
    )
    fig.update_xaxes(gridcolor="rgba(184,193,204,0.10)", linecolor="rgba(184,193,204,0.18)")
    fig.update_yaxes(gridcolor="rgba(184,193,204,0.10)", linecolor="rgba(184,193,204,0.18)")
    return fig


def aum_evolution_chart(df: pd.DataFrame) -> go.Figure:
    monthly = monthly_aum_series(df)
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=monthly["Mês"], y=monthly["AUM"], mode="lines+markers", name="AUM acumulado",
        line=dict(color=GOLD, width=3), marker=dict(color="#F1D39A", size=6), fill="tozeroy",
        fillcolor="rgba(201,168,106,0.10)",
    ))
    fig.update_layout(title="Evolução do patrimônio sob assessoria", xaxis_title="Mês", yaxis_title="AUM (R$)")
    return _layout(fig, 420)


def allocation_by_asset_class(df: pd.DataFrame) -> go.Figure:
    grouped = _active(df).groupby("Categoria", as_index=False)["Valor Total"].sum().sort_values("Valor Total", ascending=False)
    fig = px.bar(grouped, x="Categoria", y="Valor Total", color="Categoria", color_discrete_sequence=PALETTE, title="Alocação por classe de ativo")
    fig.update_layout(showlegend=False, xaxis_title="Classe", yaxis_title="Patrimônio (R$)")
    return _layout(fig)


def transaction_status_chart(df: pd.DataFrame) -> go.Figure:
    grouped = df.groupby("Status", as_index=False)["ID da Transação"].count()
    colors = {"Ativo": EMERALD, "Resgatado": PLATINUM, "Pendente": AMBER, "Cancelado": RED}
    fig = px.pie(grouped, names="Status", values="ID da Transação", hole=0.62, title="Status das operações", color="Status", color_discrete_map=colors)
    fig.update_traces(textposition="outside", textinfo="percent+label", marker=dict(line=dict(color="#101820", width=2)))
    return _layout(fig)


def top_allocated_assets(df: pd.DataFrame) -> go.Figure:
    grouped = _active(df).groupby("Produto", as_index=False)["Valor Total"].sum().nlargest(10, "Valor Total").sort_values("Valor Total")
    fig = px.bar(grouped, x="Valor Total", y="Produto", orientation="h", color="Valor Total", color_continuous_scale=[[0, NAVY], [1, GOLD]], title="Ativos com maior volume alocado")
    fig.update_layout(coloraxis_showscale=False, xaxis_title="Patrimônio (R$)", yaxis_title=None)
    return _layout(fig, 430)


def city_allocation_ranking(df: pd.DataFrame) -> go.Figure:
    grouped = _active(df).groupby("Cidade", as_index=False)["Valor Total"].sum().sort_values("Valor Total", ascending=False)
    fig = px.bar(grouped, x="Cidade", y="Valor Total", color="Valor Total", color_continuous_scale=[[0, NAVY], [1, EMERALD]], title="Concentração patrimonial por praça")
    fig.update_layout(coloraxis_showscale=False, xaxis_title="Praça", yaxis_title="Patrimônio (R$)")
    return _layout(fig)


def advisor_aum_performance(df: pd.DataFrame) -> go.Figure:
    grouped = _active(df).groupby("Assessor", as_index=False)["Valor Total"].sum().sort_values("Valor Total", ascending=False)
    fig = px.bar(grouped, x="Assessor", y="Valor Total", color="Valor Total", color_continuous_scale=[[0, "#314A66"], [1, GOLD]], title="Patrimônio sob custódia por assessor")
    fig.update_layout(coloraxis_showscale=False, xaxis_title="Assessor", yaxis_title="AUM (R$)")
    return _layout(fig)
