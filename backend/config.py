from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    PROJECT_NAME: str = "To-Do List API"
    AUTH0_DOMAIN: str = "your-domain.auth0.com"
    AUTH0_API_AUDIENCE: str = "https://todo-api.example.com"
    AUTH0_ALGORITHMS: list[str] = ["RS256"]
    DATABASE_URL: str = "sqlite:///./todo.db"

    class Config:
        env_file = ".env"
        extra = "ignore"

settings = Settings()
