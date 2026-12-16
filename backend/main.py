from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException

load_dotenv()

import ai  # noqa: E402
from models import DayWithTotal, PlanRequest, TripPlan  # noqa: E402

app = FastAPI()


@app.post("/plan", response_model=TripPlan)
def plan(req: PlanRequest) -> TripPlan:
    try:
        draft = ai.generate_plan(req)
    except ai.PlanningError as e:
        raise HTTPException(status_code=502, detail=str(e))

    days = [
        DayWithTotal(**d.model_dump(), day_total=round(sum(i.cost for i in d.items), 2))
        for d in draft.days
    ]
    total = round(sum(d.day_total for d in days), 2)
    return TripPlan(
        days=days,
        notes=draft.notes,
        currency=req.currency,
        budget=req.budget,
        total_cost=total,
        within_budget=total <= req.budget,
    )
