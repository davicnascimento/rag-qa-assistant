from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    service_name: str = "Support Assistant"
    host: str = "0.0.0.0"
    port: int = 8000


settings = Settings()
