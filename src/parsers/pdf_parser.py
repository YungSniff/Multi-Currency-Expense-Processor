import re
from pathlib import Path
from datetime import datetime
from typing import List, Optional
import pdfplumber


class CommerzbankPDFParser:
    """
    Parse Commerzbank bank statement PDFs and extract transaction data.

    Handles both EUR-only and USD→EUR conversion transactions.
    """

    def __init__(self, pdf_path: str):
        """Initialize parser with PDF file path."""
        self.pdf_path = Path(pdf_path)

        # If relative path, make it relative to project root
        if not self.pdf_path.is_absolute():
            project_root = Path(__file__).parent.parent.parent
            self.pdf_path = project_root / self.pdf_path

        if not self.pdf_path.exists():
            raise FileNotFoundError(f"PDF not found: {self.pdf_path}")

        self.transactions = []

    def parse(self) -> List[dict]:
        """
        Extract all transactions from PDF.

        Returns:
            List of transaction dictionaries with raw data
        """
        with pdfplumber.open(self.pdf_path) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                page_transactions = self._extract_transactions_from_page(page_text)
                self.transactions.extend(page_transactions)

        return self.transactions

    def _extract_transactions_from_page(self, text: str) -> List[dict]:
        """Parse transaction blocks from a single page."""
        transactions = []
        lines = text.split('\n')

        year = self._extract_year(text)

        i = 0
        while i < len(lines):
            line = lines[i].strip()

            # Pattern 1: Full transaction on one line
            # "DIGITALOCEAN.COM, AMSTERDAM NL 02.10 6,18-"
            match1 = re.match(
                r'^(.+?)\s+(\d{2}\.\d{2})\s+([\d.,]+)(-?)$',
                line
            )

            if match1:
                merchant_location = match1.group(1)
                date_short = match1.group(2)
                amount_str = match1.group(3)
                is_negative = match1.group(4) == '-'

                # Parse merchant and location
                merchant_name, location = self._parse_merchant_location(merchant_location)

                # Skip if this looks like a header or non-transaction
                if self._is_non_transaction(merchant_name):
                    i += 1
                    continue

                # Convert amount
                eur_amount = self._parse_amount(amount_str, is_negative)
                full_date = f"{date_short}.{year}"

                # Look ahead for USD data
                usd_data = self._extract_usd_data_lookahead(lines, i)

                transaction = {
                    "date": self._parse_date(full_date),
                    "merchant_name": merchant_name,
                    "location": location,
                    "eur_amount": eur_amount,
                }

                if usd_data:
                    transaction.update(usd_data)
                else:
                    transaction.update({
                        "original_amount": None,
                        "original_currency": "EUR",
                        "exchange_rate": None,
                        "foreign_fee": None
                    })

                transactions.append(transaction)

            i += 1

        return transactions

    def _is_non_transaction(self, merchant_name: str) -> bool:
        """Check if this is a header or non-transaction line."""
        non_transaction_keywords = [
            "Buchungsdatum",
            "Angaben zu den",
            "Empfängerüberprüfung",
            "Weitere Informationen",
            "Folgeseite",
            "Alter Kontostand",
            "Neuer Kontostand"
        ]

        for keyword in non_transaction_keywords:
            if keyword in merchant_name:
                return True

        return False

    def _extract_year(self, text: str) -> str:
        """Extract year from document header."""
        year_match = re.search(r'Kontoauszug vom \d{2}\.\d{2}\.(\d{4})', text)
        if year_match:
            return year_match.group(1)
        return "2025"

    def _parse_merchant_location(self, text: str) -> tuple:
        """Parse merchant name and location from combined text."""
        if ',' in text:
            parts = text.split(',', 1)
            return parts[0].strip(), parts[1].strip()
        return text.strip(), None

    def _parse_amount(self, amount_str: str, is_negative: bool) -> float:
        """Convert German amount format to float."""
        # Handle both "1.234,56" and "1234,56" formats
        amount = float(amount_str.replace('.', '').replace(',', '.'))
        return -amount if is_negative else amount

    def _extract_usd_data_lookahead(self, lines: List[str], start_idx: int) -> Optional[dict]:
        """Look ahead in lines to find USD conversion data."""
        lookahead_lines = lines[start_idx:start_idx + 12]
        lookahead_text = '\n'.join(lookahead_lines)

        if "Originalbetrag:" not in lookahead_text:
            return None

        data = {"original_currency": "USD"}

        # Extract USD amount
        usd_match = re.search(r'Originalbetrag:\s*([\d,]+)\s*USD', lookahead_text)
        if usd_match:
            usd_str = usd_match.group(1)
            data["original_amount"] = -float(usd_str.replace(',', '.'))

        # Extract exchange rate
        rate_match = re.search(r'Kurs:\s*([\d,]+)', lookahead_text)
        if rate_match:
            rate_str = rate_match.group(1)
            data["exchange_rate"] = float(rate_str.replace(',', '.'))

        # Extract fee
        fee_match = re.search(r'Entgelt Auslandseinsatz:\s*([\d,]+)\s*EUR', lookahead_text)
        if fee_match:
            fee_str = fee_match.group(1)
            data["foreign_fee"] = float(fee_str.replace(',', '.'))
        else:
            data["foreign_fee"] = None

        return data

    def _parse_date(self, date_str: str) -> str:
        """Convert German date format to ISO format."""
        dt = datetime.strptime(date_str, "%d.%m.%Y")
        return dt.strftime("%Y-%m-%d")


# Test the parser
if __name__ == "__main__":
    pdf_path = "data/input/DE43269410530530275700_EUR_Kontoauszug_Oktober_2025_Kontostand_8_488_99_EUR_20251101_64909.pdf"

    parser = CommerzbankPDFParser(pdf_path)
    transactions = parser.parse()

    print(f"Found {len(transactions)} transactions:")
    print("=" * 80)

    for i, trans in enumerate(transactions, 1):
        print(f"\nTransaction {i}:")
        print(f"  Date: {trans['date']}")
        print(f"  Merchant: {trans['merchant_name']}")
        print(f"  Location: {trans.get('location', 'N/A')}")
        print(f"  EUR Amount: €{trans['eur_amount']:.2f}")

        if trans['original_currency'] == 'USD':
            print(f"  Original: ${trans['original_amount']:.2f} USD")
            print(f"  Rate: {trans['exchange_rate']}")
            if trans.get('foreign_fee'):
                print(f"  Fee: €{trans['foreign_fee']:.2f}")

    print("\n" + "=" * 80)
    print(f"Total transactions: {len(transactions)}")