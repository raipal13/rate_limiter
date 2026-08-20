from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    database_url: str
    api_key_prefix: str = "sk"
    redis_host: str = "redis"
    redis_port: int = 6379

    model_config = SettingsConfigDict(
        env_file=(".env", "../../.env"),
        extra="ignore"
    )

settings = Settings()