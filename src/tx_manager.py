#=================================================
# IMPORT
#=================================================
from dataclasses import dataclass
from datetime import date
from dateutil.relativedelta import relativedelta
from decimal import Decimal
import re

from models import Category, DashboardState, Direction, Partner, TimeRange, Transaction
from override_service import TxCategoryOverrideService
from config import (
    PARTNER_RULES,
    PARTNER_ALIASES,
    HIGH_PRIO_MESSAGE_RULES,
    LOW_PRIO_PARTNER_RULES,
)

#=================================================
# CLASSES
#=================================================
@dataclass(frozen=True)
class TxStats:
    total: Decimal
    monthly_average: Decimal


class TxManager:
    INCOMPLETE_MONTH_THRESHOLD_DAY = 25

    def __init__(
        self,
        category_overrides: TxCategoryOverrideService,
    ):
        self.category_overrides = category_overrides

        # all loaded transactions, newest first
        self.transactions: list[Transaction] = []

        # cached indexes for fast access
        self.transactions_by_id: dict[str, Transaction] = {}
        self.transactions_by_year: dict[int, list[Transaction]] = {}

    #=================================================
    # properties
    #=================================================
    @property
    def has_transactions(self) -> bool:
        return len(self.transactions) > 0

    @property
    def latest_transaction_date(self) -> date | None:
        if not self.transactions:
            return None

        # txs are sorted newest first during process_transactions
        return self.transactions[0].primary_date

    @property
    def last_month_is_incomplete(self) -> bool:
        if not self.transactions:
            return False

        # create local variable to avoid warning
        latest_transaction_date = self.latest_transaction_date

        if not latest_transaction_date:
            return False

        return (
            latest_transaction_date.day
            < self.INCOMPLETE_MONTH_THRESHOLD_DAY
        )

    @property
    def available_years(self) -> list[int]:
        return sorted(self.transactions_by_year.keys(), reverse=True)

    @property
    def available_categories(self) -> list[Category]:
        return sorted(
            {tx.category for tx in self.transactions},
            key=lambda c: c.value
        )

    #=================================================
    # normalization / classification
    #=================================================
    @staticmethod
    def resolve_partner(raw: str) -> Partner:
        raw_cf = raw.casefold()

        # check explicit aliases first
        for alias, partner in PARTNER_ALIASES.items():
            pattern = re.escape(alias.casefold())

            # whole words only: "dm" matches "dm 144", but not "admiral"
            if re.search(rf"(^|[\W_]){pattern}([\W_]|$)", raw_cf):
                return partner

        # check direct enum partners
        for partner in Partner:
            if partner.is_group or partner == Partner.UNKNOWN:
                continue

            pattern = re.escape(partner.value.casefold())

            if re.search(rf"(^|[\W_]){pattern}([\W_]|$)", raw_cf):
                return partner

        return Partner.UNKNOWN

    @staticmethod
    def auto_categorize(tx: Transaction) -> Category:
        # known partner: use its own rule
        if tx.partner != Partner.UNKNOWN:
            return PARTNER_RULES.get(tx.partner, Category.UNKNOWN)

        # unknown partner: check keywords in the raw text, ignoring case
        tx_type = tx.tx_type.casefold()
        partner_raw = tx.partner_raw.casefold()
        message = tx.message.casefold()

        # check the message first
        for keyword, category in HIGH_PRIO_MESSAGE_RULES.items():
            if keyword.casefold() in message:
                return category

        # then the transaction type and partner name
        for keyword, category in LOW_PRIO_PARTNER_RULES.items():
            if keyword.casefold() in tx_type or keyword.casefold() in partner_raw:
                return category

        return Category.UNKNOWN

    #=================================================
    # main processing
    #=================================================
    def process_transactions(self, txs: list[Transaction]) -> int:
        if not txs:
            return 0

        overridden_count = 0

        for tx in txs:
            # normalize partner_raw into Partner enum
            tx.partner = self.resolve_partner(tx.partner_raw)

            # apply category rules, check overrides
            auto = self.auto_categorize(tx)
            override_data = self.category_overrides.get(tx.tx_id, auto)
            tx.category, tx.is_category_overridden, tx.note, tx.label = override_data

            if tx.is_category_overridden:
                overridden_count += 1

            # update the fast lookup table
            self.transactions_by_id[tx.tx_id] = tx

        # add them to the main list
        self.transactions.extend(txs)

        self.transactions.sort(
            key=lambda t: t.primary_date,
            reverse=True
        )
        self._rebuild_year_index()

        return overridden_count

    def _rebuild_year_index(self) -> None:
        # build internal year lookup
        self.transactions_by_year = self.group_by_year(self.transactions)

    #=================================================
    # main grouping
    #=================================================
    @staticmethod
    def group_by_year(
        txs: list[Transaction],
    ) -> dict[int, list[Transaction]]:
        grouped: dict[int, list[Transaction]] = {}

        for tx in txs:
            key = tx.primary_date.year
            grouped.setdefault(key, []).append(tx)

        return grouped

    @staticmethod
    def group_by_category(
        txs: list[Transaction],
    ) -> dict[Category, list[Transaction]]:
        grouped: dict[Category, list[Transaction]] = {}

        for tx in txs:
            grouped.setdefault(tx.category, []).append(tx)

        return grouped

    @staticmethod
    def group_by_month(
        txs: list[Transaction],
    ) -> dict[str, list[Transaction]]:
        grouped: dict[str, list[Transaction]] = {}

        for tx in txs:
            key = f"{tx.primary_date.year}-{tx.primary_date.month:02d}"
            grouped.setdefault(key, []).append(tx)

        return grouped

    #=================================================
    # queries
    #=================================================
    def get_transactions_for_year(
        self,
        year: int | None,
    ) -> list[Transaction]:

        if year is None:
            return self.transactions

        return self.transactions_by_year.get(year, [])

    def get_transactions_for_time_range(
        self,
        time_range: TimeRange | None
    ) -> list[Transaction]:

        # no specific range selected
        if time_range is None:
            return self.transactions

        if not self.transactions:
            return []

        last_date = self.latest_transaction_date

        if last_date is None:
            return []

        # start of the selected calendar-month period
        # last_date.replace(day=1) does not modify last_date
        start = (
            last_date.replace(day=1)
            - relativedelta(months=time_range.months - 1)
        )

        # filter to the selected period
        return [
            tx
            for tx in self.transactions
            if start <= tx.primary_date <= last_date
        ]

    def get_filtered_transactions(
        self,
        state: DashboardState,
        *,
        use_category_filter: bool = True,
    ) -> list[Transaction]:

        # filter based on year / range selection
        if state.year is not None:
            txs = self.get_transactions_for_year(state.year)
        elif state.time_range is not None:
            txs = self.get_transactions_for_time_range(state.time_range)
        else:
            txs = self.transactions

        if state.bank is not None:
            txs = [tx for tx in txs if tx.bank == state.bank]

        if state.partner is not None:
            txs = [tx for tx in txs if tx.partner == state.partner]

        if use_category_filter and state.category is not None:
            txs = [tx for tx in txs if tx.category == state.category]

        if state.search:
            categories = self.parse_category_search(state.search)

            if categories:
                txs = [tx for tx in txs if tx.category in categories]
            else:
                txs = [tx for tx in txs if self.matches_search(tx, state.search)]

        return txs

    @staticmethod
    def matches_search(tx: Transaction, search: str) -> bool:
        """Case-insensitive search in partner, message, note and label."""
        search_cf = search.casefold()

        return any(
            search_cf in text.casefold()
            for text in (tx.partner_raw, tx.message, tx.note, tx.label)
        )

    @staticmethod
    def parse_category_search(search: str) -> set[Category]:
        """Return the categories of a "PC+Tech" search, empty set for a normal search."""
        names = [name.strip().casefold() for name in search.split("+")]
        by_name = {category.value.casefold(): category for category in Category}

        if len(names) < 2 or any(name not in by_name for name in names):
            return set()

        return {by_name[name] for name in names}

    def get_history_months(self) -> list[str]:
        return sorted({
            f"{tx.primary_date.year}-{tx.primary_date.month:02d}"
            for tx in self.transactions
        })

    def get_available_time_ranges(self) -> list[TimeRange]:
        max_months = self.count_active_months(self.transactions)

        return [
            r for r in TimeRange
            if r.months <= max_months
        ]

    #=================================================
    # category overrides
    #=================================================
    def override_transaction_category(
        self,
        tx: Transaction,
        category: Category,
        note: str,
        label: str,
    ) -> None:

        # store the override data
        self.category_overrides.set(tx.tx_id, category, note, label)

        tx.is_category_overridden = True
        tx.category = category
        tx.note = note
        tx.label = label

    def reset_transaction_category(self, tx: Transaction) -> None:
        self.category_overrides.remove(tx.tx_id)

        tx.is_category_overridden = False
        tx.category = self.auto_categorize(tx)
        tx.note = ""
        tx.label = ""

    #=================================================
    # time logic
    #=================================================
    def resolve_month_span(
        self,
        state: DashboardState,
    ) -> int:

        if state.year is not None:
            year_txs = self.get_transactions_for_year(state.year)
            return self.count_active_months(year_txs)

        if state.time_range is not None:
            return state.time_range.months

        # no period selected, use the whole history
        return self.count_active_months(self.transactions)

    @staticmethod
    def count_active_months(
            txs: list[Transaction]
    ) -> int:
        return len({
            (tx.primary_date.year, tx.primary_date.month)
            for tx in txs
        })

    @staticmethod
    def exclude_incomplete_last_month(
        txs: list[Transaction],
    ) -> tuple[list[Transaction], int]:
        if not txs:
            return txs, 0

        last_date = max(tx.primary_date for tx in txs)

        # latest month is incomplete
        if last_date.day < 25:
            complete_txs = [
                tx
                for tx in txs
                if (
                    tx.primary_date.year != last_date.year
                    or tx.primary_date.month != last_date.month
                )
            ]

            removed_count = len(txs) - len(complete_txs)
            return complete_txs, removed_count

        return txs, 0

    #=================================================
    # basic filters
    #=================================================
    @staticmethod
    def outgoing_transactions(txs: list[Transaction]) -> list[Transaction]:
        return [
            tx for tx in txs
            if tx.direction == Direction.OUT
        ]

    @staticmethod
    def exclude_categories(
            txs: list[Transaction],
            categories: set[Category],
    ) -> list[Transaction]:
        return [
            tx
            for tx in txs
            if tx.category not in categories
        ]

    @staticmethod
    def transactions_in_category(
            txs: list[Transaction],
            category: Category,
    ) -> list[Transaction]:
        return [
            tx
            for tx in txs
            if tx.category == category
        ]

    #=================================================
    # chart logic
    #=================================================
    def pie_chart_transactions(
            self,
            state: DashboardState,
    ) -> list[Transaction]:

        # keep all slices visible when a category is selected
        txs = self.get_filtered_transactions(
            state,
            use_category_filter=False,
        )

        txs = self.chart_transactions(txs, state)

        if state.hide_largest_category:
            txs = self.exclude_largest_category(txs)

        return txs

    def line_chart_transactions(
            self,
            txs: list[Transaction],
            state: DashboardState,
    ) -> list[Transaction]:
        txs = self.chart_transactions(txs, state)

        if state.category is None:
            txs = self.exclude_categories(txs, {Category.SALARY})

        return txs

    @staticmethod
    def chart_transactions(
            txs: list[Transaction],
            state: DashboardState,
    ) -> list[Transaction]:

        exceptions = {
            Category.INTERNAL_TRANSFER,
            Category.REFUNDED
        }

        if not state.include_major_expenses:
            exceptions.add(Category.MAJOR_EXPENSES)

        if not state.include_loan_repay:
            exceptions.add(Category.LOAN_REPAY)

        if not state.include_loan_prepay:
            exceptions.add(Category.LOAN_PREPAY)

        # allow the incoming salary category when requested
        def passes_direction_filter(tx: Transaction) -> bool:
            return (
                tx.direction == Direction.OUT
                or (state.include_salary and tx.category == Category.SALARY)
            )

        # include explicitly selected category, but keep other exclusions hidden
        if state.category in exceptions:
            return [
                tx
                for tx in txs
                if passes_direction_filter(tx)
                and (
                   tx.category == state.category
                   or tx.category not in exceptions
                )
            ]

        # filter them out otherwise
        return [
            tx
            for tx in txs
            if passes_direction_filter(tx)
            and tx.category not in exceptions
        ]

    @staticmethod
    def exclude_largest_category(
        txs: list[Transaction],
    ) -> list[Transaction]:
        category_totals = TxManager.category_totals(txs)

        if len(category_totals) <= 1:
            return txs

        largest_category = max(
            category_totals,
            key=lambda category: category_totals[category]
        )

        return [
            tx
            for tx in txs
            if tx.category != largest_category
        ]

    #=================================================
    # basic aggregations
    #=================================================
    @staticmethod
    def total_amount(txs: list[Transaction]) -> Decimal:
        return sum((abs(tx.amount) for tx in txs), Decimal("0"))

    @staticmethod
    def category_totals(txs: list[Transaction]) -> dict[Category, Decimal]:
        totals: dict[Category, Decimal] = {}

        for tx in txs:
            key = tx.category
            totals[key] = totals.get(key, Decimal("0")) + abs(tx.amount)

        return totals

    @staticmethod
    def monthly_stats(txs: list[Transaction], months: int) -> TxStats:
        total = TxManager.total_amount(txs)
        avg = total / months if months > 0 else Decimal("0")

        return TxStats(
            total=total,
            monthly_average=avg
        )

    @staticmethod
    def category_monthly_stats(
        txs: list[Transaction],
        months: int
    ) -> dict[Category, TxStats]:
        grouped: dict[Category, list[Transaction]] = {}

        for tx in txs:
            grouped.setdefault(tx.category, []).append(tx)

        return {
            cat: TxManager.monthly_stats(items, months)
            for cat, items in grouped.items()
        }

    @staticmethod
    def category_monthly_averages(
            txs: list[Transaction],
            months: int
    ) -> dict[Category, Decimal]:

        totals = TxManager.category_totals(txs)

        if months <= 0:
            return {
                cat: Decimal("0")
                for cat in totals
            }

        return {
            cat: total / months
            for cat, total in totals.items()
        }
