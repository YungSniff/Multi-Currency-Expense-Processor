import json
from pathlib import Path
from typing import Dict, Tuple


class TransactionCategorizer:
    """
    Categorizes transactions based on merchant name matching.
    Uses keywords from categories.json config file.
    """

    def __init__(self, config_path: str = None):
        """Load categorization rules from JSON config."""
        if config_path is None:
            # Get project root (2 levels up from this file)
            project_root = Path(__file__).parent.parent.parent
            config_path = project_root / "config" / "categories.json"

        self.config_path = Path(config_path)
        self.merchants = self._load_config()

    def _load_config(self) -> dict:
        """Load and parse categories.json file."""
        if not self.config_path.exists():
            raise FileNotFoundError(f"Config file not found: {self.config_path}")

        with open(self.config_path, 'r', encoding='utf-8') as f:
            config = json.load(f)

        if "merchants" not in config:
            raise ValueError("Config must have 'merchants' key")

        return config["merchants"]

    def categorize(self, merchant_text: str) -> Tuple[str, str]:
        """
        Match merchant text to category and type.

        Args:
            merchant_text: The merchant name from bank statement

        Returns:
            Tuple of (category, transaction_type)
            Returns ("Uncategorized", "Unknown") if no match found
        """
        merchant_lower = merchant_text.lower()

        # Try to match against all merchants
        for merchant_id, details in self.merchants.items():
            for keyword in details["keywords"]:
                if keyword.lower() in merchant_lower:
                    return (details["category"], details["type"])

        # No match found
        return ("Uncategorized", "Unknown")

    def get_all_categories(self) -> set:
        """Get set of all unique categories."""
        return {details["category"] for details in self.merchants.values()}

    def get_all_types(self) -> set:
        """Get set of all unique transaction types."""
        return {details["type"] for details in self.merchants.values()}

    def get_merchants_by_category(self, category: str) -> list:
        """Get all merchants in a specific category."""
        return [
            merchant_id
            for merchant_id, details in self.merchants.items()
            if details["category"] == category
        ]


# Test the categorizer
if __name__ == "__main__":
    categorizer = TransactionCategorizer()

    # Test cases from your actual PDF
    test_merchants = [
        "DIGITALOCEAN.COM, AMSTERDAM NL",
        "TAVILY AI, NEW YORK US",
        "CLAUDE.AI SUBSCRIPTION, SAN FRANCISCO US",
        "Spotify, Stockholm SE",
        "RENDER.COM, SAN FRANCISCO US",
        "P.SKOOL.COM RWZZH, EL SEGUNDO US",
        "Google GSUITE_accendia, Dublin IE",
        "INSTANTLY, SHERIDAN US",
        "APOLLO.IO, COVINA US",
        "AWO Senioren und Pflege gGmbH",
        "Le Tran Doan Minh",
        "Kontoführung",
        "UNKNOWN MERCHANT XYZ"  # Should be uncategorized
    ]

    print("Testing Categorizer:")
    print("=" * 70)
    for merchant in test_merchants:
        category, trans_type = categorizer.categorize(merchant)
        print(f"{merchant:50} -> {category:20} | {trans_type}")

    print("\n" + "=" * 70)
    print(f"All categories: {categorizer.get_all_categories()}")
    print(f"All types: {categorizer.get_all_types()}")
    print(f"\nBusiness merchants: {categorizer.get_merchants_by_category('AI Tools')}")