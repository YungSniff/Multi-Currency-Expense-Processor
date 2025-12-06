from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class Transaction:
    """
    Represents a single bank transaction with currency conversion support.

    All amounts use negative for expenses, positive for income.
    """
    merchant_name: str
    location: Optional[str]
    original_amount: Optional[float]  # None if already in EUR
    original_currency: str  # "USD" or "EUR"
    exchange_rate: Optional[float]  # None if no conversion needed
    foreign_fee: Optional[float]  # None if no foreign transaction fee
    eur_amount: float  # Final amount in EUR (negative = expense)
    date: str  # Format: "YYYY-MM-DD"
    category: str
    transaction_type: str  # "Business", "Personal", or "Income"

    def __post_init__(self):
        """Validate transaction data after initialization."""
        self._validate()

    def _validate(self):
        """Check if transaction data makes sense."""
        # Validate date format
        try:
            datetime.strptime(self.date, "%Y-%m-%d")
        except ValueError:
            raise ValueError(f"Invalid date format: {self.date}. Expected YYYY-MM-DD")

        # Validate currency
        if self.original_currency not in ["USD", "EUR"]:
            raise ValueError(f"Invalid currency: {self.original_currency}")

        # Validate EUR amount is not zero
        if self.eur_amount == 0:
            raise ValueError("EUR amount cannot be zero")

        # If original currency is USD, must have exchange rate
        if self.original_currency == "USD":
            if self.exchange_rate is None:
                raise ValueError("USD transaction must have exchange rate")
            if self.original_amount is None:
                raise ValueError("USD transaction must have original amount")

        # Validate transaction type
        valid_types = ["Business", "Personal", "Income"]
        if self.transaction_type not in valid_types:
            raise ValueError(f"Invalid type: {self.transaction_type}. Must be one of {valid_types}")

    def to_dict(self) -> dict:
        """Convert transaction to dictionary for CSV export."""
        return {
            "Date": self.date,
            "Merchant": self.merchant_name,
            "Location": self.location or "",
            "Original Amount": self.original_amount or "",
            "Original Currency": self.original_currency,
            "Exchange Rate": self.exchange_rate or "",
            "Foreign Fee": self.foreign_fee or "",
            "EUR Amount": self.eur_amount,
            "Category": self.category,
            "Type": self.transaction_type
        }

    def is_expense(self) -> bool:
        """Check if transaction is an expense (negative amount)."""
        return self.eur_amount < 0

    def is_income(self) -> bool:
        """Check if transaction is income (positive amount)."""
        return self.eur_amount > 0

    def is_foreign_transaction(self) -> bool:
        """Check if transaction involved currency conversion."""
        return self.original_currency == "USD"

    def __str__(self) -> str:
        """Human-readable transaction representation."""
        return (f"{self.date} | {self.merchant_name} | "
                f"€{self.eur_amount:.2f} | {self.category} | {self.transaction_type}")


# Example usage for testing
if __name__ == "__main__":
    # Test 1: USD transaction
    t1 = Transaction(
        merchant_name="TAVILY AI",
        location="NEW YORK US",
        original_amount=-38.09,
        original_currency="USD",
        exchange_rate=1.1716,
        foreign_fee=0.49,
        eur_amount=-33.00,
        date="2025-10-02",
        category="AI Tools",
        transaction_type="Business"
    )
    print(t1)
    print(f"Is expense? {t1.is_expense()}")
    print(f"Is foreign? {t1.is_foreign_transaction()}")
    print()

    # Test 2: EUR transaction
    t2 = Transaction(
        merchant_name="Spotify",
        location="Stockholm SE",
        original_amount=None,
        original_currency="EUR",
        exchange_rate=None,
        foreign_fee=None,
        eur_amount=-10.99,
        date="2025-10-20",
        category="Entertainment",
        transaction_type="Personal"
    )
    print(t2)
    print(t2.to_dict())
    print()

    # Test 3: Invalid transaction (should raise error)
    try:
        t3 = Transaction(
            merchant_name="TEST",
            location=None,
            original_amount=-100,
            original_currency="USD",
            exchange_rate=None,  # Missing rate for USD!
            foreign_fee=None,
            eur_amount=-90,
            date="2025-10-01",
            category="Test",
            transaction_type="Business"
        )
    except ValueError as e:
        print(f"Validation caught error: {e}")