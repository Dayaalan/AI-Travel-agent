from collections import Counter

from fastapi import FastAPI
from fastapi.responses import JSONResponse
from google.genai import errors
from pydantic import BaseModel, Field

from ai import Day, Plan, generate_plan

app = FastAPI()


@app.exception_handler(errors.ServerError)
def gemini_unavailable(request, error):
    return JSONResponse(
        status_code=503,
        content={"detail": "Gemini is busy right now. Try again in a few minutes."},
    )


class TripRequest(BaseModel):
    start: str = Field(min_length=1)
    destination: str = Field(min_length=1)
    days: int = Field(gt=0, le=30)
    budget: int = Field(gt=0)
    travellers: int = Field(default=1, gt=0, le=20)


def day_total(day: Day) -> int:
    return sum(item.cost for item in day.items)


def plan_total(plan: Plan) -> int:
    return sum(day_total(day) for day in plan.days)


@app.post("/plan")
def plan_trip(trip: TripRequest):
    details = (trip.start, trip.destination, trip.days, trip.budget, trip.travellers)
    plan = generate_plan(*details)
    if plan_total(plan) > trip.budget:
        retry = generate_plan(*details, over_total=plan_total(plan))
        plan = min(plan, retry, key=plan_total)

    total = plan_total(plan)
    category_totals = Counter()
    for day in plan.days:
        for item in day.items:
            category_totals[item.category] += item.cost

    if total <= trip.budget:
        message = f"The estimated cost of {total} INR is within your budget."
    else:
        message = (
            f"Over budget by {total - trip.budget} INR even after a retry. "
            "Raise the budget, shorten the trip or reduce the number of travellers."
        )

    return {
        "within_budget": total <= trip.budget,
        "message": message,
        "budget": trip.budget,
        "total": total,
        "remaining": trip.budget - total,
        "category_totals": category_totals,
        "days": [{**day.model_dump(), "total": day_total(day)} for day in plan.days],
        "notes": plan.notes,
        "top_places": plan.top_places,
        "stays": plan.stays,
    }
