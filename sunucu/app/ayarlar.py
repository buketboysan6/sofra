from pydantic import Field
from pydantic_settings import BaseSettings


class Ayarlar(BaseSettings):
    secret_key: str = Field(min_length=32)
    admin_password: str | None = Field(default=None, min_length=12)
    db_url: str = "sqlite:///sofra.db"


ayarlar = Ayarlar(_env_file=".env")
