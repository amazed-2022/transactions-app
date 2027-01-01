# &#128176; transactions-app

A simple Python desktop application to import bank CSV exports, categorize transactions, and analyze personal finances.

<p align="center">
  <img src="https://github.com/user-attachments/assets/3e0becad-705c-47a1-8aa8-47909f551944" width="800" alt="transactions-app main window" />
</p>

<p align="center">
  <a href="#introduction">Introduction</a>
  &nbsp;&nbsp;&middot;&nbsp;&nbsp;
  <a href="#features">Features</a>
  &nbsp;&nbsp;&middot;&nbsp;&nbsp;
  <a href="#installation">Installation</a>
  &nbsp;&nbsp;&middot;&nbsp;&nbsp;
  <a href="#bank-setup">Bank setup</a>
  &nbsp;&nbsp;&middot;&nbsp;&nbsp;
  <a href="#usage">Usage</a>
  &nbsp;&nbsp;&middot;&nbsp;&nbsp;
  <a href="#privacy">Privacy</a>
</p>

<hr>

<p>
  <strong>Current version:</strong> v1.2.0<br>
  <strong>License:</strong> GNU GPL v3.0<br>
  <strong>Author:</strong> amazed<br>
  <strong>Version history:</strong> <a href="CHANGELOG.md">CHANGELOG</a>
</p>

<p>
  <strong>Dependencies:</strong><br>
  <a href="https://www.qt.io/qt-for-python">PySide6</a> (LGPL v3.0)<br>
  <a href="https://dateutil.readthedocs.io/">python-dateutil</a> (Apache 2.0)
</p>

<hr>

## Introduction
See where your money goes, without giving your bank data to anyone.

The application reads the CSV files exported from your online banking portal, sorts the transactions into categories, and shows the results in a table and charts. If a category is wrong, you can change it with a click, and your choice is remembered.

**Everything runs on your own computer. No banking connection or online service is required.**

---
## Features
**Import and categories**
- CSV import from multiple banks
- Automatic categories based on your own rules
- Manual category changes with notes and labels, can be reset to automatic

**Filtering**
- Filter by bank, partner, category, year, or rolling time range
- Search by partner, message, note or label, or combine categories like `Car+Fuel`
- Show or hide major expenses, loans and salary

**Charts and statistics**
- Pie chart by category (click a slice to filter)
- Monthly line chart with trendline (click a point to see the top 3 categories and jump to that month in the table)
- Totals and monthly averages
- Sortable transaction table

**Appearance**
- Light and dark mode

---
## Installation
1. **Install Python 3.11** or newer
2. **Install the dependencies**: `pip install PySide6 python-dateutil`
3. **Run the application**: `python src/transactions-app.py`

To try it without your own data, select the included `example.csv`.

---
## Bank setup
Every bank uses different column names, so the application needs to know yours. This has to be done only once per bank.

1. **Add your bank** to the `Bank` enum in `models.py`:
   ```python
   class Bank(StrEnum):
       EXAMPLE = "ExampleBank"
       MY_BANK = "MyBank"
   ```
2. **Create a `config_local.py` file** next to `config.py`, with the column names from the first line of your CSV:
   ```python
   from models import Bank, CSVFormat

   KNOWN_BANK_FORMATS_LOCAL = [
       CSVFormat(
           bank=Bank.MY_BANK,
           booking_date_col="MyDateColumn",
           type_col="MyTypeColumn",
           partner_col="MyPartnerColumn",
           amount_col="MyAmountColumn",
           currency_col="MyCurrencyColumn",
           message_col="MyMessageColumn",
           # optional, only if your bank has a separate transaction date
           # tx_date_col="MyTransactionDateColumn",
       ),
   ]
   ```

**Supported CSV format**

| | |
|---|---|
| **Delimiter** | `;` |
| **Encoding** | UTF-8 |
| **Dates** | `2025.12.31`, `2025-12-31`, `2025-12-31 14:30:45`, `12/31/2025` |
| **Amounts** | `-1234.56` or `-1234,56` (no thousands separator) |

**Optional settings in `config_local.py`**

| Setting | What it does |
|---|---|
| `PARTNER_RULES_LOCAL` | Category for a known partner |
| `PARTNER_ALIASES_LOCAL` | Different names of the same partner |
| `HIGH_PRIO_MESSAGE_RULES_LOCAL` | Category by a word in the message |
| `LOW_PRIO_PARTNER_RULES_LOCAL` | Category by a word in the partner name or type |
| `DARK_MODE_LOCAL` | Start in dark mode (`True` / `False`) |

See `config.py` for examples.

---
## Usage
1. **Download your transactions** as a CSV file from your online banking portal
2. **Copy the CSV files** next to `transactions-app.py`
3. **Start the application** and select the files

   <img width="402" alt="CSV file selection" src="https://github.com/user-attachments/assets/c725dacf-4a51-4d9e-8c45-19a714f3802f" />

**Good to know**
- Click a cell in the **Category** column to change the category, or add a note or label
- Click any other cell to see the details of the transaction
- Press **Enter** to start a search
- Type e.g. `Car+Fuel+Groceries` in the search field to see the total and average of several categories together
- Give related transactions the same label, e.g. `italy2027`, then search for it to see their total and average
- Your category changes are saved in `overrides.json`, so keep a backup of it
- **Refunded** and **Internal transfer** are not counted in the totals, averages and charts
- The file selection is skipped if every bank in the `Bank` enum has its own CSV, named after it (e.g. `my_bank.csv` for `MY_BANK`)

---
## Privacy
- No cloud services
- No bank API connection
- No accounts required
- No data uploads

All transaction data stays on your local machine.

---
## License
This project is licensed under the **GNU General Public License v3.0 (GPL-3.0)**.  
Copyright (C) amazed 2026.

This software is free to use, modify, and distribute under the terms of the GPL-3.0.  
You should have received a copy of the GNU General Public License along with this program.  
If not, see [GPL-3.0 License](https://www.gnu.org/licenses/gpl-3.0.html).
