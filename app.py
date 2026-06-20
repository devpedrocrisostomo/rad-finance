from __future__ import annotations

import hmac
import os

import pandas as pd
import streamlit as st

from src.charts import (
    advisor_aum_performance,
    allocation_by_asset_class,
    aum_evolution_chart,
    city_allocation_ranking,
    top_allocated_assets,
    transaction_status_chart,
)
from src.data_loader import load_default_data, read_uploaded_file
from src.reports import build_csv, build_excel, build_pdf
from src.utils import (
    REQUIRED_COLUMNS,
    apply_filters,
    calculate_kpis,
    format_compact_currency,
    format_currency,
    format_percent,
    get_date_bounds,
    summarize_filters,
)

st.set_page_config(
    page_title="Mult Private | Asset Analytics",
    page_icon=":material/account_balance:",
    layout="wide",
    initial_sidebar_state="expanded",
)

CUSTOM_CSS = """
<style>
:root {
    --mp-bg: #0B1017;
    --mp-surface: #121A24;
    --mp-surface-soft: #17212D;
    --mp-navy: #14233B;
    --mp-gold: #C9A86A;
    --mp-gold-soft: #E4C789;
    --mp-emerald: #2FA37A;
    --mp-platinum: #B8C1CC;
    --mp-text: #F4F1EA;
    --mp-muted: #8F9CAA;
}
.stApp {
    background: linear-gradient(145deg, #0B1017 0%, #101824 56%, #0D1518 100%);
    color: var(--mp-text);
    font-family: "Segoe UI", Arial, sans-serif;
}
.main .block-container { max-width: 1480px; padding-top: 1.25rem; padding-bottom: 2rem; }
section[data-testid="stSidebar"] {
    background: #0A0F16;
    border-right: 1px solid rgba(201, 168, 106, 0.22);
}
section[data-testid="stSidebar"] .stRadio label { min-height: 40px; }
h1, h2, h3 { color: var(--mp-text) !important; letter-spacing: 0; }
[data-testid="stCaptionContainer"] { color: var(--mp-muted); }
.brand-block { padding: 10px 2px 18px; border-bottom: 1px solid rgba(201,168,106,.18); margin-bottom: 18px; }
.brand-mark { display: flex; align-items: center; gap: 11px; }
.brand-monogram {
    width: 38px; height: 38px; display: grid; place-items: center;
    border: 1px solid var(--mp-gold); color: var(--mp-gold-soft);
    font-weight: 700; font-size: 14px; letter-spacing: 0; border-radius: 4px;
    background: linear-gradient(145deg, rgba(201,168,106,.13), rgba(47,163,122,.05));
}
.brand-name { color: var(--mp-text); font-size: 17px; font-weight: 700; line-height: 1.05; }
.brand-subtitle { color: var(--mp-gold); font-size: 10px; text-transform: uppercase; margin-top: 4px; }
.page-eyebrow { color: var(--mp-gold); font-size: 11px; font-weight: 700; text-transform: uppercase; margin-bottom: 4px; }
.page-title { color: var(--mp-text); font-size: 30px; font-weight: 700; line-height: 1.15; margin-bottom: 4px; }
.page-subtitle { color: var(--mp-muted); font-size: 14px; margin-bottom: 18px; }
.metric-card {
    min-height: 112px; padding: 15px; border-radius: 6px;
    border: 1px solid rgba(184,193,204,.16);
    border-top: 2px solid var(--mp-gold);
    background: linear-gradient(145deg, rgba(20,35,59,.78), rgba(18,26,36,.90));
    box-shadow: 0 8px 24px rgba(0,0,0,.22);
}
.metric-card.emerald { border-top-color: var(--mp-emerald); }
.metric-label { color: var(--mp-muted); font-size: 11px; font-weight: 600; text-transform: uppercase; margin-bottom: 8px; }
.metric-value { color: var(--mp-text); font-size: 22px; font-weight: 700; line-height: 1.15; overflow-wrap: anywhere; }
.metric-detail { color: var(--mp-gold-soft); font-size: 11px; margin-top: 8px; }
.section-heading { color: var(--mp-text); font-size: 17px; font-weight: 650; margin: 24px 0 10px; padding-bottom: 8px; border-bottom: 1px solid rgba(184,193,204,.13); }
.context-strip {
    display: flex; gap: 24px; flex-wrap: wrap; color: var(--mp-muted); font-size: 12px;
    padding: 10px 0 13px; border-bottom: 1px solid rgba(184,193,204,.12); margin-bottom: 8px;
}
.context-strip strong { color: var(--mp-platinum); }
.stButton > button, .stDownloadButton > button {
    border-radius: 5px !important; border: 1px solid rgba(201,168,106,.55) !important;
    background: #17212D !important; color: #F4F1EA !important; font-weight: 600 !important;
}
.stButton > button:hover, .stDownloadButton > button:hover {
    background: #C9A86A !important; color: #0B1017 !important; border-color: #C9A86A !important;
}
[data-testid="stDataFrame"] { border: 1px solid rgba(184,193,204,.16); border-radius: 6px; overflow: hidden; }
[data-testid="stFileUploaderDropzone"] { background: rgba(20,35,59,.45); border-color: rgba(201,168,106,.35); border-radius: 6px; }
[data-baseweb="select"] > div, .stTextInput input, .stDateInput input {
    background: #121A24 !important; border-color: rgba(184,193,204,.22) !important; color: #F4F1EA !important;
}
hr { border-color: rgba(184,193,204,.13) !important; }
@media (max-width: 900px) {
    .page-title { font-size: 24px; }
    .metric-value { font-size: 18px; }
    .main .block-container { padding-left: 1rem; padding-right: 1rem; }
}
.login-shell { text-align: center; padding: 5vh 0 18px; }
.login-monogram {
    width: 54px; height: 54px; display: grid; place-items: center; margin: 0 auto 16px;
    border: 1px solid var(--mp-gold); border-radius: 5px; color: var(--mp-gold-soft);
    background: linear-gradient(145deg, rgba(201,168,106,.14), rgba(47,163,122,.06));
    font-size: 18px; font-weight: 700;
}
.login-title { color: var(--mp-text); font-size: 28px; font-weight: 700; }
.login-subtitle { color: var(--mp-muted); font-size: 13px; margin-top: 6px; }
[data-testid="stForm"] {
    background: rgba(18,26,36,.88); border: 1px solid rgba(201,168,106,.25);
    border-radius: 7px; padding: 22px; box-shadow: 0 18px 50px rgba(0,0,0,.30);
}</style>
"""



DEMO_EMAIL = os.getenv("DEMO_EMAIL", "demo@multprivate.com.br")
DEMO_PASSWORD = os.getenv("DEMO_PASSWORD", "demo123")


def render_login() -> None:
    _, center, _ = st.columns([1, 1.05, 1])
    with center:
        st.markdown(
            '<div class="login-shell"><div class="login-monogram">MP</div>'
            '<div class="login-title">Acesso ao portal</div>'
            '<div class="login-subtitle">Mult Private Asset Analytics & Advisory</div></div>',
            unsafe_allow_html=True,
        )
        with st.form("login_form", clear_on_submit=False):
            email = st.text_input("Email", placeholder="nome@empresa.com")
            password = st.text_input("Senha", type="password", placeholder="Digite sua senha")
            submitted = st.form_submit_button("Entrar", width="stretch")
        if st.button(
            f"Acesso demonstrativo  |  {DEMO_EMAIL}  |  Senha: {DEMO_PASSWORD}",
            key="demo_access",
            width="stretch",
        ):
            st.session_state.authenticated = True
            st.session_state.login_error = False
            st.rerun()
        if submitted:
            email_ok = hmac.compare_digest(email.strip().casefold(), DEMO_EMAIL.casefold())
            password_ok = hmac.compare_digest(password, DEMO_PASSWORD)
            if email_ok and password_ok:
                st.session_state.authenticated = True
                st.session_state.login_error = False
                st.rerun()
            else:
                st.session_state.login_error = True
        if st.session_state.login_error:
            st.error("Email ou senha inválidos.")
        st.caption("Ambiente demonstrativo. Não utilize credenciais pessoais.")

def initialize_state() -> None:
    st.session_state.setdefault("authenticated", False)
    st.session_state.setdefault("login_error", False)
    st.session_state.setdefault("uploaded_df", None)
    st.session_state.setdefault("data_source", "Base demonstrativa patrimonial")


@st.cache_data(show_spinner=False)
def get_default_data() -> pd.DataFrame:
    return load_default_data()


def current_data() -> pd.DataFrame:
    if st.session_state.uploaded_df is not None:
        return st.session_state.uploaded_df.copy()
    return get_default_data().copy()


def render_brand() -> None:
    st.markdown("""
    <div class="brand-block"><div class="brand-mark">
        <div class="brand-monogram">MP</div>
        <div><div class="brand-name">MULT PRIVATE</div><div class="brand-subtitle">Asset Analytics & Advisory</div></div>
    </div></div>
    """, unsafe_allow_html=True)


def render_header(title: str, subtitle: str, eyebrow: str = "Wealth Intelligence") -> None:
    st.markdown(
        f'<div class="page-eyebrow">{eyebrow}</div><div class="page-title">{title}</div><div class="page-subtitle">{subtitle}</div>',
        unsafe_allow_html=True,
    )


def metric_card(label: str, value: str, detail: str, accent: str = "") -> None:
    st.markdown(
        f'<div class="metric-card {accent}"><div class="metric-label">{label}</div><div class="metric-value">{value}</div><div class="metric-detail">{detail}</div></div>',
        unsafe_allow_html=True,
    )


def render_kpis(df: pd.DataFrame) -> dict:
    kpis = calculate_kpis(df)
    cols = st.columns(6)
    cards = [
        ("AUM total", format_compact_currency(kpis["aum"]), "Patrimônio ativo", ""),
        ("Clientes ativos", f'{kpis["active_clients"]:,}'.replace(",", "."), "Relacionamentos com posição", "emerald"),
        ("Ticket médio", format_compact_currency(kpis["average_ticket"]), "Por cliente ativo", ""),
        ("Captação mensal", format_compact_currency(kpis["net_inflow"]), f'{format_percent(kpis["aum_growth"])} sobre o AUM', "emerald"),
        ("Operações", f'{kpis["operations"]:,}'.replace(",", "."), "Movimentações registradas", ""),
        ("Ativo líder", str(kpis["top_asset"]), "Maior volume alocado", "emerald"),
    ]
    for column, card in zip(cols, cards):
        with column:
            metric_card(*card)
    return kpis


def render_filters(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    min_date, max_date = get_date_bounds(df)
    with st.sidebar:
        st.markdown("### Filtros da carteira")
        period = st.date_input("Período", value=(min_date, max_date), min_value=min_date, max_value=max_date)
        start_date, end_date = period if isinstance(period, tuple) and len(period) == 2 else (min_date, max_date)
        categories = st.multiselect("Classe de ativo", sorted(df["Categoria"].unique()))
        products = st.multiselect("Produto", sorted(df["Produto"].unique()))
        cities = st.multiselect("Praça", sorted(df["Cidade"].unique()))
        statuses = st.multiselect("Status", sorted(df["Status"].unique()))
        advisors = st.multiselect("Assessor", sorted(df["Assessor"].unique()))
        search = st.text_input("Busca", placeholder="Cliente, ativo ou transação")
    filtered = apply_filters(df, start_date, end_date, cities, categories, products, statuses, advisors, search)
    filters = {
        "Período": f"{start_date:%d/%m/%Y} a {end_date:%d/%m/%Y}", "Classe de ativo": categories,
        "Produto": products, "Praça": cities, "Status": statuses, "Assessor": advisors, "Busca": search,
    }
    return filtered, filters


def render_context(df: pd.DataFrame) -> None:
    latest = df["Data"].max()
    st.markdown(
        f'<div class="context-strip"><span><strong>Fonte:</strong> {st.session_state.data_source}</span><span><strong>Data-base:</strong> {latest:%d/%m/%Y}</span><span><strong>Registros exibidos:</strong> {len(df):,}</span></div>'.replace(",", "."),
        unsafe_allow_html=True,
    )


def render_dashboard(df: pd.DataFrame) -> None:
    render_header("Consolidação patrimonial", "Visão executiva do patrimônio, captação e distribuição das carteiras assessoradas.")
    render_context(df)
    kpis = render_kpis(df)
    st.markdown('<div class="section-heading">Evolução e composição do portfólio</div>', unsafe_allow_html=True)
    left, right = st.columns([1.35, 1])
    with left: st.plotly_chart(aum_evolution_chart(df), width="stretch")
    with right: st.plotly_chart(transaction_status_chart(df), width="stretch")
    left, right = st.columns(2)
    with left: st.plotly_chart(allocation_by_asset_class(df), width="stretch")
    with right: st.plotly_chart(top_allocated_assets(df), width="stretch")
    st.markdown('<div class="section-heading">Posições relevantes</div>', unsafe_allow_html=True)
    active = df[df["Status"] == "Ativo"]
    active = active if not active.empty else df
    summary = active.groupby(["Categoria", "Produto"], as_index=False).agg(Operações=("ID da Transação", "count"), Patrimônio=("Valor Total", "sum")).nlargest(12, "Patrimônio")
    summary["Patrimônio alocado"] = summary["Patrimônio"].map(format_currency)
    st.dataframe(summary.drop(columns="Patrimônio"), width="stretch", hide_index=True)
    st.caption(f"Patrimônio ativo consolidado no recorte: {format_currency(kpis['aum'])}")


def render_movements(df: pd.DataFrame) -> None:
    render_header("Movimentações da carteira", "Consulta operacional das transações e posições registradas.", "Portfolio Operations")
    render_context(df)
    controls = st.columns([1.3, 1, 2])
    with controls[0]: sort_column = st.selectbox("Ordenar por", df.columns.tolist(), index=df.columns.get_loc("Data"))
    with controls[1]: sort_order = st.selectbox("Ordem", ["Mais recentes", "Mais antigas"])
    sorted_df = df.sort_values(sort_column, ascending=sort_order == "Mais antigas")
    st.dataframe(sorted_df, width="stretch", hide_index=True, height=590)
    st.download_button("Baixar consulta em CSV", build_csv(sorted_df), "movimentacoes_mult_private.csv", "text/csv", width="stretch")


def render_analytics(df: pd.DataFrame) -> None:
    render_header("Analytics de portfólio", "Distribuição de patrimônio por ativo, praça e assessor.", "Portfolio Analytics")
    render_context(df)
    if df.empty:
        st.warning("Nenhuma posição encontrada para os filtros atuais.")
        return
    left, right = st.columns(2)
    with left:
        st.plotly_chart(aum_evolution_chart(df), width="stretch")
        st.plotly_chart(top_allocated_assets(df), width="stretch")
        st.plotly_chart(advisor_aum_performance(df), width="stretch")
    with right:
        st.plotly_chart(allocation_by_asset_class(df), width="stretch")
        st.plotly_chart(transaction_status_chart(df), width="stretch")
        st.plotly_chart(city_allocation_ranking(df), width="stretch")


def render_reports(df: pd.DataFrame, filters: dict) -> None:
    render_header("Relatórios executivos", "Exporte a posição consolidada para comitês, assessores e auditoria.", "Reporting Center")
    render_context(df)
    if df.empty:
        st.warning("Não há dados para gerar relatório neste recorte.")
        return
    kpis = render_kpis(df)
    filter_summary = summarize_filters(filters)
    st.markdown('<div class="section-heading">Escopo da consolidação</div>', unsafe_allow_html=True)
    st.write(" · ".join(filter_summary))
    with st.spinner("Preparando arquivos executivos..."):
        csv_data = build_csv(df)
        excel_data = build_excel(df, kpis, filter_summary)
        pdf_data = build_pdf(df, kpis, filter_summary)
    columns = st.columns(3)
    with columns[0]: st.download_button("Baixar CSV", csv_data, "mult_private_consolidado.csv", "text/csv", width="stretch")
    with columns[1]: st.download_button("Baixar Excel", excel_data, "mult_private_consolidado.xlsx", "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", width="stretch")
    with columns[2]: st.download_button("Baixar PDF", pdf_data, "mult_private_consolidado.pdf", "application/pdf", width="stretch")
    st.success("Relatórios atualizados com os filtros selecionados.")


def render_upload() -> None:
    render_header("Integração de base", "Carregue uma posição financeira em CSV ou Excel e valide o layout antes da consolidação.", "Data Integration")
    st.markdown('<div class="section-heading">Layout obrigatório</div>', unsafe_allow_html=True)
    st.code(", ".join(REQUIRED_COLUMNS), language="text")
    uploaded_file = st.file_uploader("Arquivo de operações", type=["csv", "xlsx", "xls"])
    if uploaded_file is not None:
        with st.spinner("Validando estrutura e tipos de dados..."):
            dataframe, errors = read_uploaded_file(uploaded_file)
        if errors:
            for error in errors: st.error(error)
        elif dataframe is not None:
            st.session_state.uploaded_df = dataframe
            st.session_state.data_source = uploaded_file.name
            st.success(f"Base integrada: {len(dataframe):,} operações válidas.".replace(",", "."))
            st.dataframe(dataframe.head(30), width="stretch", hide_index=True)
    if st.button("Restaurar base demonstrativa", width="stretch"):
        st.session_state.uploaded_df = None
        st.session_state.data_source = "Base demonstrativa patrimonial"
        st.cache_data.clear()
        st.success("Base demonstrativa restaurada.")


def main() -> None:
    initialize_state()
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)
    if not st.session_state.authenticated:
        render_login()
        return
    with st.sidebar:
        render_brand()
        menu = st.radio("Navegação", ["Visão patrimonial", "Movimentações", "Analytics", "Relatórios", "Integração de base"], label_visibility="collapsed")
        st.markdown("---")
        st.caption("Ambiente demonstrativo · Dados fictícios")
        if st.button("Sair", width="stretch"):
            st.session_state.authenticated = False
            st.session_state.uploaded_df = None
            st.rerun()
    with st.spinner("Consolidando posições financeiras..."):
        df = current_data()
    if df.empty:
        st.error("A base patrimonial está vazia.")
        return
    if menu == "Integração de base":
        render_upload()
        return
    filtered_df, filters = render_filters(df)
    if filtered_df.empty:
        render_header("Nenhum resultado", "Revise os filtros selecionados para retornar posições.")
        st.warning("Não há operações no recorte atual.")
        return
    if menu == "Visão patrimonial": render_dashboard(filtered_df)
    elif menu == "Movimentações": render_movements(filtered_df)
    elif menu == "Analytics": render_analytics(filtered_df)
    elif menu == "Relatórios": render_reports(filtered_df, filters)


if __name__ == "__main__":
    main()
