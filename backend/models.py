from typing import Optional
from pydantic import BaseModel, Field


# =====================================================================
# EVENT MODELS
# =====================================================================

class EventBase(BaseModel):
    title: str = Field(..., min_length=2, max_length=120)
    description: Optional[str] = Field(default="", max_length=500)
    category: str
    emoji: Optional[str] = "📍"
    latitude: float = Field(..., ge=-90.0, le=90.0)
    longitude: float = Field(..., ge=-180.0, le=180.0)
    location_name: str = Field(..., min_length=2, max_length=150)
    starts_at: str  # ISO format string YYYY-MM-DDTHH:MM:SS
    ends_at: str    # ISO format string YYYY-MM-DDTHH:MM:SS
    creator_name: Optional[str] = Field(default=None, max_length=80)
    tags: Optional[str] = Field(default="", max_length=200)


class EventCreate(EventBase):
    pass


class EventUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=2, max_length=120)
    description: Optional[str] = Field(default=None, max_length=500)
    category: Optional[str] = None
    emoji: Optional[str] = None
    latitude: Optional[float] = Field(default=None, ge=-90.0, le=90.0)
    longitude: Optional[float] = Field(default=None, ge=-180.0, le=180.0)
    location_name: Optional[str] = Field(default=None, min_length=2, max_length=150)
    starts_at: Optional[str] = None
    ends_at: Optional[str] = None
    tags: Optional[str] = Field(default=None, max_length=200)


class EventResponse(EventBase):
    id: str
    creator_id: Optional[str] = None
    attendees: int = 1
    created_at: str
    distance_km: Optional[float] = None
    status: Optional[str] = "upcoming"  # "ongoing", "starting_soon", "later_today", "ended"
    time_badge: Optional[str] = ""
    is_user_going: Optional[bool] = False
    is_owner: Optional[bool] = False
    # Trust & anti-fake verification fields
    is_demo: Optional[bool] = False
    is_hidden: Optional[bool] = False
    creator_verified: Optional[bool] = False
    checkin_count: int = 0
    report_count: int = 0
    user_checked_in: Optional[bool] = False
    user_reported: Optional[bool] = False
    trust_status: Optional[str] = "community"  # demo | verified_live | verified_host | flagged | hidden | community
    trust_label: Optional[str] = "Community"


class CheckinRequest(BaseModel):
    latitude: float = Field(..., ge=-90.0, le=90.0)
    longitude: float = Field(..., ge=-180.0, le=180.0)


class CheckinResponse(BaseModel):
    event_id: str
    checkin_count: int
    distance_m: int
    trust_status: str
    trust_label: str
    message: str


class ReportRequest(BaseModel):
    reason: str = Field(..., min_length=3, max_length=40)
    details: Optional[str] = Field(default="", max_length=300)


class ReportResponse(BaseModel):
    event_id: str
    report_count: int
    is_hidden: bool
    trust_status: str
    trust_label: str
    message: str


class SeedRequest(BaseModel):
    latitude: float = Field(..., ge=-90.0, le=90.0)
    longitude: float = Field(..., ge=-180.0, le=180.0)
    count: Optional[int] = 8


class RSVPResponse(BaseModel):
    event_id: str
    attendees: int
    is_user_going: bool
    message: str


# =====================================================================
# AUTHENTICATION & USER MODELS
# =====================================================================

class UserRegister(BaseModel):
    email: str = Field(..., min_length=5, max_length=254)
    display_name: str = Field(..., min_length=2, max_length=60)
    password: str = Field(..., min_length=10, max_length=128)


class UserLogin(BaseModel):
    email: str = Field(..., min_length=5, max_length=254)
    password: str = Field(..., min_length=1, max_length=128)


class ChangePasswordRequest(BaseModel):
    current_password: str = Field(..., min_length=1, max_length=128)
    new_password: str = Field(..., min_length=10, max_length=128)


class UserPublic(BaseModel):
    id: str
    email: str
    display_name: str
    role: str
    is_verified: bool = False
    created_at: str
    last_login_at: Optional[str] = None


class AuthResponse(BaseModel):
    user: UserPublic
    csrf_token: str
    token: Optional[str] = None  # Returned only when requested for API/Bearer clients
    expires_at: str
    message: str


class SessionInfo(BaseModel):
    id: str
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None
    created_at: str
    last_seen_at: str
    expires_at: str
    is_current: bool = False
