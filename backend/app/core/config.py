from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file='.env', extra='ignore')

    app_name: str = 'dm-plrj-ops'
    secret_key: str = 'change-me'
    algorithm: str = 'HS256'
    access_token_expire_minutes: int = 120
    database_url: str = 'postgresql+psycopg2://postgres:postgres@db:5432/dm_plrj_ops'
    upload_dir: str = '/uploads'


settings = Settings()
