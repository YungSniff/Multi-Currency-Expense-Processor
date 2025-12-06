# Multi-Currency Expense Processor

A Python tool for processing German bank statements (Commerzbank) with automatic currency conversion tracking and transaction categorization.

## Features

- **PDF Parsing**: Extracts transactions from Commerzbank bank statement PDFs
- **Currency Conversion**: Tracks USD→EUR conversions with exchange rates and fees
- **Auto-Categorization**: Categorizes transactions using configurable keyword rules
- **Data Validation**: Ensures transaction data integrity with type checking
- **CSV Export**: Outputs clean, structured data for tax reporting and analysis

## Use Case

Built to solve the problem of tracking business vs. personal expenses when you have:
- Mixed currency transactions (EUR and USD)
- Foreign transaction fees
- Need for German tax reporting

## Project Structure
```
├── config/
│   └── categories.json      # Transaction categorization rules
├── data/
│   ├── input/              # Place bank PDFs here
│   └── output/             # Processed CSV exports
├── src/
│   ├── categorizers/       # Transaction categorization logic
│   ├── models/             # Data models (Transaction class)
│   ├── parsers/            # PDF parsing logic
│   └── processor.py        # Main orchestration
└── requirements.txt
```

## Installation

1. Clone the repository:
```bash
git clone https://github.com/YOUR_USERNAME/multi-currency-expense-processor.git
cd multi-currency-expense-processor
```

2. Create virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

1. Place your Commerzbank PDF statement in `data/input/`

2. (Optional) Customize merchant categories in `config/categories.json`

3. Run the processor:
```bash
python -m src.processor
```

4. Find the processed CSV in `data/output/`

## Configuration

Edit `config/categories.json` to add or modify merchant categorization rules:
```json
{
  "merchants": {
    "SPOTIFY": {
      "category": "Entertainment",
      "type": "Personal",
      "keywords": ["spotify"]
    }
  }
}
```

## Output

The processor generates:
- **Console summary** with expense/income totals and category breakdowns
- **CSV file** with columns: Date, Merchant, Location, Original Amount, Currency, Exchange Rate, Foreign Fee, EUR Amount, Category, Type

## Technical Details

- **Language**: Python 3.12
- **Key Libraries**: pdfplumber (PDF parsing), dataclasses (data modeling)
- **PDF Format**: Commerzbank bank statements (October 2025 format)

## Development

Built as a portfolio project for German IT Ausbildung applications, demonstrating:
- PDF text extraction and parsing
- Data modeling with validation
- Modular architecture (separation of concerns)
- Configuration-driven behavior
- Real-world problem solving

## Future Improvements

- Support for multiple German banks (N26, Sparkasse, etc.)
- Multi-month processing and comparison
- Budget tracking and alerts
- Web interface

## License

MIT

## Author

Le - [GitHub](https://github.com/YOUR_USERNAME)