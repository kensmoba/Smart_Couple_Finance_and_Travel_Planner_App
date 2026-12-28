"""
Pydantic schemas for Travel & Itinerary Planner endpoints.
"""

from datetime import date, datetime
from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, Field


class ItineraryItemBase(BaseModel):
    """Shared attributes for an itinerary stop or transport route."""

    name: str = Field(..., min_length=1, max_length=150, examples=["Tiket Pesawat CGK-DPS"])
    item_type: Literal["destination", "transport", "accommodation", "food"] = "destination"
    route_info: Optional[str] = Field(default=None, max_length=200, examples=["CGK -> DPS (Garuda)"])
    estimated_cost: float = Field(default=0.0, ge=0.0)
    actual_cost: float = Field(default=0.0, ge=0.0)
    scheduled_date: Optional[date] = None


class ItineraryItemCreate(ItineraryItemBase):
    """Payload for adding an itinerary item to a trip."""


class ItineraryItemUpdate(BaseModel):
    """Payload for updating an existing itinerary item."""

    name: Optional[str] = Field(default=None, min_length=1, max_length=150)
    item_type: Optional[Literal["destination", "transport", "accommodation", "food"]] = None
    route_info: Optional[str] = Field(default=None, max_length=200)
    estimated_cost: Optional[float] = Field(default=None, ge=0.0)
    actual_cost: Optional[float] = Field(default=None, ge=0.0)
    scheduled_date: Optional[date] = None


class ItineraryItemOut(ItineraryItemBase):
    """Serialized itinerary item returned by the API."""

    id: int
    trip_id: int

    model_config = ConfigDict(from_attributes=True)


class TripBase(BaseModel):
    """Shared attributes for a couple trip plan."""

    title: str = Field(..., min_length=1, max_length=150, examples=["Anniversary Bali Trip"])
    destination: str = Field(..., min_length=1, max_length=150, examples=["Ubud & Canggu, Bali"])
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    total_budget: float = Field(default=0.0, ge=0.0)
    notes: Optional[str] = Field(default=None, max_length=500)


class TripCreate(TripBase):
    """Payload for creating a new trip."""


class TripUpdate(BaseModel):
    """Payload for updating an existing trip."""

    title: Optional[str] = Field(default=None, min_length=1, max_length=150)
    destination: Optional[str] = Field(default=None, min_length=1, max_length=150)
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    total_budget: Optional[float] = Field(default=None, ge=0.0)
    notes: Optional[str] = Field(default=None, max_length=500)


class TripOut(TripBase):
    """Serialized trip including its itinerary items."""

    id: int
    created_at: datetime
    items: list[ItineraryItemOut] = []

    model_config = ConfigDict(from_attributes=True)


class TripBudgetSummary(BaseModel):
    """Computed budget comparison (estimated vs actual vs remaining) for a trip."""

    trip_id: int
    trip_title: str
    total_budget: float
    total_estimated_cost: float
    total_actual_cost: float
    remaining_budget: float
    is_over_budget: bool
