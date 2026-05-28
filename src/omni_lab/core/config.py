from functools import lru_cache
from pathlib import Path

from dotenv import load_dotenv
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


ROOT_DIR = Path(__file__).resolve().parents[3]
load_dotenv(ROOT_DIR / ".env")


class Settings(BaseSettings):
    env: str = Field(default="local", validation_alias="OMNI_ENV")
    db_path: Path = Field(default=ROOT_DIR / "data" / "omni_lab.sqlite", validation_alias="OMNI_DB_PATH")
    log_path: Path = Field(default=ROOT_DIR / "11_logs" / "omni_lab.log", validation_alias="OMNI_LOG_PATH")
    telegram_bot_token: str = Field(default="", validation_alias="TELEGRAM_BOT_TOKEN")
    telegram_chat_id: str = Field(default="", validation_alias="TELEGRAM_CHAT_ID")
    tradingview_webhook_secret: str = Field(default="change-me", validation_alias="TRADINGVIEW_WEBHOOK_SECRET")
    enable_auto_trading: bool = Field(default=False, validation_alias="ENABLE_AUTO_TRADING")
    exchange_keys_mode: str = Field(default="read_only", validation_alias="EXCHANGE_KEYS_MODE")

    model_config = SettingsConfigDict(
        env_file=ROOT_DIR / ".env",
        extra="ignore",
    )

    def resolved_db_path(self) -> Path:
        return self.db_path if self.db_path.is_absolute() else ROOT_DIR / self.db_path

    def resolved_log_path(self) -> Path:
        return self.log_path if self.log_path.is_absolute() else ROOT_DIR / self.log_path


@lru_cache
def get_settings() -> Settings:
    return Settings()
