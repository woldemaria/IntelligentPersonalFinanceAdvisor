
from decimal import Decimal
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.core.permissions import get_current_active_user
from app.models.user import User

from app.ai.optimization.budget_optimizer import (
    optimize_budget_allocation,
    optimize_budget_with_constraints,
    optimize_budget,
)


router = APIRouter()


class BudgetOptimizationRequest(BaseModel):
    total_budget: Decimal = Field(gt=0)
    categories: list[str] = Field(min_length=1, max_length=50)
    priorities: dict[str, int] = Field(default_factory=dict)
    minimum_allocations: dict[str, Decimal] = Field(default_factory=dict)
    maximum_allocations: dict[str, Decimal] = Field(default_factory=dict)
    algorithm: Literal["priority", "astar", "ucs", "compare"] = "priority"
    step_size: Decimal = Field(default=Decimal("10.00"), gt=0)
    max_iterations: int = Field(default=10000, ge=1, le=100000)


@router.get("/allocate")
def allocate_budget(
    total_budget: Decimal = Query(gt=0),
    categories: str = Query(
        min_length=1,
        description="Comma-separated category names",
    ),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    """Allocate a budget proportionally across categories."""

    category_list = [
        item.strip()
        for item in categories.split(",")
        if item.strip()
    ]

    if not category_list:
        raise HTTPException(
            status_code=400,
            detail="At least one valid category is required.",
        )

    try:
        allocation = optimize_budget_allocation(
            total_budget=total_budget,
            categories=category_list,
        )

        return {
            "status": "success",
            "allocation": allocation,
            "total_budget": total_budget,
            "allocated_total": sum(
                allocation.values(),
                Decimal("0.00"),
            ),
        }

    except ValueError as exc:
        raise HTTPException(
            status_code=422,
            detail=str(exc),
        ) from exc


@router.post("/allocate/constrained")
def allocate_budget_with_constraints(
    request: BudgetOptimizationRequest,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    """Allocate a budget using category minimum and maximum limits."""

    try:
        allocation = optimize_budget_with_constraints(
            total_budget=request.total_budget,
            categories=request.categories,
            priorities=request.priorities,
            minimum_allocations=request.minimum_allocations,
            maximum_allocations=request.maximum_allocations,
        )

        return {
            "status": "success",
            "allocation": allocation,
            "total_budget": request.total_budget,
            "allocated_total": sum(
                allocation.values(),
                Decimal("0.00"),
            ),
            "remaining_budget": Decimal("0.00"),
        }

    except (ValueError, ArithmeticError) as exc:
        raise HTTPException(
            status_code=422,
            detail=str(exc),
        ) from exc


@router.post("/optimize")
def optimize_budget_endpoint(
    request: BudgetOptimizationRequest,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    """
    Optimize budget allocation using priority, A*, or UCS.
    """

    try:
        result = optimize_budget(
            total_budget=request.total_budget,
            categories=request.categories,
            priorities=request.priorities,
            minimum_allocations=request.minimum_allocations,
            maximum_allocations=request.maximum_allocations,
            algorithm=request.algorithm,
            step_size=request.step_size,
            max_iterations=request.max_iterations,
        )

        return result

    except (ValueError, ArithmeticError) as exc:
        raise HTTPException(
            status_code=422,
            detail=str(exc),
        ) from exc
