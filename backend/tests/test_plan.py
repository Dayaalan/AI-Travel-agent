from datetime import date

import pytest
from fastapi.testclient import TestClient

import ai
import main
from models import DraftPlan, PlanDay, PlanItem

client = TestClient(main.app)

REQUEST = {
    "start": "Chennai",
    "destination": "Goa",
    "start_date": "2027-01-10",
    "end_date": "2027-01-11",
    "budget": 300,
}


def draft(costs_per_day):
    return DraftPlan(
        days=[
            PlanDay(
                day=n + 1,
                date=date(2027, 1, 10 + n),
                items=[PlanItem(time="09:00", title=f"item {c}", category="other", cost=c) for c in costs],
            )
            for n, costs in enumerate(costs_per_day)
        ],
        notes="test",
    )


@pytest.fixture
def fake_claude(monkeypatch):
    calls = []

    def set_result(result):
        def fake(req):
            calls.append(req)
            if isinstance(result, Exception):
                raise result
            return result

        monkeypatch.setattr(ai, "generate_plan", fake)
        return calls

    return set_result


def test_plan_computes_totals(fake_claude):
    calls = fake_claude(draft([[100, 20.5], [50, 9.5]]))
    r = client.post("/plan", json=REQUEST)
    assert r.status_code == 200
    body = r.json()
    assert [d["day_total"] for d in body["days"]] == [120.5, 59.5]
    assert body["total_cost"] == 180
    assert body["within_budget"] is True
    assert body["currency"] == "USD"
    assert calls[0].destination == "Goa"


def test_plan_flags_over_budget(fake_claude):
    fake_claude(draft([[250], [100]]))
    body = client.post("/plan", json=REQUEST).json()
    assert body["total_cost"] == 350
    assert body["within_budget"] is False


def test_claude_failure_returns_502(fake_claude):
    fake_claude(ai.PlanningError("refusal"))
    r = client.post("/plan", json=REQUEST)
    assert r.status_code == 502


@pytest.mark.parametrize(
    "change",
    [
        {"end_date": "2027-01-09"},
        {"budget": 0},
        {"destination": ""},
    ],
)
def test_invalid_request_rejected(fake_claude, change):
    calls = fake_claude(draft([]))
    r = client.post("/plan", json={**REQUEST, **change})
    assert r.status_code == 422
    assert calls == []
