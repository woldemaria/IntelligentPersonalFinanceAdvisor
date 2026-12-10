from collections import defaultdict
from decimal import Decimal

from sqlalchemy.orm import Session

from app.models.transaction import Transaction
from app.models.budget import Budget
from app.models.savings_goal import SavingsGoal
from app.models.debt import Debt


ZERO = Decimal("0.00")


def _format_currency_totals(
    title: str,
    totals: dict[str, Decimal],
) -> list[str]:
    """Format monetary totals without combining different currencies."""

    lines = [title]

    if not totals:
        lines.append("No records available.")
        return lines

    for currency in sorted(totals):
        lines.append(f"- {currency}: {totals[currency]:,.2f}")

    return lines


def build_financial_context(
    db: Session,
    user_id: int,
) -> str:
    """Build currency-aware financial context for one user."""

    transactions = (
        db.query(Transaction)
        .filter(Transaction.user_id == user_id)
        .order_by(Transaction.transaction_date.desc())
        .all()
    )

    budgets = (
        db.query(Budget)
        .filter(
            Budget.user_id == user_id,
            Budget.is_active.is_(True),
        )
        .order_by(Budget.created_at.desc())
        .all()
    )

    savings_goals = (
        db.query(SavingsGoal)
        .filter(
            SavingsGoal.user_id == user_id,
            SavingsGoal.status == "active",
        )
        .order_by(SavingsGoal.created_at.desc())
        .all()
    )

    debts = (
        db.query(Debt)
        .filter(
            Debt.user_id == user_id,
            Debt.status == "active",
        )
        .order_by(Debt.created_at.desc())
        .all()
    )

    income_by_currency: dict[str, Decimal] = defaultdict(
        lambda: ZERO
    )
    expenses_by_currency: dict[str, Decimal] = defaultdict(
        lambda: ZERO
    )

    for transaction in transactions:
        currency = transaction.currency
        amount = Decimal(str(transaction.amount))

        if transaction.transaction_type == "income":
            income_by_currency[currency] += amount
        elif transaction.transaction_type == "expense":
            expenses_by_currency[currency] += amount

    net_by_currency = {
        currency: income_by_currency[currency]
        - expenses_by_currency[currency]
        for currency in (
            set(income_by_currency) | set(expenses_by_currency)
        )
    }

    budget_totals: dict[str, Decimal] = defaultdict(lambda: ZERO)
    budget_spent: dict[str, Decimal] = defaultdict(lambda: ZERO)

    for budget in budgets:
        budget_totals[budget.currency] += Decimal(str(budget.amount))
        budget_spent[budget.currency] += Decimal(
            str(budget.spent_amount)
        )

    savings_by_currency: dict[str, Decimal] = defaultdict(
        lambda: ZERO
    )

    for goal in savings_goals:
        savings_by_currency[goal.currency] += Decimal(
            str(goal.saved_amount)
        )

    debt_by_currency: dict[str, Decimal] = defaultdict(
        lambda: ZERO
    )

    for debt in debts:
        debt_by_currency[debt.currency] += Decimal(
            str(debt.outstanding_balance)
        )

    lines = [
        "FINANCIAL CONTEXT",
        "All monetary values are grouped by currency.",
        "Transaction totals cover all recorded transaction history.",
        "",
    ]

    lines.extend(
        _format_currency_totals(
            "TOTAL INCOME BY CURRENCY",
            dict(income_by_currency),
        )
    )

    lines.append("")

    lines.extend(
        _format_currency_totals(
            "TOTAL EXPENSES BY CURRENCY",
            dict(expenses_by_currency),
        )
    )

    lines.append("")

    lines.extend(
        _format_currency_totals(
            "NET BALANCE BY CURRENCY",
            net_by_currency,
        )
    )

    lines.append("")
    lines.append("ACTIVE BUDGETS")

    if budgets:
        for budget in budgets:
            amount = Decimal(str(budget.amount))
            spent = Decimal(str(budget.spent_amount))
            remaining = amount - spent

            lines.append(
                f"- {budget.name}: "
                f"Budget {amount:,.2f} {budget.currency}; "
                f"spent {spent:,.2f} {budget.currency}; "
                f"remaining {remaining:,.2f} {budget.currency}; "
                f"period {budget.period}."
            )
    else:
        lines.append("No active budgets.")

    lines.append("")

    lines.extend(
        _format_currency_totals(
            "ACTIVE SAVINGS BY CURRENCY",
            dict(savings_by_currency),
        )
    )

    lines.append(f"Active savings goals: {len(savings_goals)}")

    if savings_goals:
        for goal in savings_goals:
            lines.append(
                f"- {goal.name}: "
                f"{Decimal(str(goal.saved_amount)):,.2f} "
                f"of {Decimal(str(goal.target_amount)):,.2f} "
                f"{goal.currency}."
            )

    lines.append("")

    lines.extend(
        _format_currency_totals(
            "OUTSTANDING ACTIVE DEBT BY CURRENCY",
            dict(debt_by_currency),
        )
    )

    lines.append(f"Active debts: {len(debts)}")

    if debts:
        for debt in debts:
            lines.append(
                f"- {debt.name}: "
                f"{Decimal(str(debt.outstanding_balance)):,.2f} "
                f"{debt.currency} outstanding; "
                f"interest rate {debt.interest_rate}%."
            )

    lines.extend([
        "",
        "IMPORTANT:",
        "- Never add amounts with different currencies.",
        "- Do not assume currency conversion rates.",
        "- Use only the financial figures supplied above.",
        "- Distinguish transaction history from active financial goals.",
        "- Do not treat budget allocations as actual expenses.",
    ])

    return "\n".join(lines)
