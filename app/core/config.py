from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    database_url: str = "postgresql+psycopg://postgres:postgres@localhost:5433/pefyteste"
    test_database_url: str = "postgresql+psycopg://postgres:postgres@localhost:5434/pefyteste_test"

    model_config = SettingsConfigDict(env_file=".env", case_sensitive=False)


settings = Settings()
