# Controle Financeiro (Streamlit)

Projeto simples de controle financeiro com Python, SQLite, Excel e PDF.

## Funcionalidades

- Cadastro de receitas e despesas
- Armazenamento em banco SQLite local
- Filtros por tipo e categoria
- Filtro por periodo (data inicial e final)
- Resumo com receitas, despesas e saldo
- Grafico mensal de receitas e despesas
- Login simples por senha
- Importacao de planilha Excel (`.xlsx`)
- Exportacao para Excel do resultado filtrado
- Exportacao do relatorio em PDF
- Exclusao de transacao por ID

## Como rodar

1. Entre na pasta do projeto:

```powershell
cd c:\Users\note\Desktop\cursor\financeiro_streamlit
```

2. (Opcional) Crie e ative um ambiente virtual:

```powershell
python -m venv .venv
.\.venv\Scripts\activate
```

3. Instale as dependencias:

```powershell
pip install -r requirements.txt
```

4. Execute:

```powershell
streamlit run app.py
```

## Senha de acesso

- Senha padrao: `1234`
- Para trocar, crie `.streamlit/secrets.toml` com:

```toml
APP_PASSWORD = "sua_senha_aqui"
```

## Layout esperado para importacao Excel

Sua planilha deve conter estas colunas (em qualquer ordem, sem diferenca de maiusculas/minusculas):

- `data`
- `descricao`
- `categoria`
- `tipo` (`Receita` ou `Despesa`)
- `valor`
