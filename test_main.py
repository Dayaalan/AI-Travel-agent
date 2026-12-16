from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient
from google.genai import errors
from pydantic import ValidationError

import ai
import main
from ai import Item, Plan

client = TestClient(main.app)

TRIP = {"start": "Chennai", "destination": "Goa", "days": 2, "budget": 20000}


def make_plan(*costs):
    """A one-day plan with one item per cost."""
    items = [{"category": "food", "description": "Meal", "cost": c} for c in costs]
    days = [{"day": 1, "title": "Day 1", "items": items}]
    return Plan(days=days, notes="", top_places=[], stays=[])


def fake_generator(monkeypatch, *plans):
    """Replace the Gemini call: return the plans in order and record each call."""
    calls = []
    replies = iter(plans)

    def fake(*args, **kwargs):
        calls.append((args, kwargs))
        return next(replies)

    monkeypatch.setattr(main, "generate_plan", fake)
    return calls


def test_totals_are_calculated_from_items(monkeypatch):
    plan = Plan(
        days=[
            {"day": 1, "title": "Arrive", "items": [
                {"category": "travel", "description": "Train", "cost": 3400},
                {"category": "stay", "description": "Hostel", "cost": 1200},
            ]},
            {"day": 2, "title": "Explore", "items": [
                {"category": "travel", "description": "Scooter", "cost": 450},
                {"category": "food", "description": "Meals", "cost": 1100},
            ]},
        ],
        notes="Book early.",
        top_places=[{"name": "Chapora Fort", "description": "Sea views."}],
        stays=[{"name": "Sea Hostel", "area": "Anjuna",
                "price_per_night": 600, "description": "Dorm beds."}],
    )
    calls = fake_generator(monkeypatch, plan)
    body = client.post("/plan", json=TRIP).json()
    assert body["total"] == 6150
    assert body["remaining"] == 13850
    assert body["within_budget"] is True
    assert body["category_totals"] == {"travel": 3850, "stay": 1200, "food": 1100}
    assert [day["total"] for day in body["days"]] == [4600, 1550]
    assert body["notes"] == "Book early."
    assert body["top_places"][0]["name"] == "Chapora Fort"
    assert body["stays"][0]["price_per_night"] == 600
    assert len(calls) == 1


def test_total_equal_to_budget_is_within_budget(monkeypatch):
    calls = fake_generator(monkeypatch, make_plan(15000, 5000))
    body = client.post("/plan", json=TRIP).json()
    assert body["within_budget"] is True
    assert body["remaining"] == 0
    assert len(calls) == 1


def test_retries_once_when_over_budget(monkeypatch):
    calls = fake_generator(monkeypatch, make_plan(25000), make_plan(18000))
    body = client.post("/plan", json=TRIP).json()
    assert body["within_budget"] is True
    assert body["total"] == 18000
    assert len(calls) == 2
    assert calls[1][1] == {"over_total": 25000}


def test_reports_over_budget_after_one_retry(monkeypatch):
    calls = fake_generator(monkeypatch, make_plan(24000), make_plan(26000))
    response = client.post("/plan", json=TRIP)
    body = response.json()
    assert response.status_code == 200
    assert body["within_budget"] is False
    assert body["total"] == 24000  # the cheaper of the two attempts
    assert body["remaining"] == -4000
    assert "Over budget by 4000 INR" in body["message"]
    assert len(calls) == 2


@pytest.mark.parametrize("extra, expected", [({}, 1), ({"travellers": 3}, 3)])
def test_travellers_reach_the_generator(monkeypatch, extra, expected):
    calls = fake_generator(monkeypatch, make_plan(100))
    client.post("/plan", json={**TRIP, **extra})
    assert calls[0][0] == ("Chennai", "Goa", 2, 20000, expected)


def test_negative_cost_is_rejected():
    with pytest.raises(ValidationError):
        Item(category="food", description="Refund", cost=-500)


def test_plan_rejects_zero_budget():
    response = client.post(
        "/plan",
        json={"start": "Chennai", "destination": "Goa", "days": 3, "budget": 0},
    )
    assert response.status_code == 422


def test_plan_rejects_zero_travellers():
    response = client.post("/plan", json={**TRIP, "travellers": 0})
    assert response.status_code == 422


def fake_gemini(monkeypatch, busy_models):
    """Replace the Gemini client: listed models raise 503. Returns the models tried."""
    tried = []

    def generate_content(model, **request):
        tried.append(model)
        if model in busy_models:
            raise errors.ServerError(503, {"error": {"status": "UNAVAILABLE"}})
        return SimpleNamespace(text=make_plan(100).model_dump_json())

    models = SimpleNamespace(generate_content=generate_content)
    monkeypatch.setattr(ai.genai, "Client", lambda: SimpleNamespace(models=models))
    return tried


def test_backup_model_is_used_when_main_model_is_busy(monkeypatch):
    tried = fake_gemini(monkeypatch, busy_models=["gemini-3.8-flash"])
    response = client.post("/plan", json=TRIP)
    assert response.status_code == 200
    assert tried == ["gemini-3.8-flash", "gemini-3.1-flash-lite"]


def test_clear_message_when_both_models_are_busy(monkeypatch):
    fake_gemini(monkeypatch, busy_models=["gemini-3.8-flash", "gemini-3.1-flash-lite"])
    response = client.post("/plan", json=TRIP)
    assert response.status_code == 503
    assert "busy" in response.json()["detail"]
