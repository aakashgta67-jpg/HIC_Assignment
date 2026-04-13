from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    APP_NAME: str = "OpenStack VM Lifecycle API"
    APP_VERSION: str = "0.1.0"
    DATABASE_URL: str = "sqlite:///./vm_manager.db"
    DEBUG: bool = False

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


settings = Settings()
