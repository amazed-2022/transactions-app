# transactions-app
Simple Python desktop application to import bank CSV exports, categorize transactions, and analyze personal finances.

**Current version:** v1.0.0  
**License:** GNU GPL v3.0  
**Author:** amazed  
**Version history:** [CHANGELOG](CHANGELOG.md)

---
**Dependencies:**  
- **PySide6**
  - Website: https://www.qt.io/qt-for-python
  - License: LGPL v3.0
- **python-dateutil**
  - Website: https://dateutil.readthedocs.io/
  - License: Apache 2.0
---

## Introduction

A local desktop application for analyzing personal transaction data (all data remains local and no banking connection or online service is required).

The application imports CSV files, automatically categorizes transactions, supports manual overrides, and provides filtering, charts, and statistics for spending analysis.

---
## Installation

1. Install Python 3.11 or newer
2. **Install dependencies**: `pip install PySide6 python-dateutil`
3. Run: `python src/transactions-app.py`

---


## Features
- CSV import (semicolon-separated, decimal comma or point, no thousands separator)
- Automatic category assignment (rule-based)
- Manual category overrides (saved in JSON), can be reset to automatic
- Search by partner, message or note
- Expense/income separation
- Interactive filtering by bank, partner, category, year, or rolling time range
- Pie chart by spending category (clickable slices)
- Monthly expense line chart
- Monthly totals and averages
- Transaction table with sorting
- Light and dark mode
  
---

## Usage
1. Download a transaction list in CSV format from your online banking portal
    - supported delimiter: `";"`
    - supported date formats:
      - 2025.12.31
      - 2025-12-31
      - 2025-12-31 14:30:45
      - 12/31/2025
2. Create your own Bank format in `config.py` to correctly detect CSV headers:

  ```python
  KNOWN_BANK_FORMATS: list[CSVFormat] = [
      CSVFormat(
          bank=Bank.MY_BANK,
          booking_date_col="MyDateColumn",
          type_col="MyTypeColumn",
          partner_col="MyPartnerColumn",
          amount_col="MyAmountColumn",
          currency_col="MyCurrencyColumn",
          message_col="MyMessageColumn",
      ),
  ]
  ```
  - Add your bank to `Bank` enum in `models.py`
    ```python
    class Bank(StrEnum):
      EXAMPLE = "ExampleBank"
      MY_BANK = "MyBank"
    ```
3. Copy your CSV files next to `transactions-app.py`, start the app and select them  
<img width="402" height="332" alt="image" src="https://github.com/user-attachments/assets/c725dacf-4a51-4d9e-8c45-19a714f3802f" />

GUI
<img width="1802" height="1032" alt="kép" src="https://github.com/user-attachments/assets/08c506d9-42d1-4ae0-ae9a-1ef1461a2643" />


---

## Privacy

- No cloud services
- No bank API connection
- No accounts required
- No data uploads

All transaction data stays on the local machine.

---

## License

This project is licensed under the **GNU General Public License v3.0 (GPL-3.0)**.

Copyright (C) amazed 2026.
