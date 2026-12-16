from typing import Literal

from dotenv import load_dotenv
from google import genai
from google.genai import errors
from pydantic import BaseModel, Field

load_dotenv()

MODEL = "gemini-3.8-flash"
BACKUP_MODEL = "gemini-3.1-flash-lite"  # used when MODEL is unavailable


class Item(BaseModel):
    category: Literal["travel", "stay", "food", "activities", "other"]
    description: str
    cost: int = Field(ge=0)  # INR, for all travellers together


class Day(BaseModel):
    day: int
    title: str
    items: list[Item]


class Place(BaseModel):
    name: str
    description: str


class Stay(BaseModel):
    name: str
    area: str
    price_per_night: int = Field(ge=0)  # INR per room or bed
    description: str


class Plan(BaseModel):
    days: list[Day] = Field(min_length=1)
    notes: str
    top_places: list[Place]
    stays: list[Stay]


def generate_plan(
    start: str,
    destination: str,
    days: int,
    budget: int,
    travellers: int,
    over_total: int | None = None,
) -> Plan:
    prompt = (
        f"Plan a {days}-day trip from {start} to {destination} "
        f"for {travellers} traveller(s) with a total budget of {budget} INR.\n"
        "Include travel both ways, stay, food and activities for each day. "
        "List every expense as its own item, with a realistic cost in INR "
        "for all travellers together. "
        "Do not add items for totals or spare money, and do not write totals anywhere: "
        "the app calculates them. "
        f"The item costs must add up to no more than {budget} INR. "
        "If the budget is too low for this trip, keep the costs realistic "
        "and use the notes to say what to change.\n"
        f"Also list 4 to 6 top tourist places in or near {destination}, "
        "using each place's common English name, "
        "and 2 to 3 places to stay that match the stay costs in the plan, "
        "each with its area and price per night in INR. "
        "Write all text as plain text without Markdown."
    )
    if over_total is not None:
        prompt += (
            f"\nA previous plan cost {over_total} INR, which is over budget. "
            "Choose cheaper options."
        )
    client = genai.Client()  # reads GEMINI_API_KEY from the environment
    request = {
        "contents": prompt,
        "config": {
            "response_mime_type": "application/json",
            "response_json_schema": Plan.model_json_schema(),
        },
    }
    try:
        response = client.models.generate_content(model=MODEL, **request)
    except errors.ServerError:
        response = client.models.generate_content(model=BACKUP_MODEL, **request)
    return Plan.model_validate_json(response.text)
