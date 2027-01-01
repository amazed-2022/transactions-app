# Changelog

All notable changes to this project will be documented in this file.

## [1.2.0] – 2027-xx
#### Added
- Optional label in the category popup to group transactions, can be found with the search field

---
## [1.1.0] – 2027-01
#### Added
- Dark mode checkbox, startup mode can be set in `config.py`
- Search field to filter transactions by partner, message or note
- Filter multiple categories in the search field with `+`, for example `Car+Fuel+Groceries`
- "Reset to automatic" option in the category popup to remove a manual override and its note
- Show the top 3 categories of a month when its chart point is clicked
- Show full note on hover

#### Changed
- Merge currency into amount column and widen chart
- Show only banks with loaded transactions in the bank dropdown
- Hide export table button

#### Fixed
- Chart point click jumping to the wrong month when the table is not sorted by date
- Round Y axis steps on line chart
- Typed text added to the dropdown lists
- Transaction details not shown again after a filter change

---

## [1.0.0] – 2026-12
#### Added
- Initial stable release
- Multi-bank CSV import and transaction categorization
- Persistent category overrides
- Filtering, charts, statistics, and sortable transaction table
- CSV export support
- Introduced `TxManager` to centralize transaction processing, filtering, grouping, and statistics
- Introduced `DashboardState` to centralize UI filter and checkbox handling
