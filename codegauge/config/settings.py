from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # Database
    database_url: str = "postgresql://codelens:codelens@localhost:5432/codelens"

    # Application
    analyzer_version: str = "1.0.0"
    max_code_length: int = 50_000
    log_level: str = "INFO"

    # Server
    host: str = "0.0.0.0"
    port: int = 8000
    debug: bool = False

    # AI Integration
    gemini_api_key: str | None = None


# Module-level singleton — imported everywhere
settings = Settings()
