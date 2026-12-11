from pydantic import Field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    PROJECT_NAME: str = "EcoRAEE Cloud API"
    ENVIRONMENT: str = "development"
    API_V1_STR: str = "/api/v1"
    PORT: int = 8000
    HOST: str = "0.0.0.0"
    DATABASE_URL: str = "sqlite:///./ecoraee_dev.db"
    SECRET_KEY: str = Field(min_length=32)
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 480
    AWS_REGION: str = "us-east-1"
    S3_BUCKET_NAME: str = ""
    LOCAL_STORAGE_DIR: str = "./local_evidences"
    CORS_ORIGINS: str = "http://localhost:8000,http://127.0.0.1:8000"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore", case_sensitive=True)

    @property
    def cors_origins(self) -> list[str]:
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",") if origin.strip()]

    @model_validator(mode="after")
    def validate_production_settings(self):
        if self.ENVIRONMENT.lower() == "production":
            if len(self.SECRET_KEY) < 32 or self.SECRET_KEY.startswith("dev-only"):
                raise ValueError("SECRET_KEY debe ser aleatoria y tener al menos 32 caracteres")
            if not self.DATABASE_URL.startswith(("postgresql://", "postgres://")):
                raise ValueError("DATABASE_URL debe apuntar a PostgreSQL en producción")
            if not self.S3_BUCKET_NAME:
                raise ValueError("S3_BUCKET_NAME es obligatorio en producción")
            if not self.cors_origins:
                raise ValueError("CORS_ORIGINS debe declarar orígenes permitidos")
        return self


settings = Settings()
