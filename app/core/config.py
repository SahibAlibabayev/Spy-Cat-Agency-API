from pydantic_settings import BaseSettings
from pydantic import EmailStr
from typing import Optional
from functools import lru_cache

class Settings(BaseSettings):
    APP_NAME: str = "Spy-Cat-Agency"
    ENV: str = 'dev'
    SECRET_KEY: str
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60

    POSTGRES_HOST: str
    POSTGRES_PORT: int
    POSTGRES_DB: str
    POSTGRES_USER: str
    POSTGRES_PASSWORD: str
    DATABASE_URL: str

    SMTP_HOST: str = "localhost"
    SMTP_PORT: int = 1025
    SMTP_USER: Optional[str] = None
    SMTP_PASSWORD: Optional[str] = None
    SMTP_TLS: bool = False
    SMTP_FROM: EmailStr | str = "SCA <noreply@spycat.agency>"

    THECATAPI_BASE: str = "https://api.thecatapi.com/v1"
    THECATAPI_KEY: Optional[str] = None

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

@lru_cache()
def get_settings() -> Settings:
    return Settings()

settings = get_settings()





