from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=("../.env", ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    openai_api_key: str
    openai_vector_store_id: str | None = None

    langsmith_api_key: str | None = None
    langsmith_project: str = "agentic-rag-masterclass"
    langsmith_tracing: bool = True

    supabase_url: str
    supabase_anon_key: str
    supabase_service_role_key: str

    frontend_origin: str = "http://localhost:5173"


settings = Settings()
