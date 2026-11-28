"""Repository contract for storing transactions."""
from typing import Protocol
from datetime import date
from .models import Transaction


class TransactionRepository(Protocol):
    def add(self, transaction: Transaction) -> Transaction: ...
    def list_for_month(self, year: int, month: int) -> list[Transaction]: ...
    def delete(self, transaction_id: int) -> None: ...
