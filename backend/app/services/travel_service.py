"""
Travel & Itinerary service module.

Provides CRUD operations for trips and itinerary items, plus
estimated vs. actual cost and remaining budget calculations.
"""

from typing import Optional

from sqlalchemy.orm import Session

from backend.app.models.trip import ItineraryItem, Trip
from backend.app.schemas.travel import (
    ItineraryItemCreate,
    ItineraryItemUpdate,
    TripBudgetSummary,
    TripCreate,
    TripUpdate,
)


def create_trip(db: Session, payload: TripCreate) -> Trip:
    """Create a new couple trip plan."""
    trip = Trip(**payload.model_dump())
    db.add(trip)
    db.commit()
    db.refresh(trip)
    return trip


def list_trips(db: Session) -> list[Trip]:
    """Return all trips ordered by creation date descending."""
    return db.query(Trip).order_by(Trip.id.desc()).all()


def get_trip(db: Session, trip_id: int) -> Optional[Trip]:
    """Fetch a single trip by ID."""
    return db.query(Trip).filter(Trip.id == trip_id).first()


def update_trip(db: Session, trip_id: int, payload: TripUpdate) -> Optional[Trip]:
    """Update trip fields partially and return the updated record."""
    trip = get_trip(db, trip_id)
    if not trip:
        return None
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(trip, field, value)
    db.commit()
    db.refresh(trip)
    return trip


def delete_trip(db: Session, trip_id: int) -> bool:
    """Delete a trip and its cascade-deleted itinerary items."""
    trip = get_trip(db, trip_id)
    if not trip:
        return False
    db.delete(trip)
    db.commit()
    return True


def add_itinerary_item(
    db: Session, trip_id: int, payload: ItineraryItemCreate
) -> Optional[ItineraryItem]:
    """Attach a new destination/transport/cost item to a trip."""
    trip = get_trip(db, trip_id)
    if not trip:
        return None
    item = ItineraryItem(trip_id=trip_id, **payload.model_dump())
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


def update_itinerary_item(
    db: Session, item_id: int, payload: ItineraryItemUpdate
) -> Optional[ItineraryItem]:
    """Update an itinerary item (e.g., recording actual_cost)."""
    item = db.query(ItineraryItem).filter(ItineraryItem.id == item_id).first()
    if not item:
        return None
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(item, field, value)
    db.commit()
    db.refresh(item)
    return item


def delete_itinerary_item(db: Session, item_id: int) -> bool:
    """Delete an itinerary item by ID."""
    item = db.query(ItineraryItem).filter(ItineraryItem.id == item_id).first()
    if not item:
        return False
    db.delete(item)
    db.commit()
    return True


def calculate_trip_budget(db: Session, trip_id: int) -> Optional[TripBudgetSummary]:
    """Compute estimated vs. actual spending and remaining budget for a trip."""
    trip = get_trip(db, trip_id)
    if not trip:
        return None

    total_estimated = round(sum(item.estimated_cost for item in trip.items), 2)
    total_actual = round(sum(item.actual_cost for item in trip.items), 2)
    remaining = round(trip.total_budget - total_actual, 2)

    return TripBudgetSummary(
        trip_id=trip.id,
        trip_title=trip.title,
        total_budget=trip.total_budget,
        total_estimated_cost=total_estimated,
        total_actual_cost=total_actual,
        remaining_budget=remaining,
        is_over_budget=remaining < 0,
    )
