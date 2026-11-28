"""Application entry point."""
import sys
sys.path.insert(0,"../")
from pathlib import Path
from decimal import Decimal
import tkinter as tk
from finanzas.application.finance_service import FinanceService
from finanzas.infrastructure.sqlite_repository import SQLiteTransactionRepository
from finanzas.presentation.app import FinanceApp


DEFAULT_DATABASE = Path.home() / ".personal_finance" / "transactions.sqlite3"


def main() -> None:
    DEFAULT_DATABASE.parent.mkdir(parents=True, exist_ok=True)
    repository = SQLiteTransactionRepository(DEFAULT_DATABASE)
    service = FinanceService(repository, alert_percentage= Decimal("10"))
    root = tk.Tk()
    FinanceApp(root, service)
    root.mainloop()


if __name__ == "__main__":
    main()
