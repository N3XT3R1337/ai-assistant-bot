import os
from unittest.mock import patch

import pytest

from ai_assistant_bot.config import AppConfig, OpenAIConfig, RateLimitConfig, TelegramConfig


def test_default_config():
    config = AppConfig()
    assert config.openai.model == "gpt-4o"
    assert config.openai.max_tokens == 4096
    assert config.rate_limit.max_requests == 10
    assert config.context.max_messages == 20
    assert config.log_level == "INFO"


def test_config_validation_missing_token():
    config = AppConfig()
    errors = config.validate()
    assert len(errors) == 2
    assert any("TELEGRAM_BOT_TOKEN" in e for e in errors)
    assert any("OPENAI_API_KEY" in e for e in errors)


def test_config_validation_passes():
    config = AppConfig(
        telegram=TelegramConfig(bot_token="test-token"),
        openai=OpenAIConfig(api_key="test-key"),
    )
    errors = config.validate()
    assert len(errors) == 0


def test_config_from_env():
    env_vars = {
        "TELEGRAM_BOT_TOKEN": "bot123",
        "OPENAI_API_KEY": "sk-test",
        "OPENAI_MODEL": "gpt-3.5-turbo",
        "OPENAI_MAX_TOKENS": "2048",
        "RATE_LIMIT_MAX_REQUESTS": "20",
        "LOG_LEVEL": "DEBUG",
    }
    with patch.dict(os.environ, env_vars, clear=False):
        config = AppConfig.from_env()
        assert config.telegram.bot_token == "bot123"
        assert config.openai.api_key == "sk-test"
        assert config.openai.model == "gpt-3.5-turbo"
        assert config.openai.max_tokens == 2048
        assert config.rate_limit.max_requests == 20
        assert config.log_level == "DEBUG"


def test_openai_config_streaming():
    config = OpenAIConfig(streaming=True)
    assert config.streaming is True

    config2 = OpenAIConfig(streaming=False)
    assert config2.streaming is False
