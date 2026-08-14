from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    database_url: str = "sqlite:///./courier.db"
    default_domestic_volumetric_divisor: float = 5000
    default_international_volumetric_divisor: float = 5000
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()
