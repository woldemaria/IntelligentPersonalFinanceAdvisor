
import heapq
from decimal import Decimal
from itertools import count

from app.ai.optimization.cost_function import (
    calculate_allocation_cost,
)
from app.ai.optimization.problem_definition import (
    BudgetOptimizationProblem,
)


CENT = Decimal("0.01")


def astar_optimize(
    problem: BudgetOptimizationProblem,
    step_size: Decimal = Decimal("10.00"),
    max_iterations: int = 10000,
) -> dict:
    """
    Optimize budget allocation using bounded A* search.

    Search states represent partial budget allocations.
    Complete states are evaluated using the allocation cost.
    """

    step_size = Decimal(str(step_size))

    if not step_size.is_finite() or step_size <= 0:
        raise ValueError("step_size must be greater than zero.")

    if max_iterations < 1:
        raise ValueError("max_iterations must be positive.")

    categories = problem.categories
    category_count = len(categories)

    minimums = tuple(
        problem.minimum_allocations[category]
        for category in categories
    )

    maximums = tuple(
        problem.maximum_allocations[category]
        for category in categories
    )

    priorities = tuple(
        problem.priorities[category]
        for category in categories
    )

    initial = tuple(
        Decimal("0.00") for _ in categories
    )

    sequence = count()
    queue = []

    heapq.heappush(
        queue,
        (
            Decimal("0.00"),
            next(sequence),
            initial,
        ),
    )

    visited = set()
    best_state = None
    best_cost = None
    iterations = 0

    def total_allocated(state):
        return sum(state, Decimal("0.00"))

    def heuristic(state):
        """
        Lower-bound estimate based on unmet minimum requirements.

        This is a search-ordering heuristic, not a proof of
        optimality for the full allocation cost function.
        """
        missing_minimum = sum(
            (
                max(
                    Decimal("0.00"),
                    minimums[index] - state[index],
                )
                for index in range(category_count)
            ),
            Decimal("0.00"),
        )

        remaining = problem.total_budget - total_allocated(state)

        if remaining < missing_minimum:
            return Decimal("Infinity")

        return Decimal("0.00")

    def can_complete(state):
        allocated = total_allocated(state)
        remaining = problem.total_budget - allocated

        if remaining < 0:
            return False

        missing_minimum = sum(
            (
                max(
                    Decimal("0.00"),
                    minimums[index] - state[index],
                )
                for index in range(category_count)
            ),
            Decimal("0.00"),
        )

        remaining_capacity = sum(
            (
                maximums[index] - state[index]
                for index in range(category_count)
            ),
            Decimal("0.00"),
        )

        return (
            missing_minimum <= remaining
            and remaining <= remaining_capacity
        )

    while queue and iterations < max_iterations:
        _, _, state = heapq.heappop(queue)

        if state in visited:
            continue

        visited.add(state)
        iterations += 1

        allocated = total_allocated(state)
        remaining = problem.total_budget - allocated

        if remaining == 0:
            allocation = {
                category: state[index]
                for index, category in enumerate(categories)
            }

            try:
                cost = calculate_allocation_cost(
                    problem,
                    allocation,
                )
            except ValueError:
                continue

            if best_cost is None or cost < best_cost:
                best_cost = cost
                best_state = state

            continue

        if remaining < 0:
            continue

        for index, category in enumerate(categories):
            capacity = maximums[index] - state[index]

            if capacity <= 0:
                continue

            increment = min(
                step_size,
                capacity,
                remaining,
            )

            if increment <= 0:
                continue

            next_state = list(state)
            next_state[index] = (
                next_state[index] + increment
            ).quantize(CENT)

            next_state = tuple(next_state)

            if next_state in visited:
                continue

            if not can_complete(next_state):
                continue

            allocation = {
                name: next_state[position]
                for position, name in enumerate(categories)
            }

            # Use the current allocation cost as a search-ordering
            # score instead of adding intermediate costs to path cost.
            current_cost = calculate_allocation_cost(
                problem,
                allocation,
            )

            estimated_cost = (
                current_cost + heuristic(next_state)
            )

            heapq.heappush(
                queue,
                (
                    estimated_cost,
                    next(sequence),
                    next_state,
                ),
            )

    if best_state is None:
        return {
            "status": "no_solution",
            "allocation": {},
            "cost": None,
            "iterations": iterations,
            "optimal": False,
            "message": (
                "No feasible allocation was found within "
                "the configured search limit."
            ),
        }

    allocation = {
        category: best_state[index].quantize(CENT)
        for index, category in enumerate(categories)
    }

    return {
        "status": "success",
        "allocation": allocation,
        "cost": best_cost,
        "iterations": iterations,
        "optimal": False,
        "message": (
            "A feasible allocation was found using bounded A* search. "
            "Global optimality is not guaranteed."
        ),
    }
