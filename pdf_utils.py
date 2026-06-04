from io import BytesIO

import pandas as pd
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas


def _format_currency(value: float) -> str:
    return f"R$ {value:,.2f}"


def generate_pdf_report(
    df: pd.DataFrame, start_date: str, end_date: str, receitas: float, despesas: float, saldo: float
) -> bytes:
    buffer = BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4

    y = height - 50
    pdf.setFont("Helvetica-Bold", 16)
    pdf.drawString(50, y, "Relatorio Financeiro")
    y -= 20

    pdf.setFont("Helvetica", 10)
    pdf.drawString(50, y, f"Periodo: {start_date} ate {end_date}")
    y -= 20
    pdf.drawString(
        50,
        y,
        f"Receitas: {_format_currency(receitas)} | Despesas: {_format_currency(despesas)} | Saldo: {_format_currency(saldo)}",
    )
    y -= 30

    headers = ["Data", "Descricao", "Categoria", "Tipo", "Valor"]
    positions = [50, 120, 300, 420, 480]
    pdf.setFont("Helvetica-Bold", 10)
    for pos, header in zip(positions, headers):
        pdf.drawString(pos, y, header)
    y -= 15
    pdf.setFont("Helvetica", 9)

    for _, row in df.iterrows():
        if y < 60:
            pdf.showPage()
            y = height - 50
            pdf.setFont("Helvetica-Bold", 10)
            for pos, header in zip(positions, headers):
                pdf.drawString(pos, y, header)
            y -= 15
            pdf.setFont("Helvetica", 9)

        pdf.drawString(50, y, str(row["data"])[:10])
        pdf.drawString(120, y, str(row["descricao"])[:30])
        pdf.drawString(300, y, str(row["categoria"])[:20])
        pdf.drawString(420, y, str(row["tipo"])[:10])
        pdf.drawRightString(560, y, _format_currency(float(row["valor"])))
        y -= 14

    pdf.save()
    buffer.seek(0)
    return buffer.read()
