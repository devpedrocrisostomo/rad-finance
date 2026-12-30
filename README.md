# Mult Private

Painel financeiro feito em Python e Streamlit para acompanhar uma carteira de investimentos: patrimônio, captação, movimentações e relatórios.

> Todos os dados são fictícios. O projeto não representa clientes reais, não é recomendação de investimento e não tem ligação com instituições financeiras.

![Painel do Mult Private com indicadores e gráficos da carteira](docs/painel.png)

## Funcionalidades

- Indicadores de patrimônio, clientes ativos, ticket médio e captação do mês.
- Filtros por período, classe de ativo, produto, cidade, status e assessor.
- Gráficos por classe, ativo, cidade, assessor e status.
- Importação de CSV ou Excel, com validação das colunas e dos tipos.
- Exportação do recorte filtrado em CSV, Excel e PDF.
- Base de exemplo com 1.500 operações.

## Tecnologias

Python 3.12, Streamlit, Pandas, NumPy, Plotly, OpenPyXL e ReportLab.

## Estrutura

```text
app.py      Telas e navegação
src/        Gráficos, leitura de dados, relatórios e cálculos
data/       Base de exemplo
```

## Como executar

```bash
python -m venv .venv
source .venv/bin/activate      # no Windows: .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py
```

Acesso de teste: `demo@multprivate.com.br` com a senha `demo123`. Para trocar, defina `DEMO_EMAIL` e `DEMO_PASSWORD` no ambiente, como mostra o `.env.example`. Esse login serve só para a demonstração.

## Formato do arquivo para importação

```text
ID da Transação, Data, Cliente, Cidade, Produto, Categoria, Quantidade,
Valor Unitário, Valor Total, Status, Assessor
```

O status pode ser `Ativo`, `Resgatado`, `Pendente` ou `Cancelado`.

## Autor

Pedro Crisóstomo · [LinkedIn](https://www.linkedin.com/in/pedro-cris%C3%B3stomo-190191326) · [GitHub](https://github.com/devpedrocrisostomo)
