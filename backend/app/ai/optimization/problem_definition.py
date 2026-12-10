
from dataclasses import dataclass, field
from decimal import Decimal
from typing import Mapping


CENT = Decimal("0.01")


def _to_decimal(value, field_name: str) -> Decimal:
    """Convert and validate a monetary value."""
    try:
        amount = Decimal(str(value))
    except (ValueError, TypeError, ArithmeticError) as exc:
        raise ValueError(
            f"{field_name} must be a valid monetary amount."
        ) from exc

    if not amount.is_finite():
        raise ValueError(f"{field_name} must be finite.")

    if amount < 0:
        raise ValueError(f"{field_name} cannot be negative.")

    if amount != amount.quantize(CENT):
        raise ValueError(
            f"{field_name} must have at most two decimal places."
        )

    return amount.quantize(CENT)


def _validate_mapping(value, field_name: str) -> dict:
    """Ensure optional configuration values are mappings."""
    if value is None:
        return {}

    if not isinstance(value, Mapping):
        raise ValueError(f"{field_name} must be a mapping.")

    return dict(value)


def _validate_priority(value, category: str) -> int:
    """Validate a positive integer category priority."""
    if isinstance(value, bool):
        raise ValueError(
            f"Priority for {category} must be a positive integer."
        )

    try:
        priority = int(value)
    except (ValueError, TypeError, OverflowError) as exc:
        raise ValueError(
            f"Priority for {category} must be a positive integer."
        ) from exc

    if priority < 1 or priority != value:
        raise ValueError(
            f"Priority for {category} must be a positive integer."
        )

    return priority


@dataclass(frozen=True)
class BudgetOptimizationProblem:
    """
    Immutable definition of a constrained budget allocation problem.

    The problem defines:
    - Total available budget.
    - Budget allocation categories.
    - Category priority weights.
    - Minimum category allocations.
    - Maximum category allocations.
    """

    total_budget: Decimal

    categories: tuple[str, ...]

    priorities: Mapping[str, int] = field(
        default_factory=dict
    )

    minimum_allocations: Mapping[str, Decimal] = field(
        default_factory=dict
    )

    maximum_allocations: Mapping[str, Decimal] = field(
        default_factory=dict
    )

    def __post_init__(self):
        # Validate total budget.
        total_budget = _to_decimal(
            self.total_budget,
            "Total budget",
        )

        # Validate category collection.
        if isinstance(self.categories, (str, bytes)):
            raise ValueError(
                "Categories must be a collection of category names."
            )

        try:
            raw_categories = tuple(self.categories)
        except TypeError as exc:
            raise ValueError(
                "Categories must be iterable."
            ) from exc

        normalized_categories = []

        for category in raw_categories:
            if not isinstance(category, str):
                raise ValueError(
                    "Every category must be a string."
                )

            category = category.strip()

            if not category:
                continue

            if category not in normalized_categories:
                normalized_categories.append(category)

        if not normalized_categories:
            raise ValueError(
                "At least one valid budget category is required."
            )

        categories = tuple(normalized_categories)
        category_set = set(categories)

        # Validate configuration mappings.
        raw_priorities = _validate_mapping(
            self.priorities,
            "Priorities",
        )

        raw_minimums = _validate_mapping(
            self.minimum_allocations,
            "Minimum allocations",
        )

        raw_maximums = _validate_mapping(
            self.maximum_allocations,
            "Maximum allocations",
        )

        # Reject configuration for unknown categories.
        for field_name, mapping in (
            ("Priorities", raw_priorities),
            ("Minimum allocations", raw_minimums),
            ("Maximum allocations", raw_maximums),
        ):
            unknown = set(mapping) - category_set

            if unknown:
                raise ValueError(
                    f"{field_name} contain unknown categories: "
                    f"{', '.join(map(str, sorted(unknown, key=str)))}"
                )

        # Validate category priorities.
        priorities = {}

        for category in categories:
            priorities[category] = _validate_priority(
                raw_priorities.get(category, 1),
                category,
            )

        # Validate allocation limits.
        minimums = {}
        maximums = {}

        for category in categories:
            minimum = _to_decimal(
                raw_minimums.get(category, Decimal("0.00")),
                f"Minimum allocation for {category}",
            )

            maximum_value = raw_maximums.get(
                category,
                total_budget,
            )

            maximum = _to_decimal(
                maximum_value,
                f"Maximum allocation for {category}",
            )

            if minimum > maximum:
                raise ValueError(
                    f"Minimum allocation exceeds maximum "
                    f"for {category}."
                )

            if minimum > total_budget:
                raise ValueError(
                    f"Minimum allocation for {category} "
                    f"exceeds the total budget."
                )

            minimums[category] = minimum
            maximums[category] = maximum

        # Verify global budget feasibility.
        minimum_total = sum(
            minimums.values(),
            Decimal("0.00"),
        )

        maximum_total = sum(
            maximums.values(),
            Decimal("0.00"),
        )

        if minimum_total > total_budget:
            raise ValueError(
                "Minimum category allocations exceed "
                "the total budget."
            )

        if maximum_total < total_budget:
            raise ValueError(
                "Maximum category allocations cannot cover "
                "the total budget."
            )

        # Store normalized values in the frozen dataclass.
        object.__setattr__(
            self,
            "total_budget",
            total_budget,
        )

        object.__setattr__(
            self,
            "categories",
            categories,
        )

        object.__setattr__(
            self,
            "priorities",
            priorities,
        )

        object.__setattr__(
            self,
            "minimum_allocations",
            minimums,
        )

        object.__setattr__(
            self,
            "maximum_allocations",
            maximums,
        )


def create_budget_problem(
    total_budget: Decimal,
    categories: list[str],
    priorities: dict[str, int] | None = None,
    minimum_allocations: dict[str, Decimal] | None = None,
    maximum_allocations: dict[str, Decimal] | None = None,
) -> BudgetOptimizationProblem:
    """
    Create a validated budget optimization problem.

    This factory maintains compatibility with existing
    optimization modules.
    """
    return BudgetOptimizationProblem(
        total_budget=total_budget,
        categories=tuple(categories),
        priorities=priorities or {},
        minimum_allocations=minimum_allocations or {},
        maximum_allocations=maximum_allocations or {},
    )
