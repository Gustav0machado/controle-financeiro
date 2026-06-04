import sqlite3
from pathlib import Path


DB_PATH = Path(__file__).parent / "financeiro.db"


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    with get_connection() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS transacoes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                data TEXT NOT NULL,
                descricao TEXT NOT NULL,
                categoria TEXT NOT NULL,
                tipo TEXT NOT NULL CHECK (tipo IN ('Receita', 'Despesa')),
                valor REAL NOT NULL CHECK (valor >= 0)
            )
            """
        )
        conn.commit()


def add_transacao(
    data: str, descricao: str, categoria: str, tipo: str, valor: float
) -> None:
    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO transacoes (data, descricao, categoria, tipo, valor)
            VALUES (?, ?, ?, ?, ?)
            """,
            (data, descricao, categoria, tipo, valor),
        )
        conn.commit()


def list_transacoes() -> list[sqlite3.Row]:
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT id, data, descricao, categoria, tipo, valor
            FROM transacoes
            ORDER BY data DESC, id DESC
            """
        ).fetchall()
    return rows


def delete_transacao(transacao_id: int) -> None:
    with get_connection() as conn:
        conn.execute("DELETE FROM transacoes WHERE id = ?", (transacao_id,))
        conn.commit()
