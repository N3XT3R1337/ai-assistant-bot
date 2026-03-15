import pytest
import pytest_asyncio

from ai_assistant_bot.models.message import Message, MessageRole
from ai_assistant_bot.services.database import DatabaseService


@pytest.mark.asyncio
async def test_create_and_get_user(temp_db: DatabaseService):
    user = await temp_db.get_or_create_user(
        telegram_id=12345,
        username="testuser",
        first_name="Test",
        last_name="User",
    )
    assert user.telegram_id == 12345
    assert user.username == "testuser"
    assert user.first_name == "Test"
    assert user.active_persona == "default"

    same_user = await temp_db.get_or_create_user(telegram_id=12345)
    assert same_user.telegram_id == 12345


@pytest.mark.asyncio
async def test_save_and_get_messages(temp_db: DatabaseService):
    await temp_db.get_or_create_user(telegram_id=100)

    msg1 = Message(
        role=MessageRole.USER,
        content="Hello there",
        user_id=100,
    )
    msg2 = Message(
        role=MessageRole.ASSISTANT,
        content="Hi! How can I help?",
        user_id=100,
    )

    await temp_db.save_message(msg1)
    await temp_db.save_message(msg2)

    history = await temp_db.get_conversation_history(100)
    assert len(history) == 2
    assert history[0].role == MessageRole.USER
    assert history[1].role == MessageRole.ASSISTANT


@pytest.mark.asyncio
async def test_clear_conversation(temp_db: DatabaseService):
    await temp_db.get_or_create_user(telegram_id=200)

    for i in range(5):
        msg = Message(role=MessageRole.USER, content=f"Message {i}", user_id=200)
        await temp_db.save_message(msg)

    count = await temp_db.clear_conversation(200)
    assert count == 5

    history = await temp_db.get_conversation_history(200)
    assert len(history) == 0


@pytest.mark.asyncio
async def test_update_persona(temp_db: DatabaseService):
    await temp_db.get_or_create_user(telegram_id=300, username="persona_test")
    await temp_db.update_user_persona(300, "coder")

    user = await temp_db.get_or_create_user(telegram_id=300)
    assert user.active_persona == "coder"


@pytest.mark.asyncio
async def test_user_stats(temp_db: DatabaseService):
    await temp_db.get_or_create_user(telegram_id=400, username="stats_test")

    for i in range(3):
        msg = Message(role=MessageRole.USER, content=f"Test message {i}", user_id=400)
        await temp_db.save_message(msg)
        await temp_db.increment_message_count(400)

    stats = await temp_db.get_user_stats(400)
    assert stats["message_count"] == 3
    assert stats["stored_messages"] == 3
    assert stats["username"] == "stats_test"


@pytest.mark.asyncio
async def test_delete_oldest_messages(temp_db: DatabaseService):
    await temp_db.get_or_create_user(telegram_id=500)

    for i in range(10):
        msg = Message(role=MessageRole.USER, content=f"Msg {i}", user_id=500)
        await temp_db.save_message(msg)

    deleted = await temp_db.delete_oldest_messages(500, keep_count=3)
    assert deleted == 7

    remaining = await temp_db.get_conversation_history(500)
    assert len(remaining) == 3
