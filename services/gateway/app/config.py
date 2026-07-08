from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    redis_url: str
    auth_service_url: str

    model_config = SettingsConfigDict(
        env_file=(".env", "../../.env"),
        env_file_encoding='utf-8',
        extra="ignore"  
    )

settings = Settings()

# from pydantic_settings import BaseSettings

# class Settings(BaseSettings):
#     redis_url: str = "redis://redis:6379"
#     auth_service_url: str = "http://auth:8001"

#     class Config:
#         env_file = ".env"

# settings = Settings()