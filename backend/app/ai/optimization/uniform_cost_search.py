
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


def uniform_cost_optimize(
    problem: BudgetOptimizationProblem,
    step_size: Decimal = Decimal("10.00"),
    max_iterations: int = 10000,
) -> dict:
    """
    Find a low-cost feasible allocation using Uniform Cost Search.

    Each transition allocates money to exactly one category.

    The transition cost is the non-negative increase in the
    objective function, rather than the entire objective at
    every intermediate state.

    Search is bounded by max_iterations.
    """

    step_size = Decimal(str(step_size))

    if not step_size.is_finite() or step_size <= 0:
        raise ValueError("step_size must be greater than zero.")

    if step_size != step_size.quantize(CENT):
        raise ValueError(
            "step_size must have at most two decimal places."
        )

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

    initial = tuple(
        Decimal("0.00") for _ in categories
    )

    sequence = count()
    queue = []

    best_cost_by_state = {
        initial: Decimal("0.00")
    }

    heapq.heappush(
        queue,
        (
            Decimal("0.00"),
            next(sequence),
            initial,
        ),
    )

    best_state = None
    best_cost = None
    iterations = 0

    def total_allocated(state):
        return sum(state, Decimal("0.00"))

    def can_complete(state):
        allocated = total_allocated(state)
        remaining = problem.total_budget - allocated

        if remaining < 0:
            return False

        minimum_remaining = sum(
            (
                max(
                    Decimal("0.00"),
                    minimums[index] - state[index],
                )
                for index in range(category_count)
            ),
            Decimal("0.00"),
        )

        maximum_remaining = sum(
            (
                maximums[index] - state[index]
                for index in range(category_count)
            ),
            Decimal("0.00"),
        )

        return (
            minimum_remaining <= remaining
            <= maximum_remaining
        )

    def allocation_cost(state):
        allocation = {
            category: state[index]
            for index, category in enumerate(categories)
        }

        return calculate_allocation_cost(
            problem,
            allocation,
        )

    while queue and iterations < max_iterations:
        path_cost, _, state = heapq.heappop(queue)

        # Ignore stale queue entries.
        if path_cost != best_cost_by_state.get(state):
            continue

        iterations += 1

        allocated = total_allocated(state)
        remaining = problem.total_budget - allocated

        if remaining == 0:
            final_cost = allocation_cost(state)

            if best_cost is None or final_cost < best_cost:
                best_cost = final_cost
                best_state = state

            # UCS can stop when a complete state is popped
            # only when the transition costs represent the
            # actual additive objective and are non-negative.
            # This implementation explores remaining candidates
            # within its configured bound instead.
            continue

        if remaining < 0:
            continue

        current_objective = allocation_cost(state)

        for index, category in enumerate(categories):
            capacity = maximums[index] - state[index]

            if capacity < CENT:
                continue

            increment = min(
                step_size,
                capacity,
                remaining,
            ).quantize(CENT)

            if increment <= 0:
                continue

            next_state = list(state)

            next_state[index] = (
                next_state[index] + increment
            ).quantize(CENT)

            next_state = tuple(next_state)

            if not can_complete(next_state):
                continue

            next_objective = allocation_cost(next_state)

            transition_cost = (
                next_objective - current_objective
            )

            if transition_cost < 0:
                transition_cost = Decimal("0.00")

            next_path_cost = (
                path_cost + transition_cost
            )

            previous_cost = best_cost_by_state.get(next_state)

            if (
                previous_cost is None
                or next_path_cost < previous_cost
            ):
                best_cost_by_state[next_state] = next_path_cost

                heapq.heappush(
                    queue,
                    (
                        next_path_cost,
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
            "complete": not queue,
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
        "complete": not queue,
        "message": (
            "A feasible allocation was found using bounded "
            "Uniform Cost Search. Global optimality is not guaranteed."
        ),
    }
