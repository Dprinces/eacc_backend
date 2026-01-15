from datetime import datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, EmailStr

from .models import (
    BookingStatus,
    ServiceType,
    TripType,
    UserRole,
    VehicleType,
)


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class TokenPayload(BaseModel):
    sub: str
    exp: int


class UserBase(BaseModel):
    phone: str
    email: Optional[EmailStr] = None
    role: UserRole = UserRole.PASSENGER


class UserCreate(UserBase):
    password: str


class UserOut(UserBase):
    id: int
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


class BookingBase(BaseModel):
    service_type: ServiceType
    trip_type: TripType
    pickup_location: str
    dropoff_location: str
    scheduled_time: Optional[datetime] = None
    distance_km: Optional[float] = None

    goods_type: Optional[str] = None
    cargo_description: Optional[str] = None
    estimated_weight_kg: Optional[float] = None
    volume_cbm: Optional[float] = None
    is_fragile: bool = False

    vehicle_type: Optional[VehicleType] = None


class BookingCreate(BookingBase):
    pass


class BookingOut(BookingBase):
    id: int
    status: BookingStatus
    distance_km: Optional[float] = None
    estimated_duration_min: Optional[float] = None
    base_fare: Optional[float] = None
    weight_surcharge: Optional[float] = None
    airport_fee: Optional[float] = None
    total_amount: Optional[float] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
