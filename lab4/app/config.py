import os


class Settings:
    """Настройки читаются из переменных окружения, есть значения по умолчанию."""
    database_path: str = os.getenv("DATABASE_PATH", "lab4.db")
    host: str = os.getenv("HOST", "0.0.0.0")
    port: int = int(os.getenv("PORT", "8000"))


settings = Settings()
