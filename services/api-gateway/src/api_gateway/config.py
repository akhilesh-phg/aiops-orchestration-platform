"""Application configuration."""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    api_host: str = "0.0.0.0"
    api_port: int = 8000
    api_env: str = "development"
    api_debug: bool = False
    api_version: str = "v1"
    force_https: bool = False

    database_url: str = "postgresql+asyncpg://aiops:aiops_dev_password@localhost:5432/aiops"
    database_ssl_mode: str = "prefer"

    redis_url: str = "redis://localhost:6379/0"

    cors_origins: str = "http://localhost:3000"

    keycloak_url: str = "http://localhost:8080"
    keycloak_realm: str = "aiops"
    keycloak_client_id: str = "aiops-api"
    keycloak_login_client_id: str = "aiops-api"
    keycloak_login_client_secret: str | None = "aiops-api-dev-secret-change-in-production"
    keycloak_audience: str | None = None

    session_idle_timeout_seconds: int = 1800
    session_max_lifespan_seconds: int = 36000
    session_max_concurrent: int = 3

    opa_enabled: bool = True
    opa_url: str = "http://localhost:8181"

    vault_addr: str = "http://localhost:8200"
    vault_token: str | None = "dev-root-token"
    vault_transit_key: str = "tenant-key"

    slack_signing_secret: str | None = None
    slack_bot_token: str | None = None

    neo4j_enabled: bool = True
    neo4j_uri: str = "bolt://localhost:7687"
    neo4j_user: str = "neo4j"
    neo4j_password: str = "aiops_dev_password"

    mfa_enabled: bool = False
    mfa_dev_code: str = "123456"

    # Demo mode flags (default off — production unchanged)
    demo_mode: bool = False
    mock_connectors: bool = False
    mock_llm: bool = False
    execute_connector_steps: bool = False
    demo_fixtures_path: str = "infra/demo/fixtures"

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]

    @property
    def keycloak_issuer(self) -> str:
        return f"{self.keycloak_url}/realms/{self.keycloak_realm}"

    @property
    def keycloak_jwks_url(self) -> str:
        return f"{self.keycloak_issuer}/protocol/openid-connect/certs"


settings = Settings()
