from io import BytesIO

import pandas as pd

from db import add_transacao


EXPECTED_COLUMNS = ["data", "descricao", "categoria", "tipo", "valor"]


def import_transacoes_from_excel(uploaded_file) -> tuple[int, list[str]]:
    df = pd.read_excel(uploaded_file)
    errors: list[str] = []

    normalized = {col.lower().strip(): col for col in df.columns}
    missing = [col for col in EXPECTED_COLUMNS if col not in normalized]
    if missing:
        return 0, [f"Colunas ausentes no Excel: {', '.join(missing)}"]

    df = df[[normalized[col] for col in EXPECTED_COLUMNS]]
    df.columns = EXPECTED_COLUMNS

    inserted = 0
    for idx, row in df.iterrows():
        try:
            tipo = str(row["tipo"]).strip().title()
            if tipo not in ("Receita", "Despesa"):
                raise ValueError("tipo deve ser Receita ou Despesa")

            add_transacao(
                data=str(pd.to_datetime(row["data"]).date()),
                descricao=str(row["descricao"]).strip(),
                categoria=str(row["categoria"]).strip(),
                tipo=tipo,
                valor=float(row["valor"]),
            )
            inserted += 1
        except Exception as exc:
            errors.append(f"Linha {idx + 2}: {exc}")

    return inserted, errors


def export_transacoes_to_excel(df: pd.DataFrame) -> bytes:
    output = BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="transacoes")
    output.seek(0)
    return output.read()
