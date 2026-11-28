"""Core domain models for personal finance tracking."""
from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from enum import Enum


class TransactionType(str, Enum):
    INCOME = "Ingreso"
    EXPENSE = "Gasto"


@dataclass(frozen=True)
class Transaction:
    transaction_id: int | None
    transaction_type: TransactionType
    amount: Decimal
    category: str
    description: str
    transaction_date: date

    def __post_init__(self) -> None:
        if not self.amount.is_finite() or self.amount <= 0:
            raise ValueError("El monto debe ser un número positivo y válido.")
        if not self.category.strip():
            raise ValueError("La categoría no puede estar vacía.")
