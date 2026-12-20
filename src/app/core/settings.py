from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "FastAPI Application"
    app_version: str = "1.0.0"
    debug: bool = True
    google_api_key: str
    qdrant_url: str
    langfuse_secret_key: str
    langfuse_public_key: str
    langfuse_base_url: str

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
    )


settings = Settings()
