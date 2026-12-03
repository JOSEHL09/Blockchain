"""Experimental transaction model."""

from dataclasses import dataclass
from decimal import Decimal


@dataclass
class Transaction:
    sender: str
    receiver: str
    amount: Decimal

    def is_valid(self):
        return (
            bool(self.sender)
            and bool(self.receiver)
            and self.amount.is_finite()
            and self.amount > 0
        )
