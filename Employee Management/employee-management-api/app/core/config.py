from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Employee Management API"
    api_v1_prefix: str = "/api/v1"

    mongo_uri: str = "mongodb://localhost:27017"
    mongo_db_name: str = "ems_db"

    jwt_secret_key: str = "change-me-in-env"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 1440

    admin_email: str | None = None
    admin_password: str | None = None
    admin_name: str = "System Admin"
    admin_department: str = "Administration"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
