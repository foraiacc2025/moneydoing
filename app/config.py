"""
MoneyDoing — Конфигурация приложения
"""
from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    """Настройки приложения, загружаются из .env"""

    # Основные
    app_name: str = "PromptBundle Pro"
    app_url: str = "http://localhost:8000"
    secret_key: str = "change-me-to-random-secret-key-min-32-chars"

    # Продукт
    product_name: str = "500 AI-промптов для профессионалов"
    product_price: int = 2490  # в рублях
    product_currency: str = "RUB"

    # ЮKassa
    yookassa_shop_id: str = ""
    yookassa_secret_key: str = ""

    # Email
    smtp_host: str = "smtp.gmail.com"
    smtp_port: int = 587
    smtp_user: str = ""
    smtp_password: str = ""
    smtp_from: str = "PromptBundle Pro <noreply@promptbundle.ru>"

    # Telegram
    telegram_bot_token: str = ""
    telegram_admin_chat_id: str = ""

    # БД
    database_url: str = "sqlite+aiosqlite:///./data/store.db"

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


settings = Settings()
