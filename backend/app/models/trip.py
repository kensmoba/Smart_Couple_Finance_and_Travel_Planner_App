"""
Trip and ItineraryItem ORM models for travel and budget planning.
"""

from datetime import date, datetime, timezone

from sqlalchemy import Column, Date, DateTime, Float, ForeignKey, Integer, String
from sqlalchemy.orm import relationship

from backend.app.database import Base


class Trip(Base):
    """Represents a planned couple trip with an overall target budget."""

    __tablename__ = "trips"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(150), nullable=False)
    destination = Column(String(150), nullable=False)
    start_date = Column(Date, nullable=True)
    end_date = Column(Date, nullable=True)
    total_budget = Column(Float, nullable=False, default=0.0)
    notes = Column(String(500), nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)

    items = relationship(
        "ItineraryItem",
        back_populates="trip",
        cascade="all, delete-orphan",
    )


class ItineraryItem(Base):
    """Represents a destination stop, transport route, or activity within a Trip."""

    __tablename__ = "itinerary_items"

    id = Column(Integer, primary_key=True, index=True)
    trip_id = Column(Integer, ForeignKey("trips.id", ondelete="CASCADE"), nullable=False, index=True)
    name = Column(String(150), nullable=False)
    item_type = Column(String(50), nullable=False, default="destination")  # destination, transport, accommodation, food
    route_info = Column(String(200), nullable=True)
    estimated_cost = Column(Float, nullable=False, default=0.0)
    actual_cost = Column(Float, nullable=False, default=0.0)
    scheduled_date = Column(Date, nullable=True)
    # TODO: Add booking_reference and status ("planned" | "booked" | "completed") fields

    trip = relationship("Trip", back_populates="items")
