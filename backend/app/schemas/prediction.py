
from datetime import datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class SpendingPredictionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    user_id: int
    predicted_amount: Decimal = Field(
        ge=0,
        decimal_places=2,
    )
    target_period: str = Field(
        pattern=r"^\d{4}-(0[1-9]|1[0-2])$"
    )
    method: Literal[
        "random_forest",
        "moving_average",
        "insufficient_history",
    ]
    sample_size: int = Field(ge=0)

    model_name: str | None = None
    model_algorithm: str | None = None
    model_trained_at: datetime | None = None
    message: str
