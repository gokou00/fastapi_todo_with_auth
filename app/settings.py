from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    database_url: str
    secret_key: str = "f5b6bc3f6bfb7f5840d7a0eb4622333b0b065fb5296baedead6831bd50e2264f"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30

    class Config:
        env_file = ".env"

settings = Settings()