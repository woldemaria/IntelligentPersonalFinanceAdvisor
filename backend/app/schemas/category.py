
from datetime import datetime
from typing import Literal, Annotated

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    StringConstraints,
)


CategoryName = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True,
        min_length=2,
        max_length=100,
    ),
]


class CategoryBase(BaseModel):
    name: CategoryName

    category_type: Literal[
        "income",
        "expense",
    ]

    description: str | None = Field(
        default=None,
        max_length=1000,
    )

    icon: str | None = Field(
        default=None,
        max_length=50,
    )

    color: str | None = Field(
        default=None,
        max_length=20,
    )


class CategoryCreate(CategoryBase):
    pass


class CategoryUpdate(BaseModel):
    name: CategoryName | None = None

    category_type: Literal[
        "income",
        "expense",
    ] | None = None

    description: str | None = Field(
        default=None,
        max_length=1000,
    )

    icon: str | None = Field(
        default=None,
        max_length=50,
    )

    color: str | None = Field(
        default=None,
        max_length=20,
    )

    is_active: bool | None = None


class CategoryResponse(CategoryBase):
    id: int
    is_default: bool
    is_active: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
