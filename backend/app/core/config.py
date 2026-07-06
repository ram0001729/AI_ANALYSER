from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    PROJECT_NAME: str = "AI Code Review Assistant"
    API_V1_STR: str = "/api/v1"
    
    # DB
    POSTGRES_SERVER: str = "localhost"
    POSTGRES_USER: str = "ai_reviewer"
    POSTGRES_PASSWORD: str = "ai_password"
    POSTGRES_DB: str = "ai_reviewer_db"
    
    @property
    def SQLALCHEMY_DATABASE_URI(self) -> str:
        # Use sqlite+aiosqlite for local development without Docker
        return "sqlite+aiosqlite:///./test.db"
    # JWT
    SECRET_KEY: str = "SUPER_SECRET_KEY_PLEASE_CHANGE_IN_PRODUCTION"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 8

    # Redis/Celery
    REDIS_URL: str = "redis://localhost:6379/0"

    class Config:
        case_sensitive = True

settings = Settings()
