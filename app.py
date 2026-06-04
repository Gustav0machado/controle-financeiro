from datetime import date

import pandas as pd
import streamlit as st
from streamlit.errors import StreamlitSecretNotFoundError

from db import add_transacao, delete_transacao, init_db, list_transacoes
from excel_utils import export_transacoes_to_excel, import_transacoes_from_excel
from pdf_utils import generate_pdf_report
import plotly.express as px

from openpyxl.styles import Font, Alignment
import openpyxl

st.set_page_config(page_title="Controle Financeiro", page_icon="💰", layout="wide")
init_db()

st.title("💰 Controle Financeiro")
st.caption("Python + SQLite + Excel")

try:
    APP_PASSWORD = st.secrets["APP_PASSWORD"]
except (StreamlitSecretNotFoundError, KeyError):
    APP_PASSWORD = "1234"
if "authenticated" not in st.session_state:
    st.session_state.authenticated = False

with st.sidebar:
    st.header("Login")
    if not st.session_state.authenticated:
        senha_digitada = st.text_input("Senha", type="password")
        if st.button("Entrar"):
            if senha_digitada == APP_PASSWORD:
                st.session_state.authenticated = True
                st.success("Login realizado.")
                st.rerun()
            else:
                st.error("Senha incorreta.")
    else:
        st.success("Acesso liberado.")
        if st.button("Sair"):
            st.session_state.authenticated = False
            st.rerun()

if not st.session_state.authenticated:
    st.warning("Digite a senha no menu lateral para acessar o sistema.")
    st.stop()

with st.sidebar:
    st.divider()
    st.header("Nova transacao")
    with st.form("form_transacao", clear_on_submit=True):
        data = st.date_input("Data", value=date.today())
        descricao = st.text_input("Descricao")
        categoria = st.text_input("Categoria", value="Geral")
        tipo = st.selectbox("Tipo", ["Receita", "Despesa"])
        valor = st.number_input("Valor", min_value=0.0, step=10.0, format="%.2f")
        submitted = st.form_submit_button("Salvar")

    if submitted:
        if not descricao.strip():
            st.error("Informe uma descricao.")
        else:
            add_transacao(
                data=str(data),
                descricao=descricao.strip(),
                categoria=categoria.strip() or "Geral",
                tipo=tipo,
                valor=float(valor),
            )
            st.success("Transacao salva.")
            st.rerun()

    st.divider()
    st.subheader("Importar Excel")
    uploaded = st.file_uploader("Selecione .xlsx", type=["xlsx"])
    if uploaded is not None and st.button("Importar planilha"):
        inserted, errors = import_transacoes_from_excel(uploaded)
        if inserted:
            st.success(f"{inserted} registro(s) importado(s).")
        if errors:
            st.warning("Algumas linhas falharam:")
            for err in errors[:10]:
                st.write(f"- {err}")
        st.rerun()

rows = list_transacoes()
df = pd.DataFrame(rows, columns=["id", "data", "descricao", "categoria", "tipo", "valor"])

st.subheader("Resumo")
if not df.empty:
    df["data"] = pd.to_datetime(df["data"], errors="coerce")
    df["valor"] = pd.to_numeric(df["valor"])
    receitas = df.loc[df["tipo"] == "Receita", "valor"].sum()
    despesas = df.loc[df["tipo"] == "Despesa", "valor"].sum()
    saldo = receitas - despesas

    c1, c2, c3 = st.columns(3)
    c1.metric("Receitas", f"R$ {receitas:,.2f}")
    c2.metric("Despesas", f"R$ {despesas:,.2f}")
    c3.metric("Saldo", f"R$ {saldo:,.2f}")
else:
    st.info("Sem dados ainda. Cadastre uma transacao.")

st.subheader("Grafico mensal")
if not df.empty:
    df["data"] = pd.to_datetime(df["data"], errors="coerce")

    grafico = df.dropna(subset=["data"]).copy()
    grafico["mes"] = grafico["data"].dt.to_period("M").astype(str)

    grafico = grafico.groupby(["mes", "tipo"])["valor"].sum().reset_index()

    fig = px.bar(
        grafico,
        x="mes",
        y="valor",
        color="tipo",
        barmode="group",
        title="📊 Movimentação Mensal"
    )

    st.plotly_chart(fig, use_container_width=True)

st.subheader("Movimentacoes")
if df.empty:
    st.stop()

filtro_tipo = st.selectbox("Filtrar tipo", ["Todos", "Receita", "Despesa"])
categorias = ["Todas"] + sorted(df["categoria"].dropna().unique().tolist())
filtro_categoria = st.selectbox("Filtrar categoria", categorias)
data_min = df["data"].min().date()
data_max = df["data"].max().date()
periodo = st.date_input("Periodo (inicio e fim)", value=(data_min, data_max), min_value=data_min, max_value=data_max)

filtered = df.copy()
if filtro_tipo != "Todos":
    filtered = filtered[filtered["tipo"] == filtro_tipo]
if filtro_categoria != "Todas":
    filtered = filtered[filtered["categoria"] == filtro_categoria]
if isinstance(periodo, tuple) and len(periodo) == 2:
    inicio, fim = periodo
    filtered = filtered[(filtered["data"].dt.date >= inicio) & (filtered["data"].dt.date <= fim)]
else:
    inicio = data_min
    fim = data_max

filtered = filtered.sort_values(by=["data", "id"], ascending=[False, False])
filtered["data"] = filtered["data"].dt.date.astype(str)

st.dataframe(filtered, use_container_width=True, hide_index=True)

excel_bytes = export_transacoes_to_excel(filtered)
st.download_button(
    label="Exportar filtrado para Excel",
    data=excel_bytes,
    file_name="relatorio_financeiro.xlsx",
    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
)

receitas_periodo = filtered.loc[filtered["tipo"] == "Receita", "valor"].sum()
despesas_periodo = filtered.loc[filtered["tipo"] == "Despesa", "valor"].sum()
saldo_periodo = receitas_periodo - despesas_periodo
pdf_bytes = generate_pdf_report(
    filtered,
    str(inicio),
    str(fim),
    float(receitas_periodo),
    float(despesas_periodo),
    float(saldo_periodo),
)
st.download_button(
    label="Exportar relatorio em PDF",
    data=pdf_bytes,
    file_name="relatorio_financeiro.pdf",
    mime="application/pdf",
)

st.markdown("### Excluir transacao")
ids = filtered["id"].tolist()
if ids:
    selected_id = st.selectbox("ID para excluir", ids)
    if st.button("Excluir selecionada"):
        delete_transacao(int(selected_id))
        st.success("Transacao excluida.")
        st.rerun()
