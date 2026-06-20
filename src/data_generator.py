from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd


PRODUCTS = {
    "Renda Fixa": [
        ("CDB Safra Pós-Fixado", 1_000.00), ("LCI Banco do Brasil IPCA+", 1_000.00),
        ("LCA Caixa Econômica", 1_000.00), ("Tesouro Selic", 145.00),
    ],
    "Renda Variável": [
        ("Ações Vale (VALE3)", 68.50), ("Ações Petrobras (PETR4)", 38.20),
        ("FII HGLG11 (Galpões)", 162.40), ("FII KNIP11 (Crédito)", 94.80),
    ],
    "Fundos de Investimento": [
        ("Fundo Verde Multimercado", 5_000.00), ("Fundo Safra Galileo", 1_000.00),
        ("Fundo IP Participações", 2_500.00), ("Fundo Real Investor FIA", 500.00),
    ],
    "Previdência Privada": [
        ("PGBL Safra IPCA", 1_000.00), ("VGBL Multipat Pós-Fixado", 2_000.00),
        ("VGBL Icatu Conservador", 500.00),
    ],
    "Seguros": [
        ("Seguro de Vida Resgatável", 450.00), ("Seguro Vida Individual", 200.00),
        ("Seguro Patrimonial Multirrisco", 1_250.00),
    ],
    "Câmbio & Crédito": [
        ("Câmbio Dólar (USD)", 5.35), ("Câmbio Euro (EUR)", 6.10),
        ("Crédito Estruturado Safra", 50_000.00), ("Financiamento Imobiliário", 180_000.00),
    ],
}

CITIES = ["Fortaleza", "Eusébio", "Aquiraz", "Sobral", "Juazeiro do Norte", "São Paulo", "Recife", "Salvador", "Brasília"]
CITY_WEIGHTS = [0.34, 0.12, 0.09, 0.08, 0.07, 0.12, 0.07, 0.06, 0.05]
ADVISORS = ["Alexandre Nogueira", "Beatriz Costa", "Camila Vasconcelos", "Felipe Aragão", "Mariana Sampaio", "Rodrigo Mello"]
STATUS = ["Ativo", "Resgatado", "Pendente", "Cancelado"]
STATUS_WEIGHTS = [0.78, 0.12, 0.07, 0.03]
CATEGORY_WEIGHTS = [0.29, 0.17, 0.22, 0.13, 0.08, 0.11]


def _quantity_for(category: str, product: str, rng: np.random.Generator) -> int:
    if category == "Renda Fixa": return int(rng.integers(10, 180))
    if category == "Renda Variável": return int(rng.integers(80, 2_500))
    if category == "Fundos de Investimento": return int(rng.integers(5, 90))
    if category == "Previdência Privada": return int(rng.integers(6, 60))
    if category == "Seguros": return int(rng.integers(1, 8))
    if "Câmbio" in product: return int(rng.integers(5_000, 80_000))
    return int(rng.integers(1, 7))


def generate_financial_data(rows: int = 1500, seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    dates = pd.date_range(end=pd.Timestamp.today().normalize(), periods=730, freq="D")
    categories = list(PRODUCTS.keys())
    clients = [f"Cliente Private MP-{index:04d}" for index in range(1, 241)]
    records = []
    for index in range(1, rows + 1):
        category = str(rng.choice(categories, p=CATEGORY_WEIGHTS))
        product, base_price = PRODUCTS[category][rng.integers(len(PRODUCTS[category]))]
        quantity = _quantity_for(category, product, rng)
        unit_price = max(round(base_price * float(rng.normal(1.0, 0.045)), 2), 1.0)
        status = str(rng.choice(STATUS, p=STATUS_WEIGHTS))
        total = round(quantity * unit_price, 2)
        if status == "Cancelado": total = 0.0
        elif status == "Resgatado": total = round(total * float(rng.uniform(0.96, 1.22)), 2)
        records.append({
            "ID da Transação": f"MTP-{index:06d}", "Data": dates[rng.integers(len(dates))],
            "Cliente": str(rng.choice(clients)), "Cidade": str(rng.choice(CITIES, p=CITY_WEIGHTS)),
            "Produto": product, "Categoria": category, "Quantidade": quantity,
            "Valor Unitário": unit_price, "Valor Total": total, "Status": status,
            "Assessor": str(rng.choice(ADVISORS)),
        })
    return pd.DataFrame(records).sort_values("Data").reset_index(drop=True)


def ensure_seed_data(path: Path, rows: int = 1500) -> pd.DataFrame:
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        return pd.read_csv(path, encoding="utf-8-sig")
    df = generate_financial_data(rows=rows)
    df.to_csv(path, index=False, encoding="utf-8-sig")
    return df
