# Ekiti AirLift & Cargo Connect (EACC) Backend

Python backend for **Ekiti AirLift & Cargo Connect (EACC)** – a logistics and airport pickup platform connecting passengers, farmers, traders, and drivers around Ekiti Cargo Airport.

This service exposes REST APIs for:
- User registration and authentication
- Passenger and cargo bookings
- Pricing based on distance, weight, and airport logistics fee
- Future extensions: driver assignment, payments, admin reports

The mobile app frontend is implemented with React Native (Expo) and talks to this backend.

---

## Tech Stack

- **Language:** Python 3.11+
- **Framework:** FastAPI
- **ORM:** SQLAlchemy 2.x
- **Auth:** JWT access tokens, bcrypt password hashing
- **Database:**
  - Dev default: SQLite (`eacc.db`)
  - Production-ready: PostgreSQL 15+
- **Config:** Environment variables via `python-dotenv`
- **Server:** uvicorn (ASGI)

---

## Project Structure

From `/backend`:

- `app/main.py` – FastAPI application entrypoint
- `app/config.py` – settings (project name, `DATABASE_URL`, JWT config)
- `app/database.py` – SQLAlchemy engine and session
- `app/models.py` – database models:
  - `User`, `DriverProfile`, `Vehicle`, `Booking`
  - enums: `UserRole`, `ServiceType`, `TripType`, `VehicleType`, `BookingStatus`
- `app/schemas.py` – Pydantic models for request/response DTOs
- `app/security.py` – password hashing and JWT token creation
- `app/deps.py` – shared FastAPI dependencies (DB session, current user)
- `app/routers/auth.py` – auth routes (`/auth/register`, `/auth/token`)
- `app/routers/bookings.py` – booking routes (`/bookings`)
- `run_dev.py` – convenience script to run the dev server with reload
- `requirements.txt` – Python dependencies

---

## Core Domain Concepts

### Users and Roles

- `UserRole`:
  - `passenger`
  - `shipper` (farmers, cooperatives, traders)
  - `driver`
  - `admin`

### Services and Trips

- `ServiceType`:
  - `passenger_ride`
  - `cargo`
- `TripType`:
  - `airport_to_city`
  - `city_to_airport`

### Vehicles

- `VehicleType`:
  - `car`
  - `bus_van`
  - `pickup`
  - `medium_truck`
  - `heavy_lorry`

### Bookings

Each `Booking` includes:
- Customer (`user_id`)
- Assigned driver (`driver_id`, future)
- Vehicle (`vehicle_id`, future)
- Service type and trip type
- Locations: `pickup_location`, `dropoff_location`
- Schedule: `scheduled_time`
- Cargo details (for `ServiceType.CARGO`):
  - `goods_type`
  - `cargo_description`
  - `estimated_weight_kg`
  - `volume_cbm`
  - `is_fragile`
- Pricing fields:
  - `distance_km`
  - `estimated_duration_min`
  - `base_fare`
  - `weight_surcharge`
  - `airport_fee`
  - `total_amount`
- Status:
  - `requested`, `accepted`, `en_route`, `picked_up`, `delivered`, `completed`, `cancelled`

---

## Pricing Logic (Phase 1)

The backend pricing is aligned with the mobile app’s `PriceSummaryScreen`:

- **Base fare per km**
  - Passenger rides: `150` ₦/km
  - Cargo: `250` ₦/km
- **Weight surcharge**
  - Cargo only: `weight_kg * 5` ₦
- **Airport logistics fee**
  - `2000` ₦ if `trip_type` is to or from the airport (`airport_to_city` or `city_to_airport`)
- **Total**
  - `total_amount = base_fare + weight_surcharge + airport_fee`

The frontend sends `distance_km` and cargo weight; the backend recomputes and persists the pricing as the source of truth.

---

## Getting Started

### 1. Clone the repository

```bash
git clone git@github.com:Dprinces/eacc_backend.git
cd eacc_backend/backend
```

### 2. Create and activate a virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

---

## Configuration

Configuration is handled via environment variables (optionally using a `.env` file).

Key variables:

- `DATABASE_URL`
  - Default (if not set): `sqlite:///./eacc.db`
  - PostgreSQL example:
    - `postgresql+psycopg2://eacc_user:password@localhost:5432/eacc`
- `SECRET_KEY`
  - Secret used to sign JWT access tokens.
- `ACCESS_TOKEN_EXPIRE_MINUTES`
  - Token lifetime in minutes (default: `60`)
- `JWT_ALGORITHM`
  - Default: `HS256`

Example `.env`:

```env
DATABASE_URL=postgresql+psycopg2://eacc_user:your_password@localhost:5432/eacc
SECRET_KEY=your-long-random-secret
ACCESS_TOKEN_EXPIRE_MINUTES=60
JWT_ALGORITHM=HS256
```

---

## Running the Server (Dev)

From `/backend`:

```bash
source .venv/bin/activate  # if not already active
python run_dev.py
```

By default this starts FastAPI with uvicorn at:
- `http://localhost:8000`

Useful endpoints:
- Health check: `GET /health`
- Interactive API docs (Swagger UI): `GET /docs`
- ReDoc docs: `GET /redoc`

---

## API Overview (Phase 1)

### Auth

Base prefix: `/api/v1/auth`

- `POST /register`
  - Body: JSON user data
    - `phone` (string)
    - `email` (optional)
    - `role` (`passenger`, `shipper`, `driver`, `admin`)
    - `password`
  - Creates a new user with hashed password.

- `POST /token`
  - Body: form data (OAuth2)
    - `username` (phone or email)
    - `password`
  - Response:
    - `access_token` (JWT)
    - `token_type` (`bearer`)

The access token must be sent as:

```http
Authorization: Bearer <token>
```

### Bookings

Base prefix: `/api/v1/bookings`

- `POST /`
  - Auth: required (Bearer token)
  - Body: booking payload (service type, trip type, locations, distance, cargo details, vehicle type)
  - Uses pricing logic to compute fare and saves a `Booking`.
  - Response: full booking representation with pricing and status.

- `GET /{booking_id}`
  - Auth: required
  - Returns booking details for the authenticated user.

---

## Future Work

Planned features aligned with the product requirements:

- Phone-based OTP login instead of password
- Driver assignment and live driver job list
- Payment initialization (Paystack / Flutterwave) and webhook handling
- Admin and government dashboards:
  - Pricing rules per route/LGA
  - Reports: bookings, revenue, cargo volume, driver performance
- Real distance and duration from mapping APIs (Google Maps / Mapbox)

---

## License

TBD – choose an appropriate license before public release.

