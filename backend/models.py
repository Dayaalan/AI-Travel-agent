from datetime import date
from typing import Literal

from pydantic import BaseModel, Field, model_validator


class PlanRequest(BaseModel):
    start: str = Field(min_length=1)
    destination: str = Field(min_length=1)
    start_date: date
    end_date: date
    budget: float = Field(gt=0)
    currency: str = "USD"

    @model_validator(mode="after")
    def check_dates(self):
        if self.end_date < self.start_date:
            raise ValueError("end_date must be on or after start_date")
        return self


# What Claude returns. Costs are per item; totals are computed in code, not by the model.
class PlanItem(BaseModel):
    time: str
    title: str
    category: Literal["transport", "lodging", "food", "activity", "other"]
    cost: float


class PlanDay(BaseModel):
    day: int
    date: date
    items: list[PlanItem]


class DraftPlan(BaseModel):
    days: list[PlanDay]
    notes: str


# What the API returns.
class DayWithTotal(PlanDay):
    day_total: float


class TripPlan(BaseModel):
    days: list[DayWithTotal]
    notes: str
    currency: str
    budget: float
    total_cost: float
    within_budget: bool
