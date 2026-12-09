import os
from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class ServiceSettings(BaseSettings):
    """Configuración por entorno para cada microservicio EcoRAEE Cloud."""

    PROJECT_NAME: str = "EcoRAEE Cloud Microservices"
    SERVICE_NAME: str = "ecoraee-service"
    ENVIRONMENT: str = "development"
    LOG_LEVEL: str = "INFO"
    API_V1_STR: str = "/api/v1"
    HOST: str = "0.0.0.0"
    PORT: int = 8000

    DATABASE_URL: str = "sqlite:///./ecoraee_dev.db"
    SECRET_KEY: str = "dev-only-change-me-before-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 480

    AWS_REGION: str = "us-east-1"
    S3_BUCKET_NAME: str = ""
    STORAGE_MODE: str = "s3"
    LOCAL_STORAGE_DIR: str = "./local_evidences"
    SQS_QUEUE_URL: str = ""

    CORS_ORIGINS: str = "http://localhost:8080,http://127.0.0.1:8080,http://localhost:8000,http://127.0.0.1:8000"

    AUTH_SERVICE_URL: str = ""
    DEVICES_SERVICE_URL: str = ""
    EVIDENCES_SERVICE_URL: str = ""
    NETWORK_SERVICE_URL: str = ""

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
            if not self.cors_origins:
                raise ValueError("CORS_ORIGINS debe declarar orígenes permitidos")
        return self


def load_settings(default_service_name: str = "ecoraee-service", default_port: int = 8000) -> ServiceSettings:
    """Construye la configuración actual leyendo las variables de entorno vigentes."""
    return ServiceSettings(
        SERVICE_NAME=os.getenv("SERVICE_NAME", default_service_name),
        PORT=int(os.getenv("PORT", str(default_port))),
    )
