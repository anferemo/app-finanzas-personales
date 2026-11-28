"""Monthly financial summary and alert models."""
from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True)
class MonthlySummary:
    income: Decimal
    expenses: Decimal
    balance: Decimal
    remaining_percentage: Decimal | None
    alert_triggered: bool
    alert_threshold: Decimal
