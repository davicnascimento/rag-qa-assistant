from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    service_name: str = "SIM Card Service"
    host: str = "0.0.0.0"
    port: int = 8001


settings = Settings()
