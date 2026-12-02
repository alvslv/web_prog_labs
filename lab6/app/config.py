import os


class Settings:
    database_path: str = os.getenv("DATABASE_PATH", "lab6.db")
    secret_key: str = os.getenv("SECRET_KEY", "dev-secret-key-change-in-production")
    token_ttl: int = int(os.getenv("TOKEN_TTL", "3600"))  # токен живёт 1 час


settings = Settings()
