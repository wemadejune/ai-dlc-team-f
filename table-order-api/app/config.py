from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_url: str = "postgresql+asyncpg://postgres:postgres@db:5432/tableorder"
    jwt_secret_key: str = "dev-secret-key-change-in-production"
    jwt_algorithm: str = "HS256"
    admin_token_expire_hours: int = 16
    upload_dir: str = "./uploads"
    cors_origins: str = "*"
    bcrypt_rounds: int = 12
    max_login_attempts: int = 5
    lockout_minutes: int = 15
    max_upload_size: int = 5 * 1024 * 1024  # 5MB

    class Config:
        env_file = ".env"


settings = Settings()
