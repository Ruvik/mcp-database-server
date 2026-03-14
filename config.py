"""
Централизованная конфигурация проекта.

Паттерн из курса (module4/config.py): класс Config с валидацией и выводом.
Другие модули импортируют Config отсюда, а не читают .env напрямую.
"""

import os
import sys
from pathlib import Path
from dotenv import load_dotenv

local_env = Path(__file__).parent / ".env"
parent_env = Path(__file__).parent.parent / ".env"

if local_env.exists():
    load_dotenv(local_env)
elif parent_env.exists():
    load_dotenv(parent_env)
else:
    load_dotenv()

BASE_DIR = Path(__file__).parent


class Config:
    """Конфигурация проекта: API ключи, модель, путь к БД."""

    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    DEFAULT_MODEL: str = os.getenv("DEFAULT_MODEL", "gpt-4o-mini")
    TEMPERATURE: float = float(os.getenv("TEMPERATURE", "0.7"))
    DATABASE_PATH: Path = BASE_DIR / os.getenv("DATABASE_PATH", "data/sample.db")

    @classmethod
    def validate(cls) -> bool:
        """Проверяет, что обязательные настройки заданы."""
        if not cls.OPENAI_API_KEY:
            raise ValueError(
                "OPENAI_API_KEY not found. Please set it in .env file or environment variables.\n"
                "Example: export OPENAI_API_KEY='your-api-key-here'"
            )
        os.environ["OPENAI_API_KEY"] = cls.OPENAI_API_KEY
        return True

    @classmethod
    def print_config(cls) -> None:
        """Выводит текущую конфигурацию (скрывая секреты)."""
        print("Configuration:")
        print(f"  Model: {cls.DEFAULT_MODEL}")
        print(f"  Temperature: {cls.TEMPERATURE}")
        print(f"  Database: {cls.DATABASE_PATH}")
        print(f"  OpenAI API Key: {'set' if cls.OPENAI_API_KEY else 'NOT SET'}")
        print()


if __name__ == "__main__":
    try:
        Config.validate()
        Config.print_config()
        print("Configuration is valid.")
    except ValueError as e:
        print(f"Configuration error: {e}")
        sys.exit(1)
