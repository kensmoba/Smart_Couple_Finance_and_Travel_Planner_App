"""
Travel & Itinerary Planner API routes.

Endpoints for CRUD operations on couple trips, itinerary items/routes,
and trip budget vs. actual cost summaries.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.app.database import get_db
from backend.app.schemas.travel import (
    ItineraryItemCreate,
    ItineraryItemOut,
    ItineraryItemUpdate,
    TripBudgetSummary,
    TripCreate,
    TripOut,
    TripUpdate,
)
from backend.app.services import travel_service

router = APIRouter(prefix="/api/travel", tags=["Travel & Itinerary"])


@router.post("/trips", response_model=TripOut, status_code=status.HTTP_201_CREATED)
def create_trip(payload: TripCreate, db: Session = Depends(get_db)):
    """Create a new trip plan."""
    return travel_service.create_trip(db, payload)


@router.get("/trips", response_model=list[TripOut])
def list_trips(db: Session = Depends(get_db)):
    """List all planned trips with their itinerary items."""
    return travel_service.list_trips(db)


@router.get("/trips/{trip_id}", response_model=TripOut)
def get_trip(trip_id: int, db: Session = Depends(get_db)):
    """Retrieve a single trip by ID."""
    trip = travel_service.get_trip(db, trip_id)
    if not trip:
        raise HTTPException(status_code=404, detail="Trip tidak ditemukan.")
    return trip


@router.put("/trips/{trip_id}", response_model=TripOut)
def update_trip(trip_id: int, payload: TripUpdate, db: Session = Depends(get_db)):
    """Update trip details."""
    trip = travel_service.update_trip(db, trip_id, payload)
    if not trip:
        raise HTTPException(status_code=404, detail="Trip tidak ditemukan.")
    return trip


@router.delete("/trips/{trip_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_trip(trip_id: int, db: Session = Depends(get_db)):
    """Delete a trip and all of its itinerary items."""
    if not travel_service.delete_trip(db, trip_id):
        raise HTTPException(status_code=404, detail="Trip tidak ditemukan.")


@router.post(
    "/trips/{trip_id}/items",
    response_model=ItineraryItemOut,
    status_code=status.HTTP_201_CREATED,
)
def add_itinerary_item(
    trip_id: int, payload: ItineraryItemCreate, db: Session = Depends(get_db)
):
    """Add a destination, transport route, or activity to a trip."""
    item = travel_service.add_itinerary_item(db, trip_id, payload)
    if not item:
        raise HTTPException(status_code=404, detail="Trip tidak ditemukan.")
    return item


@router.put("/items/{item_id}", response_model=ItineraryItemOut)
def update_itinerary_item(
    item_id: int, payload: ItineraryItemUpdate, db: Session = Depends(get_db)
):
    """Update an itinerary item (e.g., updating actual_cost)."""
    item = travel_service.update_itinerary_item(db, item_id, payload)
    if not item:
        raise HTTPException(status_code=404, detail="Item itinerary tidak ditemukan.")
    return item


@router.delete("/items/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_itinerary_item(item_id: int, db: Session = Depends(get_db)):
    """Delete an itinerary item."""
    if not travel_service.delete_itinerary_item(db, item_id):
        raise HTTPException(status_code=404, detail="Item itinerary tidak ditemukan.")


@router.get("/trips/{trip_id}/budget", response_model=TripBudgetSummary)
def get_trip_budget(trip_id: int, db: Session = Depends(get_db)):
    """Calculate estimated vs. actual spending and remaining trip budget."""
    summary = travel_service.calculate_trip_budget(db, trip_id)
    if not summary:
        raise HTTPException(status_code=404, detail="Trip tidak ditemukan.")
    return summary
