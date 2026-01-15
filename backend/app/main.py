from fastapi import FastAPI

from .config import settings
from .database import Base, engine
from .routers import auth, bookings


Base.metadata.create_all(bind=engine)

app = FastAPI(title=settings.project_name)


@app.get("/health")
def health_check():
    return {"status": "ok"}


app.include_router(auth.router, prefix=settings.api_v1_prefix)
app.include_router(bookings.router, prefix=settings.api_v1_prefix)

