from decimal import Decimal

from fastapi import APIRouter, HTTPException, status
from sqlalchemy.orm import Session

from .. import models, schemas
from ..deps import CurrentUser, DbSession


router = APIRouter(prefix="/bookings", tags=["bookings"])


def calculate_pricing(
    booking_in: schemas.BookingCreate,
) -> tuple[Decimal, Decimal, Decimal, Decimal]:
    distance_value = booking_in.distance_km if booking_in.distance_km is not None else 10.0
    distance_km = Decimal(str(distance_value))

    base_per_km = Decimal("150.00") if booking_in.service_type == models.ServiceType.PASSENGER_RIDE else Decimal("250.00")
    base_fare = distance_km * base_per_km

    weight_surcharge = Decimal("0.00")
    if (
        booking_in.service_type == models.ServiceType.CARGO
        and booking_in.estimated_weight_kg is not None
    ):
        weight_surcharge = Decimal(str(booking_in.estimated_weight_kg)) * Decimal("5.00")

    airport_fee = Decimal("0.00")
    if booking_in.trip_type in (
        models.TripType.AIRPORT_TO_CITY,
        models.TripType.CITY_TO_AIRPORT,
    ):
        airport_fee = Decimal("2000.00")

    total_amount = base_fare + weight_surcharge + airport_fee
    return distance_km, base_fare, weight_surcharge, total_amount


@router.post("/", response_model=schemas.BookingOut, status_code=status.HTTP_201_CREATED)
def create_booking(
    booking_in: schemas.BookingCreate,
    current_user: CurrentUser,
    db: DbSession,
):
    distance_km, base_fare, weight_surcharge, total_amount = calculate_pricing(booking_in)

    booking = models.Booking(
        user_id=current_user.id,
        service_type=booking_in.service_type,
        trip_type=booking_in.trip_type,
        pickup_location=booking_in.pickup_location,
        dropoff_location=booking_in.dropoff_location,
        scheduled_time=booking_in.scheduled_time,
        goods_type=booking_in.goods_type,
        cargo_description=booking_in.cargo_description,
        estimated_weight_kg=booking_in.estimated_weight_kg,
        volume_cbm=booking_in.volume_cbm,
        is_fragile=booking_in.is_fragile,
        distance_km=float(distance_km),
        estimated_duration_min=30.0,
        base_fare=base_fare,
        weight_surcharge=weight_surcharge,
        airport_fee=airport_fee,
        total_amount=total_amount,
    )
    db.add(booking)
    db.commit()
    db.refresh(booking)
    return booking


@router.get("/{booking_id}", response_model=schemas.BookingOut)
def get_booking(
    booking_id: int,
    current_user: CurrentUser,
    db: DbSession,
):
    booking = (
        db.query(models.Booking)
        .filter(models.Booking.id == booking_id, models.Booking.user_id == current_user.id)
        .first()
    )
    if not booking:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Booking not found",
        )
    return booking
