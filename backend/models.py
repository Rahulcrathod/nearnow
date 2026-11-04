from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime

class EventBase(BaseModel):
    title: str = Field(..., min_length=2, max_length=120)
    description: Optional[str] = Field(default="", max_length=500)
    category: str
    emoji: Optional[str] = "📍"
    latitude: float
    longitude: float
    location_name: str = Field(..., min_length=2, max_length=150)
    starts_at: str  # ISO format string YYYY-MM-DDTHH:MM:SS
    ends_at: str    # ISO format string YYYY-MM-DDTHH:MM:SS
    creator_name: Optional[str] = "Local Neighbor"
    tags: Optional[str] = ""

class EventCreate(EventBase):
    pass

class EventResponse(EventBase):
    id: str
    attendees: int = 1
    created_at: str
    distance_km: Optional[float] = None
    status: Optional[str] = "upcoming"  # "ongoing", "starting_soon", "later_today", "ended"
    time_badge: Optional[str] = ""
    is_user_going: Optional[bool] = False

class SeedRequest(BaseModel):
    latitude: float
    longitude: float
    count: Optional[int] = 8

class RSVPResponse(BaseModel):
    event_id: str
    attendees: int
    message: str
