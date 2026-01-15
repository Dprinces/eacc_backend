from datetime import datetime
from enum import Enum

from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Enum as SqlEnum,
    Float,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Text,
)
from sqlalchemy.orm import relationship, Mapped, mapped_column

from .database import Base


class UserRole(str, Enum):
    PASSENGER = "passenger"
    SHIPPER = "shipper"
    DRIVER = "driver"
    ADMIN = "admin"


class ServiceType(str, Enum):
    PASSENGER_RIDE = "passenger_ride"
    CARGO = "cargo"


class TripType(str, Enum):
    AIRPORT_TO_CITY = "airport_to_city"
    CITY_TO_AIRPORT = "city_to_airport"


class VehicleType(str, Enum):
    CAR = "car"
    BUS_VAN = "bus_van"
    PICKUP = "pickup"
    MEDIUM_TRUCK = "medium_truck"
    HEAVY_LORRY = "heavy_lorry"


class BookingStatus(str, Enum):
    REQUESTED = "requested"
    ACCEPTED = "accepted"
    EN_ROUTE = "en_route"
    PICKED_UP = "picked_up"
    DELIVERED = "delivered"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    phone: Mapped[str] = mapped_column(String(32), unique=True, index=True)
    email: Mapped[str | None] = mapped_column(String(255), unique=True, index=True)
    hashed_password: Mapped[str] = mapped_column(String(255))
    role: Mapped[UserRole] = mapped_column(SqlEnum(UserRole), default=UserRole.PASSENGER)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, nullable=False
    )

    driver_profile: Mapped["DriverProfile"] = relationship(
        "DriverProfile", back_populates="user", uselist=False
    )
    bookings: Mapped[list["Booking"]] = relationship(
        "Booking", back_populates="user", foreign_keys="Booking.user_id"
    )
    driver_bookings: Mapped[list["Booking"]] = relationship(
        "Booking", back_populates="driver", foreign_keys="Booking.driver_id"
    )


class DriverProfile(Base):
    __tablename__ = "driver_profiles"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True
    )
    full_name: Mapped[str] = mapped_column(String(255))
    is_verified: Mapped[bool] = mapped_column(Boolean, default=False)
    license_number: Mapped[str | None] = mapped_column(String(64))

    user: Mapped[User] = relationship("User", back_populates="driver_profile")
    vehicles: Mapped[list["Vehicle"]] = relationship(
        "Vehicle", back_populates="driver_profile"
    )


class Vehicle(Base):
    __tablename__ = "vehicles"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    driver_profile_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("driver_profiles.id", ondelete="CASCADE")
    )
    plate_number: Mapped[str] = mapped_column(String(32), unique=True, index=True)
    vehicle_type: Mapped[VehicleType] = mapped_column(SqlEnum(VehicleType))
    capacity_weight_kg: Mapped[float | None] = mapped_column(Float)
    capacity_volume_cbm: Mapped[float | None] = mapped_column(Float)

    driver_profile: Mapped[DriverProfile] = relationship(
        "DriverProfile", back_populates="vehicles"
    )
    bookings: Mapped[list["Booking"]] = relationship(
        "Booking", back_populates="vehicle"
    )


class Booking(Base):
    __tablename__ = "bookings"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"))
    driver_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("users.id"), nullable=True
    )
    vehicle_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("vehicles.id"), nullable=True
    )

    service_type: Mapped[ServiceType] = mapped_column(SqlEnum(ServiceType))
    trip_type: Mapped[TripType] = mapped_column(SqlEnum(TripType))

    pickup_location: Mapped[str] = mapped_column(String(255))
    dropoff_location: Mapped[str] = mapped_column(String(255))
    scheduled_time: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    goods_type: Mapped[str | None] = mapped_column(String(255))
    cargo_description: Mapped[str | None] = mapped_column(Text)
    estimated_weight_kg: Mapped[float | None] = mapped_column(Float)
    volume_cbm: Mapped[float | None] = mapped_column(Float)
    is_fragile: Mapped[bool] = mapped_column(Boolean, default=False)

    distance_km: Mapped[float | None] = mapped_column(Float)
    estimated_duration_min: Mapped[float | None] = mapped_column(Float)
    base_fare: Mapped[Numeric | None] = mapped_column(Numeric(10, 2))
    weight_surcharge: Mapped[Numeric | None] = mapped_column(Numeric(10, 2))
    airport_fee: Mapped[Numeric | None] = mapped_column(Numeric(10, 2))
    total_amount: Mapped[Numeric | None] = mapped_column(Numeric(10, 2))

    status: Mapped[BookingStatus] = mapped_column(
        SqlEnum(BookingStatus), default=BookingStatus.REQUESTED
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        nullable=False,
    )

    user: Mapped[User] = relationship(
        "User", back_populates="bookings", foreign_keys=[user_id]
    )
    driver: Mapped[User | None] = relationship(
        "User", back_populates="driver_bookings", foreign_keys=[driver_id]
    )
    vehicle: Mapped[Vehicle | None] = relationship(
        "Vehicle", back_populates="bookings"
    )
