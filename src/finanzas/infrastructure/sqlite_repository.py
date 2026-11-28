"""SQLite persistence adapter for transactions."""
import sqlite3
from datetime import date
from decimal import Decimal
from pathlib import Path
from finanzas.domain.models import Transaction, TransactionType


class SQLiteTransactionRepository:
    def __init__(self, database_path: str | Path) -> None:
        self._database_path = str(database_path)
        self._initialize_database()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self._database_path)
        connection.row_factory = sqlite3.Row
        return connection

    def _initialize_database(self) -> None:
        with self._connect() as connection:
            connection.execute("""\n                CREATE TABLE IF NOT EXISTS transactions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    type TEXT NOT NULL,
                    amount TEXT NOT NULL,
                    category TEXT NOT NULL,
                    description TEXT NOT NULL,
                    transaction_date TEXT NOT NULL
                )
            """)

    def add(self, transaction: Transaction) -> Transaction:
        with self._connect() as connection:
            cursor = connection.execute(
                "INSERT INTO transactions (type, amount, category, description, transaction_date) VALUES (?, ?, ?, ?, ?)",
                (transaction.transaction_type.value, str(transaction.amount), transaction.category,
                 transaction.description, transaction.transaction_date.isoformat()),
            )
            return Transaction(cursor.lastrowid, transaction.transaction_type, transaction.amount,
                            transaction.category, transaction.description, transaction.transaction_date)

    def list_for_month(self, year: int, month: int) -> list[Transaction]:
        month_prefix = f"{year:04d}-{month:02d}%"
        with self._connect() as connection:
            rows = connection.execute(
                "SELECT * FROM transactions WHERE transaction_date LIKE ? ORDER BY transaction_date DESC, id DESC",
                (month_prefix,),
            ).fetchall()
        return [Transaction(row["id"], TransactionType(row["type"]), Decimal(row["amount"]),
                          row["category"], row["description"], date.fromisoformat(row["transaction_date"]))
                for row in rows]

    def delete(self, transaction_id: int) -> None:
        with self._connect() as connection:
            connection.execute("DELETE FROM transactions WHERE id = ?", (transaction_id,))
