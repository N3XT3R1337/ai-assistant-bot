import asyncio
import os
import tempfile

import pytest
import pytest_asyncio

from ai_assistant_bot.config import AppConfig, ContextConfig, OpenAIConfig, RateLimitConfig
from ai_assistant_bot.services.context_manager import ContextManager
from ai_assistant_bot.services.database import DatabaseService
from ai_assistant_bot.services.rate_limiter import RateLimiter


@pytest.fixture(scope="session")
def event_loop():
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


@pytest_asyncio.fixture
async def temp_db():
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    db = DatabaseService(path)
    await db.initialize()
    yield db
    await db.close()
    os.unlink(path)


@pytest.fixture
def rate_limiter():
    return RateLimiter(max_requests=5, window_seconds=60)


@pytest_asyncio.fixture
async def context_manager(temp_db):
    config = ContextConfig(max_messages=10, max_tokens=2000, summary_threshold=8)
    return ContextManager(config, temp_db)


@pytest.fixture
def app_config():
    return AppConfig(
        openai=OpenAIConfig(api_key="test-key", model="gpt-4o"),
        rate_limit=RateLimitConfig(max_requests=5, window_seconds=60),
        context=ContextConfig(max_messages=10, max_tokens=2000),
    )
