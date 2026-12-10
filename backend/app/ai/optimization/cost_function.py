
from decimal import Decimal, ROUND_FLOOR
from typing import Mapping

from app.ai.optimization.problem_definition import (
    BudgetOptimizationProblem,
)


CENT = Decimal("0.01")


def _money(value: Decimal, field_name: str) -> Decimal:
    """Validate monetary precision and normalize to cents."""
    amount = Decimal(str(value))

    if not amount.is_finite():
        raise ValueError(f"{field_name} must be finite.")

    if amount < 0:
        raise ValueError(f"{field_name} cannot be negative.")

    if amount != amount.quantize(CENT):
        raise ValueError(
            f"{field_name} must have at most two decimal places."
        )

    return amount


def calculate_allocation_cost(
    problem: BudgetOptimizationProblem,
    allocation: Mapping[str, Decimal],
) -> Decimal:
    """
    Calculate priority-weighted absolute deviation from ideal allocation.

    Lower values represent better allocations.

    Feasibility is evaluated separately from this objective.
    """
    total_cost = Decimal("0")
    total_weight = sum(problem.priorities.values())

    for category in problem.categories:
        amount = _money(
            allocation.get(category, Decimal("0.00")),
            f"Allocation for {category}",
        )

        priority = Decimal(problem.priorities[category])

        ideal_amount = (
            problem.total_budget
            * priority
            / Decimal(total_weight)
        )

        deviation = abs(amount - ideal_amount)

        total_cost += deviation / priority

    return total_cost


def calculate_priority_allocation(
    problem: BudgetOptimizationProblem,
) -> dict[str, Decimal]:
    """
    Calculate an exact cent-level minimum-cost allocation.

    The objective is:

        Minimize sum(
            abs(allocation[i] - ideal[i]) / priority[i]
        )

    Subject to:
        - Every allocation is non-negative.
        - Every category satisfies its minimum.
        - Every category satisfies its maximum.
        - The allocated total equals the available budget.

    Uses marginal-cost allocation for the separable convex objective.
    """
    categories = problem.categories

    total_budget = _money(
        problem.total_budget,
        "Total budget",
    )

    total_weight = sum(problem.priorities.values())

    allocation = {}
    marginal_segments = []

    allocated_total = Decimal("0.00")

    for category in categories:
        minimum = _money(
            problem.minimum_allocations[category],
            f"Minimum for {category}",
        )

        maximum = _money(
            problem.maximum_allocations[category],
            f"Maximum for {category}",
        )

        if minimum > maximum:
            raise ValueError(
                f"Minimum exceeds maximum for {category}."
            )

        priority = Decimal(problem.priorities[category])

        ideal = (
            total_budget
            * priority
            / Decimal(total_weight)
        )

        current = minimum

        allocation[category] = current
        allocated_total += current

        remaining_capacity = maximum - current

        if remaining_capacity == 0:
            continue

        # Allocate increments below the ideal amount first.
        if current < ideal:
            below_capacity = min(
                remaining_capacity,
                ideal - current,
            )

            full_decreasing_cents = int(
                (below_capacity / CENT).to_integral_value(
                    rounding=ROUND_FLOOR
                )
            )

            if full_decreasing_cents > 0:
                marginal_segments.append((
                    -CENT / priority,
                    full_decreasing_cents,
                    category,
                ))

                current += CENT * full_decreasing_cents
                remaining_capacity -= CENT * full_decreasing_cents

            # Handle the single cent that may cross the ideal.
            if (
                remaining_capacity >= CENT
                and current < ideal
                and current + CENT > ideal
            ):
                next_amount = current + CENT

                crossing_cost = (
                    abs(next_amount - ideal)
                    - abs(current - ideal)
                ) / priority

                marginal_segments.append((
                    crossing_cost,
                    1,
                    category,
                ))

                current = next_amount
                remaining_capacity -= CENT

        # Above the ideal, each additional cent has a positive
        # marginal cost of CENT / priority.
        remaining_cents = int(
            (remaining_capacity / CENT).to_integral_value(
                rounding=ROUND_FLOOR
            )
        )

        if remaining_cents > 0:
            marginal_segments.append((
                CENT / priority,
                remaining_cents,
                category,
            ))

    remaining_budget = total_budget - allocated_total

    if remaining_budget < 0:
        raise ValueError(
            "Minimum allocations exceed the available budget."
        )

    if remaining_budget != remaining_budget.quantize(CENT):
        raise ValueError("Remaining budget must be expressed in cents.")

    remaining_cents = int(remaining_budget / CENT)

    # Allocate each remaining cent to the lowest marginal-cost
    # segment. Convexity ensures this ordering minimizes the objective.
    marginal_segments.sort(
        key=lambda segment: segment[0]
    )

    for marginal_cost, capacity, category in marginal_segments:
        if remaining_cents == 0:
            break

        assigned_cents = min(capacity, remaining_cents)

        allocation[category] += CENT * assigned_cents
        remaining_cents -= assigned_cents

    if remaining_cents != 0:
        raise ValueError(
            "Category maximum limits cannot accommodate the budget."
        )

    allocation = {
        category: amount.quantize(CENT)
        for category, amount in allocation.items()
    }

    # Final feasibility verification.
    if sum(allocation.values(), Decimal("0.00")) != total_budget:
        raise ValueError(
            "Allocation does not equal the available budget."
        )

    for category in categories:
        if allocation[category] < problem.minimum_allocations[category]:
            raise ValueError(
                f"Allocation below minimum for {category}."
            )

        if allocation[category] > problem.maximum_allocations[category]:
            raise ValueError(
                f"Allocation above maximum for {category}."
            )

    return allocation
