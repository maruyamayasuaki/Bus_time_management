from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    DATABASE_URL: str = "sqlite:///./bus_timetable.db"
    CORS_ORIGINS: list[str] = ["http://localhost:5173", "http://localhost:3000"]
    RATE_LIMIT_ENABLED: bool = True
    GTFS_SOURCES: dict[str, str] = {
        "kyoto_city": "https://example.com/kyoto-city-bus-gtfs.zip",
        "kyoto_bus": "https://example.com/kyoto-bus-gtfs.zip",
        "keihan_kyoto": "https://example.com/keihan-kyoto-gtfs.zip",
    }

    class Config:
        env_file = ".env"


settings = Settings()
