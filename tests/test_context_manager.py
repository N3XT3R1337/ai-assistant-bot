import pytest

from ai_assistant_bot.models.message import Message, MessageRole
from ai_assistant_bot.services.context_manager import ContextManager


@pytest.mark.asyncio
async def test_add_and_get_context(context_manager: ContextManager, temp_db):
    await temp_db.get_or_create_user(telegram_id=600)

    msg = Message(role=MessageRole.USER, content="Hello", user_id=600)
    await context_manager.add_message(msg)

    messages = await context_manager.get_context_messages(600)
    assert len(messages) == 1
    assert messages[0].content == "Hello"


@pytest.mark.asyncio
async def test_clear_context(context_manager: ContextManager, temp_db):
    await temp_db.get_or_create_user(telegram_id=700)

    for i in range(5):
        msg = Message(role=MessageRole.USER, content=f"Msg {i}", user_id=700)
        await context_manager.add_message(msg)

    count = await context_manager.clear_context(700)
    assert count == 5

    messages = await context_manager.get_context_messages(700)
    assert len(messages) == 0


@pytest.mark.asyncio
async def test_should_summarize(context_manager: ContextManager, temp_db):
    await temp_db.get_or_create_user(telegram_id=800)

    assert await context_manager.should_summarize(800) is False

    for i in range(10):
        msg = Message(role=MessageRole.USER, content=f"Message {i}", user_id=800)
        await context_manager.add_message(msg)

    assert await context_manager.should_summarize(800) is True


@pytest.mark.asyncio
async def test_context_stats(context_manager: ContextManager, temp_db):
    await temp_db.get_or_create_user(telegram_id=900)

    for i in range(3):
        msg = Message(role=MessageRole.USER, content=f"Test {i}", user_id=900)
        await context_manager.add_message(msg)

    stats = await context_manager.get_context_stats(900)
    assert stats["message_count"] == 3
    assert stats["max_messages"] == 10
    assert stats["max_tokens"] == 2000
    assert stats["estimated_tokens"] > 0


@pytest.mark.asyncio
async def test_token_trimming(context_manager: ContextManager, temp_db):
    await temp_db.get_or_create_user(telegram_id=1000)

    long_content = "x" * 8000
    msg = Message(role=MessageRole.USER, content=long_content, user_id=1000)
    await context_manager.add_message(msg)

    short_msg = Message(role=MessageRole.USER, content="short", user_id=1000)
    await context_manager.add_message(short_msg)

    messages = await context_manager.get_context_messages(1000)
    total_tokens = sum(m.estimate_tokens() for m in messages)
    assert total_tokens <= context_manager.config.max_tokens
