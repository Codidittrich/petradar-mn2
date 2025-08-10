from pydantic_settings import BaseSettings
from pydantic import Field

class Settings(BaseSettings):
    USER_AGENT: str = Field(default="PetRadarMN/1.0 (contact: you@example.com)")
    DEFAULT_CITY: str = Field(default="Owatonna, Minnesota")
    GEOCODER_EMAIL: str | None = None
    REFRESH_TOKEN: str | None = None
    class Config:
        env_file = ".env"
settings = Settings()
