"""Unit tests for monthly finance calculations."""
import tempfile
import unittest
from datetime import date
from decimal import Decimal
from pathlib import Path
from finanzas.application.finance_service import FinanceService
from finanzas.domain.models import Transaction, TransactionType
from finanzas.infrastructure.sqlite_repository import SQLiteTransactionRepository


class FinanceServiceTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        repository = SQLiteTransactionRepository(Path(self.temp_dir.name) / "test.sqlite3")
        self.service = FinanceService(repository)

    def tearDown(self):
        self.temp_dir.cleanup()

    def add(self, kind, amount, date_value=date(2026, 11, 15)):
        return self.service.add_transaction(Transaction(None, kind, Decimal(amount), "Test", "", date_value))

    def test_empty_month_summary(self):
        summary = self.service.get_monthly_summary(2026, 11)
        self.assertEqual(summary.income, Decimal("0"))
        self.assertEqual(summary.expenses, Decimal("0"))
        self.assertEqual(summary.balance, Decimal("0"))
        self.assertIsNone(summary.remaining_percentage)
        self.assertFalse(summary.alert_triggered)

    def test_income_and_expenses_calculate_balance(self):
        self.add(TransactionType.INCOME, "1000")
        self.add(TransactionType.EXPENSE, "300")
        summary = self.service.get_monthly_summary(2026, 11)
        self.assertEqual(summary.income, Decimal("1000"))
        self.assertEqual(summary.expenses, Decimal("300"))
        self.assertEqual(summary.balance, Decimal("700"))
        self.assertEqual(summary.remaining_percentage, Decimal("70"))
        self.assertFalse(summary.alert_triggered)

    def test_alert_triggers_at_ten_percent(self):
        self.add(TransactionType.INCOME, "1000")
        self.add(TransactionType.EXPENSE, "900")
        summary = self.service.get_monthly_summary(2026, 11)
        self.assertEqual(summary.balance, Decimal("100"))
        self.assertTrue(summary.alert_triggered)

    def test_alert_triggers_below_threshold(self):
        self.add(TransactionType.INCOME, "1000")
        self.add(TransactionType.EXPENSE, "950")
        self.assertTrue(self.service.get_monthly_summary(2026, 11).alert_triggered)

    def test_negative_balance_triggers_alert(self):
        self.add(TransactionType.INCOME, "1000")
        self.add(TransactionType.EXPENSE, "1200")
        summary = self.service.get_monthly_summary(2026, 11)
        self.assertEqual(summary.balance, Decimal("-200"))
        self.assertTrue(summary.alert_triggered)

    def test_no_alert_without_income(self):
        self.add(TransactionType.EXPENSE, "500")
        summary = self.service.get_monthly_summary(2026, 11)
        self.assertIsNone(summary.remaining_percentage)
        self.assertFalse(summary.alert_triggered)

    def test_month_filter(self):
        self.add(TransactionType.INCOME, "100", date(2026, 11, 1))
        self.add(TransactionType.INCOME, "200", date(2026, 10, 31))
        summary = self.service.get_monthly_summary(2026, 11)
        self.assertEqual(summary.income, Decimal("100"))

    def test_delete_transaction(self):
        saved = self.add(TransactionType.INCOME, "250")
        self.service.delete_transaction(saved.transaction_id)
        summary = self.service.get_monthly_summary(2026, 11)
        self.assertEqual(summary.income, Decimal("0"))

    def test_invalid_alert_threshold(self):
        with self.assertRaises(ValueError):
            FinanceService(self.service._repository, Decimal("0"))
        with self.assertRaises(ValueError):
            FinanceService(self.service._repository, Decimal("101"))


if __name__ == "__main__":
    unittest.main()
