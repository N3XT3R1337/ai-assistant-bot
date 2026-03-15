import os
from dataclasses import dataclass, field
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()


@dataclass
class OpenAIConfig:
    api_key: str = ""
    model: str = "gpt-4o"
    max_tokens: int = 4096
    temperature: float = 0.7
    streaming: bool = True

    @classmethod
    def from_env(cls) -> "OpenAIConfig":
        return cls(
            api_key=os.getenv("OPENAI_API_KEY", ""),
            model=os.getenv("OPENAI_MODEL", "gpt-4o"),
            max_tokens=int(os.getenv("OPENAI_MAX_TOKENS", "4096")),
            temperature=float(os.getenv("OPENAI_TEMPERATURE", "0.7")),
            streaming=os.getenv("OPENAI_STREAMING", "true").lower() == "true",
        )


@dataclass
class TelegramConfig:
    bot_token: str = ""
    parse_mode: str = "HTML"

    @classmethod
    def from_env(cls) -> "TelegramConfig":
        return cls(
            bot_token=os.getenv("TELEGRAM_BOT_TOKEN", ""),
            parse_mode=os.getenv("TELEGRAM_PARSE_MODE", "HTML"),
        )


@dataclass
class DatabaseConfig:
    path: str = "data/bot.db"

    @classmethod
    def from_env(cls) -> "DatabaseConfig":
        return cls(path=os.getenv("DATABASE_PATH", "data/bot.db"))


@dataclass
class RateLimitConfig:
    max_requests: int = 10
    window_seconds: int = 60

    @classmethod
    def from_env(cls) -> "RateLimitConfig":
        return cls(
            max_requests=int(os.getenv("RATE_LIMIT_MAX_REQUESTS", "10")),
            window_seconds=int(os.getenv("RATE_LIMIT_WINDOW_SECONDS", "60")),
        )


@dataclass
class ContextConfig:
    max_messages: int = 20
    max_tokens: int = 8000
    summary_threshold: int = 15

    @classmethod
    def from_env(cls) -> "ContextConfig":
        return cls(
            max_messages=int(os.getenv("CONTEXT_MAX_MESSAGES", "20")),
            max_tokens=int(os.getenv("CONTEXT_MAX_TOKENS", "8000")),
            summary_threshold=int(os.getenv("CONTEXT_SUMMARY_THRESHOLD", "15")),
        )


@dataclass
class AppConfig:
    openai: OpenAIConfig = field(default_factory=OpenAIConfig)
    telegram: TelegramConfig = field(default_factory=TelegramConfig)
    database: DatabaseConfig = field(default_factory=DatabaseConfig)
    rate_limit: RateLimitConfig = field(default_factory=RateLimitConfig)
    context: ContextConfig = field(default_factory=ContextConfig)
    log_level: str = "INFO"

    @classmethod
    def from_env(cls) -> "AppConfig":
        return cls(
            openai=OpenAIConfig.from_env(),
            telegram=TelegramConfig.from_env(),
            database=DatabaseConfig.from_env(),
            rate_limit=RateLimitConfig.from_env(),
            context=ContextConfig.from_env(),
            log_level=os.getenv("LOG_LEVEL", "INFO"),
        )

    def validate(self) -> list[str]:
        errors = []
        if not self.telegram.bot_token:
            errors.append("TELEGRAM_BOT_TOKEN is required")
        if not self.openai.api_key:
            errors.append("OPENAI_API_KEY is required")
        return errors
