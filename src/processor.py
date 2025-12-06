import csv
from pathlib import Path
from typing import List

from .parsers.pdf_parser import CommerzbankPDFParser
from src.categorizers.categorizers import TransactionCategorizer
from .models.transaction import Transaction


class ExpenseProcessor:
    """
    Main processor that orchestrates PDF parsing, categorization, and export.
    """

    def __init__(self, config_path: str = "config/categories.json"):
        """Initialize processor with categorizer."""
        self.categorizer = TransactionCategorizer(config_path)
        self.transactions: List[Transaction] = []

    def process_pdf(self, pdf_path: str) -> List[Transaction]:
        """
        Process a bank statement PDF into categorized transactions.

        Args:
            pdf_path: Path to Commerzbank PDF statement

        Returns:
            List of Transaction objects
        """
        print(f"Processing PDF: {pdf_path}")

        # Parse PDF
        parser = CommerzbankPDFParser(pdf_path)
        raw_transactions = parser.parse()

        print(f"Extracted {len(raw_transactions)} raw transactions")

        # Convert to Transaction objects with categorization
        self.transactions = []
        for raw_trans in raw_transactions:
            # Categorize
            category, trans_type = self.categorizer.categorize(raw_trans["merchant_name"])

            # If unknown, default to Personal
            if trans_type == "Unknown":
                trans_type = "Personal"

            # Create Transaction object
            transaction = Transaction(
                merchant_name=raw_trans["merchant_name"],
                location=raw_trans.get("location"),
                original_amount=raw_trans.get("original_amount"),
                original_currency=raw_trans["original_currency"],
                exchange_rate=raw_trans.get("exchange_rate"),
                foreign_fee=raw_trans.get("foreign_fee"),
                eur_amount=raw_trans["eur_amount"],
                date=raw_trans["date"],
                category=category,
                transaction_type=trans_type
            )

            self.transactions.append(transaction)

        print(f"Created {len(self.transactions)} categorized transactions")
        return self.transactions

    def export_to_csv(self, output_path: str):
        """
        Export transactions to CSV file.

        Args:
            output_path: Path where CSV should be saved
        """
        if not self.transactions:
            raise ValueError("No transactions to export. Process a PDF first.")

        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        # Define CSV columns
        fieldnames = [
            "Date",
            "Merchant",
            "Location",
            "Original Amount",
            "Original Currency",
            "Exchange Rate",
            "Foreign Fee",
            "EUR Amount",
            "Category",
            "Type"
        ]

        with open(output_path, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()

            for transaction in self.transactions:
                writer.writerow(transaction.to_dict())

        print(f"Exported {len(self.transactions)} transactions to {output_path}")

    def get_summary(self) -> dict:
        """
        Get summary statistics of processed transactions.

        Returns:
            Dictionary with summary stats
        """
        if not self.transactions:
            return {}

        total_expenses = sum(t.eur_amount for t in self.transactions if t.is_expense())
        total_income = sum(t.eur_amount for t in self.transactions if t.is_income())
        foreign_transactions = [t for t in self.transactions if t.is_foreign_transaction()]
        total_foreign_fees = sum(t.foreign_fee or 0 for t in foreign_transactions)

        # Category breakdown
        category_totals = {}
        for t in self.transactions:
            if t.category not in category_totals:
                category_totals[t.category] = 0
            category_totals[t.category] += t.eur_amount

        # Type breakdown
        type_totals = {}
        for t in self.transactions:
            if t.transaction_type not in type_totals:
                type_totals[t.transaction_type] = 0
            type_totals[t.transaction_type] += abs(t.eur_amount)

        return {
            "total_transactions": len(self.transactions),
            "total_expenses": total_expenses,
            "total_income": total_income,
            "net_change": total_income + total_expenses,  # expenses are negative
            "foreign_transactions": len(foreign_transactions),
            "total_foreign_fees": total_foreign_fees,
            "category_breakdown": category_totals,
            "type_breakdown": type_totals
        }

    def print_summary(self):
        """Print a formatted summary to console."""
        summary = self.get_summary()

        if not summary:
            print("No transactions processed yet.")
            return

        print("\n" + "=" * 80)
        print("TRANSACTION SUMMARY")
        print("=" * 80)
        print(f"Total Transactions: {summary['total_transactions']}")
        print(f"Total Expenses:     €{summary['total_expenses']:.2f}")
        print(f"Total Income:       €{summary['total_income']:.2f}")
        print(f"Net Change:         €{summary['net_change']:.2f}")
        print(f"\nForeign Transactions: {summary['foreign_transactions']}")
        print(f"Total Foreign Fees:   €{summary['total_foreign_fees']:.2f}")

        print(f"\n{'CATEGORY BREAKDOWN':-^80}")
        for category, amount in sorted(summary['category_breakdown'].items()):
            print(f"  {category:30} €{amount:>10.2f}")

        print(f"\n{'TYPE BREAKDOWN':-^80}")
        for trans_type, amount in sorted(summary['type_breakdown'].items()):
            print(f"  {trans_type:30} €{amount:>10.2f}")

        print("=" * 80 + "\n")


# Test the processor
if __name__ == "__main__":
    processor = ExpenseProcessor()

    # Process PDF
    pdf_path = "data/input/DE43269410530530275700_EUR_Kontoauszug_Oktober_2025_Kontostand_8_488_99_EUR_20251101_64909.pdf"
    processor.process_pdf(pdf_path)

    # Print summary
    processor.print_summary()

    # Export to CSV
    output_path = "data/output/october_2025_expenses.csv"
    processor.export_to_csv(output_path)

    print(f"\n✓ Processing complete!")
    print(f"✓ CSV saved to: {output_path}")