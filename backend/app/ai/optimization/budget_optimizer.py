
from decimal import Decimal, ROUND_HALF_UP
from typing import Iterable, Mapping

from app.ai.optimization.astar import astar_optimize
from app.ai.optimization.cost_function import (
    calculate_allocation_cost,
    calculate_priority_allocation,
)
from app.ai.optimization.problem_definition import (
    BudgetOptimizationProblem,
    create_budget_problem,
)
from app.ai.optimization.uniform_cost_search import (
    uniform_cost_optimize,
)


CENT = Decimal("0.01")


def _validate_money(value: Decimal, field_name: str) -> Decimal:
    """Validate and normalize a monetary amount."""
    amount = Decimal(str(value))

    if not amount.is_finite():
        raise ValueError(f"{field_name} must be finite.")

    if amount < 0:
        raise ValueError(f"{field_name} cannot be negative.")

    if amount != amount.quantize(CENT, rounding=ROUND_HALF_UP):
        raise ValueError(
            f"{field_name} must have at most two decimal places."
        )

    return amount.quantize(CENT)


def optimize_budget_allocation(
    total_budget: Decimal,
    categories: Iterable[str],
    priorities: dict[str, int] | None = None,
) -> dict[str, Decimal]:
    """
    Allocate a budget proportionally according to category priorities.

    This function preserves the original public interface.
    """
    budget = _validate_money(total_budget, "Total budget")

    category_list = list(
        dict.fromkeys(
            category.strip()
            for category in categories
            if isinstance(category, str) and category.strip()
        )
    )

    if not category_list:
        return {}

    return optimize_budget_with_constraints(
        total_budget=budget,
        categories=category_list,
        priorities=priorities,
    )


def optimize_budget_with_constraints(
    total_budget: Decimal,
    categories: Iterable[str],
    priorities: Mapping[str, int] | None = None,
    minimum_allocations: Mapping[str, Decimal] | None = None,
    maximum_allocations: Mapping[str, Decimal] | None = None,
) -> dict[str, Decimal]:
    """
    Generate a priority-based allocation respecting category limits.

    Minimum and maximum amounts are treated as hard constraints.
    """
    budget = _validate_money(total_budget, "Total budget")

    category_list = list(
        dict.fromkeys(
            category.strip()
            for category in categories
            if isinstance(category, str) and category.strip()
        )
    )

    if not category_list:
        if budget > 0:
            raise ValueError(
                "At least one category is required for a positive budget."
            )
        return {}

    problem = create_budget_problem(
        total_budget=budget,
        categories=category_list,
        priorities=dict(priorities or {}),
        minimum_allocations=dict(minimum_allocations or {}),
        maximum_allocations=dict(maximum_allocations or {}),
    )

    allocation = calculate_priority_allocation(problem)

    _validate_allocation(problem, allocation)

    return allocation


def _validate_allocation(
    problem: BudgetOptimizationProblem,
    allocation: Mapping[str, Decimal],
) -> None:
    """Verify that an allocation satisfies all budget constraints."""
    total = Decimal("0.00")

    for category in problem.categories:
        amount = Decimal(str(allocation.get(category, 0)))

        if not amount.is_finite() or amount < 0:
            raise ValueError(
                f"Invalid allocation for category: {category}"
            )

        if amount < problem.minimum_allocations[category]:
            raise ValueError(
                f"Allocation is below the minimum for {category}."
            )

        if amount > problem.maximum_allocations[category]:
            raise ValueError(
                f"Allocation exceeds the maximum for {category}."
            )

        total += amount

    if total != problem.total_budget:
        raise ValueError(
            "Allocation total does not equal the available budget."
        )


def optimize_budget(
    total_budget: Decimal,
    categories: Iterable[str],
    priorities: Mapping[str, int] | None = None,
    minimum_allocations: Mapping[str, Decimal] | None = None,
    maximum_allocations: Mapping[str, Decimal] | None = None,
    algorithm: str = "priority",
    step_size: Decimal = Decimal("10.00"),
    max_iterations: int = 10000,
) -> dict:
    """
    Optimize budget allocation using priority, A*, or UCS.

    Supported algorithms:
        priority: Deterministic priority-based allocation.
        astar: Bounded A* search.
        ucs: Bounded Uniform Cost Search.
        compare: Run both searches and select the better valid result.

    A bounded search is not guaranteed to find the global optimum.
    """
    budget = _validate_money(total_budget, "Total budget")

    category_list = list(
        dict.fromkeys(
            category.strip()
            for category in categories
            if isinstance(category, str) and category.strip()
        )
    )

    if not category_list:
        raise ValueError("At least one category is required.")

    if algorithm not in {"priority", "astar", "ucs", "compare"}:
        raise ValueError(
            "Unsupported algorithm. Use priority, astar, ucs, or compare."
        )

    problem = create_budget_problem(
        total_budget=budget,
        categories=category_list,
        priorities=dict(priorities or {}),
        minimum_allocations=dict(minimum_allocations or {}),
        maximum_allocations=dict(maximum_allocations or {}),
    )

    if algorithm == "priority":
        allocation = calculate_priority_allocation(problem)
        _validate_allocation(problem, allocation)

        return {
            "status": "success",
            "algorithm": "priority",
            "allocation": allocation,
            "total_budget": budget,
            "allocated_total": sum(
                allocation.values(), Decimal("0.00")
            ),
            "remaining_budget": Decimal("0.00"),
            "cost": calculate_allocation_cost(problem, allocation),
            "optimal": True,
            "iterations": 0,
            "message": "Budget allocated using priority weights and hard constraints.",
        }

    search_results = []

    if algorithm in {"astar", "compare"}:
        search_results.append(
            ("astar", astar_optimize(
                problem,
                step_size=step_size,
                max_iterations=max_iterations,
            ))
        )

    if algorithm in {"ucs", "compare"}:
        search_results.append(
            ("ucs", uniform_cost_optimize(
                problem,
                step_size=step_size,
                max_iterations=max_iterations,
            ))
        )

    valid_results = []

    for name, result in search_results:
        if result.get("status") != "success":
            continue

        candidate = result.get("allocation", {})

        try:
            _validate_allocation(problem, candidate)
        except (ValueError, ArithmeticError):
            continue

        candidate_cost = calculate_allocation_cost(
            problem,
            candidate,
        )

        valid_results.append({
            "algorithm": name,
            "allocation": candidate,
            "cost": candidate_cost,
            "iterations": result.get("iterations", 0),
            "optimal": False,
        })

    if not valid_results:
        return {
            "status": "no_solution",
            "algorithm": algorithm,
            "allocation": {},
            "total_budget": budget,
            "allocated_total": Decimal("0.00"),
            "remaining_budget": budget,
            "cost": None,
            "optimal": False,
            "iterations": sum(
                result.get("iterations", 0)
                for _, result in search_results
            ),
            "message": (
                "The selected search algorithm did not produce "
                "a valid allocation within its search limit."
            ),
        }

    best = min(valid_results, key=lambda item: item["cost"])

    return {
        "status": "success",
        "algorithm": best["algorithm"],
        "allocation": best["allocation"],
        "total_budget": budget,
        "allocated_total": sum(
            best["allocation"].values(),
            Decimal("0.00"),
        ),
        "remaining_budget": Decimal("0.00"),
        "cost": best["cost"],
        "optimal": best["optimal"],
        "iterations": best["iterations"],
        "message": (
            f"Valid allocation found using {best['algorithm']} search. "
            "Global optimality is not guaranteed."
        ),
    }
