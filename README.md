# Mult Private - Asset Analytics & Advisory Portal

Portal demonstrativo de wealth management para consolidação patrimonial, análise de AUM, acompanhamento de captação, consulta de movimentações e geração de relatórios executivos.

> Este projeto usa dados fictícios e não representa posições reais de clientes, recomendações de investimento ou integração oficial com instituições financeiras.

## Tecnologias

- Python 3.12+
- Streamlit
- Pandas
- NumPy
- Plotly
- OpenPyXL
- ReportLab
- CSV e Excel

## Funcionalidades

- Visão patrimonial com AUM, clientes ativos, ticket médio, captação mensal, crescimento e ativo líder.
- Filtros por período, classe de ativo, produto, praça, status, assessor e busca textual.
- Analytics de alocação por classe, ativo, cidade, assessor e status.
- Consulta e ordenação das movimentações da carteira.
- Upload de bases CSV ou Excel com validação de colunas e tipos.
- Exportação do recorte filtrado em CSV, Excel formatado e PDF executivo.
- Base demonstrativa com 1.500 operações e presença concentrada em praças do Ceará.

## Estrutura

```text
data/
  vendas.csv
reports/
  relatorio.pdf
src/
  charts.py
  data_generator.py
  data_loader.py
  reports.py
  utils.py
app.py
requirements.txt
```

## Como executar

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py
```

Neste workspace:

```powershell
.\.venv\Scripts\streamlit.cmd run app.py
```

## Layout obrigatório para upload

```text
ID da Transação, Data, Cliente, Cidade, Produto, Categoria, Quantidade,
Valor Unitário, Valor Total, Status, Assessor
```

Status aceitos na base demonstrativa: `Ativo`, `Resgatado`, `Pendente` e `Cancelado`.

## Acesso demonstrativo

Credenciais padrão para o ambiente local:

```text
Email: demo@multprivate.com.br
Senha: demo123
```

Para substituir as credenciais sem alterar o código, configure as variáveis antes de iniciar:

```powershell
$env:DEMO_EMAIL="seu-email@empresa.com"
$env:DEMO_PASSWORD="uma-senha-segura"
streamlit run app.py
```

O arquivo `.env.example` documenta as variáveis esperadas. O login atual é apenas demonstrativo e deve ser substituído por autenticação real antes de uso em produção.
