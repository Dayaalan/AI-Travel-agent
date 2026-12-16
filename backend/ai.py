"""All Claude API calls live here."""

import anthropic

from models import DraftPlan, PlanRequest

MODEL = "claude-opus-5-5"

SYSTEM = (
    "You are a travel planner. Plan a trip day by day, covering transport there and back, "
    "lodging, food and activities. Give every item a realistic estimated cost in the "
    "requested currency. The sum of all item costs must not exceed the budget. "
    "Use notes for assumptions and money-saving tips."
)


class PlanningError(Exception):
    pass


def generate_plan(req: PlanRequest) -> DraftPlan:
    client = anthropic.Anthropic()  # reads ANTHROPIC_API_KEY from the environment
    nights = (req.end_date - req.start_date).days
    prompt = (
        f"From: {req.start}\nTo: {req.destination}\n"
        f"Dates: {req.start_date} to {req.end_date} ({nights + 1} days, {nights} nights)\n"
        f"Total budget: {req.budget} {req.currency}"
    )
    response = client.messages.parse(
        model=MODEL,
        max_tokens=16000,
        system=SYSTEM,
        messages=[{"role": "user", "content": prompt}],
        output_format=DraftPlan,
    )
    if response.stop_reason != "end_turn" or response.parsed_output is None:
        raise PlanningError(f"Claude did not return a plan (stop_reason={response.stop_reason})")
    return response.parsed_output
