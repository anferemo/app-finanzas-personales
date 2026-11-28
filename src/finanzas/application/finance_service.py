"""Application use cases for transaction management and monthly calculations."""
from datetime import date
from decimal import Decimal
from finanzas.domain.models import Transaction, TransactionType
from finanzas.domain.repository import TransactionRepository
from finanzas.domain.summary import MonthlySummary


class FinanceService:
    def __init__(self, repository: TransactionRepository, alert_percentage: Decimal = Decimal("10")) -> None:
        if not alert_percentage.is_finite() or not Decimal("0") < alert_percentage <= Decimal("100"):
            raise ValueError("El porcentaje de alerta debe estar entre 0 y 100.")
        self._repository = repository
        self._alert_percentage = alert_percentage


    def add_transaction(self, transaction: Transaction) -> Transaction:
        return self._repository.add(transaction)


    def get_transactions(self, year: int, month: int) -> list[Transaction]:
        return self._repository.list_for_month(year, month)


    def delete_transaction(self, transaction_id: int) -> None:
        self._repository.delete(transaction_id)


    def get_monthly_summary(self, year: int, month: int) -> MonthlySummary:
        transactions = self.get_transactions(year, month)
        income = sum((t.amount for t in transactions if t.transaction_type == TransactionType.INCOME), Decimal("0"))
        expenses = sum((t.amount for t in transactions if t.transaction_type == TransactionType.EXPENSE), Decimal("0"))
        balance = income - expenses
        threshold = income * self._alert_percentage / Decimal("100")
        remaining_percentage = (balance / income * Decimal("100")) if income > 0 else None
        alert = income > 0 and balance <= threshold
        return MonthlySummary(income, expenses, balance, remaining_percentage, alert, threshold)
