import os
from datetime import timedelta

from dotenv import load_dotenv


load_dotenv()


class Settings:
    project_name: str = "Ekiti AirLift & Cargo Connect API"
    api_v1_prefix: str = "/api/v1"

    database_url: str = os.getenv(
        "DATABASE_URL",
        "sqlite:///./eacc.db",
    )

    access_token_expire_minutes: int = int(
        os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60")
    )
    secret_key: str = os.getenv("SECRET_KEY", "change-me")
    algorithm: str = os.getenv("JWT_ALGORITHM", "HS256")

    @property
    def access_token_expires(self) -> timedelta:
        return timedelta(minutes=self.access_token_expire_minutes)


settings = Settings()
