"""
Unit and API tests for the Travel & Itinerary Planner module.
"""


def test_trip_crud_and_budget_calculation(client):
    """Verify creating a trip, adding itinerary items, and calculating remaining budget."""
    trip_res = client.post(
        "/api/travel/trips",
        json={
            "title": "Roadtrip Yogyakarta",
            "destination": "Yogyakarta",
            "total_budget": 3000000,
        },
    )
    assert trip_res.status_code == 201
    trip_id = trip_res.json()["id"]

    item_res = client.post(
        f"/api/travel/trips/{trip_id}/items",
        json={
            "name": "Kereta Eksekutif",
            "item_type": "transport",
            "route_info": "GMR -> YK",
            "estimated_cost": 1000000,
            "actual_cost": 950000,
        },
    )
    assert item_res.status_code == 201

    budget_res = client.get(f"/api/travel/trips/{trip_id}/budget")
    assert budget_res.status_code == 200
    budget = budget_res.json()
    assert budget["total_estimated_cost"] == 1000000.0
    assert budget["total_actual_cost"] == 950000.0
    assert budget["remaining_budget"] == 2050000.0
    assert budget["is_over_budget"] is False
