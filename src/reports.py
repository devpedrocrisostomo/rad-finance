from __future__ import annotations

from datetime import datetime
from io import BytesIO
from pathlib import Path

import pandas as pd
from openpyxl.styles import Alignment, Font, PatternFill
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from src.utils import format_currency, format_percent

REPORTS_DIR = Path("reports")
DARK_BLUE = "14233B"
GOLD = "C9A86A"


def build_csv(df: pd.DataFrame) -> bytes:
    return df.to_csv(index=False).encode("utf-8-sig")


def build_excel(df: pd.DataFrame, kpis: dict, filters: list[str]) -> bytes:
    output = BytesIO()
    indicators = pd.DataFrame([
        {"Indicador": "Patrimônio sob assessoria (AUM)", "Valor": kpis["aum"]},
        {"Indicador": "Clientes ativos", "Valor": kpis["active_clients"]},
        {"Indicador": "Ticket médio por cliente", "Valor": kpis["average_ticket"]},
        {"Indicador": "Captação líquida no último mês", "Valor": kpis["net_inflow"]},
        {"Indicador": "Crescimento mensal do AUM (%)", "Valor": kpis["aum_growth"]},
        {"Indicador": "Operações registradas", "Valor": kpis["operations"]},
        {"Indicador": "Ativo líder", "Valor": kpis["top_asset"]},
    ])
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        indicators.to_excel(writer, index=False, sheet_name="KPIs do Portfólio")
        pd.DataFrame({"Filtros aplicados": filters}).to_excel(writer, index=False, sheet_name="Filtros")
        df.to_excel(writer, index=False, sheet_name="Histórico de Alocações")
        for worksheet in writer.book.worksheets:
            worksheet.freeze_panes = "A2"
            worksheet.auto_filter.ref = worksheet.dimensions
            for cell in worksheet[1]:
                cell.fill = PatternFill("solid", fgColor=DARK_BLUE)
                cell.font = Font(color=GOLD, bold=True)
                cell.alignment = Alignment(horizontal="center")
            for column in worksheet.columns:
                letter = column[0].column_letter
                worksheet.column_dimensions[letter].width = min(max(len(str(cell.value or "")) for cell in column) + 3, 42)
    return output.getvalue()


def build_pdf(df: pd.DataFrame, kpis: dict, filters: list[str]) -> bytes:
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    output = BytesIO()
    doc = SimpleDocTemplate(output, pagesize=landscape(A4), rightMargin=26, leftMargin=26, topMargin=24, bottomMargin=24)
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle("TitlePrivate", parent=styles["Title"], textColor=colors.HexColor("#14233B"), fontSize=20)
    section_style = ParagraphStyle("SectionPrivate", parent=styles["Heading2"], textColor=colors.HexColor("#8B6A32"), fontSize=12)
    elements = [
        Paragraph("Mult Private - Relatório de Consolidação Patrimonial", title_style),
        Paragraph(f"Posição gerada em {datetime.now():%d/%m/%Y às %H:%M}", styles["Normal"]),
        Spacer(1, 10), Paragraph("Parâmetros da análise", section_style),
    ]
    elements.extend(Paragraph(item, styles["Normal"]) for item in filters)
    kpi_data = [
        ["AUM", format_currency(kpis["aum"]), "Clientes ativos", kpis["active_clients"]],
        ["Ticket médio", format_currency(kpis["average_ticket"]), "Captação mensal", format_currency(kpis["net_inflow"])],
        ["Crescimento AUM", format_percent(kpis["aum_growth"]), "Operações", kpis["operations"]],
        ["Ativo líder", kpis["top_asset"], "Data-base", f"{df['Data'].max():%d/%m/%Y}"],
    ]
    kpi_table = Table(kpi_data, colWidths=[110, 165, 115, 190])
    kpi_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#F3F0E9")),
        ("TEXTCOLOR", (0, 0), (-1, -1), colors.HexColor("#14233B")),
        ("FONTNAME", (0, 0), (-1, -1), "Helvetica"),
        ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
        ("FONTNAME", (2, 0), (2, -1), "Helvetica-Bold"),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#C9A86A")),
        ("PADDING", (0, 0), (-1, -1), 7),
    ]))
    elements.extend([Spacer(1, 12), Paragraph("Indicadores do portfólio", section_style), kpi_table, Spacer(1, 14)])
    active = df[df["Status"] == "Ativo"]
    active = active if not active.empty else df
    summary = active.groupby(["Categoria", "Produto"], as_index=False).agg(Operações=("ID da Transação", "count"), Patrimônio=("Valor Total", "sum")).nlargest(15, "Patrimônio")
    table_data = [["Classe", "Produto", "Operações", "Patrimônio alocado"]]
    for _, row in summary.iterrows():
        table_data.append([row["Categoria"], row["Produto"], int(row["Operações"]), format_currency(float(row["Patrimônio"]))])
    table = Table(table_data, repeatRows=1, colWidths=[150, 290, 80, 145])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#14233B")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.HexColor("#E4C789")),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F3F0E9")]),
        ("GRID", (0, 0), (-1, -1), 0.3, colors.HexColor("#B8C1CC")),
        ("FONTSIZE", (0, 0), (-1, -1), 8), ("PADDING", (0, 0), (-1, -1), 5),
    ]))
    elements.extend([Paragraph("Resumo de alocações ativas", section_style), table])
    doc.build(elements)
    pdf_bytes = output.getvalue()
    (REPORTS_DIR / "relatorio.pdf").write_bytes(pdf_bytes)
    return pdf_bytes
