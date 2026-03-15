import logging

from ai_assistant_bot.config import ContextConfig
from ai_assistant_bot.models.message import Message, MessageRole
from ai_assistant_bot.services.database import DatabaseService

logger = logging.getLogger(__name__)


class ContextManager:
    def __init__(self, config: ContextConfig, database: DatabaseService):
        self.config = config
        self.database = database

    async def get_context_messages(self, user_id: int) -> list[Message]:
        messages = await self.database.get_conversation_history(
            user_id, limit=self.config.max_messages
        )
        return self._trim_to_token_limit(messages)

    def _trim_to_token_limit(self, messages: list[Message]) -> list[Message]:
        total_tokens = 0
        trimmed = []

        for msg in reversed(messages):
            msg.estimate_tokens()
            if total_tokens + msg.token_count > self.config.max_tokens:
                break
            total_tokens += msg.token_count
            trimmed.insert(0, msg)

        return trimmed

    async def should_summarize(self, user_id: int) -> bool:
        count = await self.database.get_message_count(user_id)
        return count >= self.config.summary_threshold

    async def apply_summary(
        self, user_id: int, summary: str
    ) -> None:
        keep_recent = 4
        await self.database.delete_oldest_messages(user_id, keep_recent)

        summary_message = Message(
            role=MessageRole.SYSTEM,
            content=f"Previous conversation summary: {summary}",
            user_id=user_id,
        )
        await self.database.save_message(summary_message)
        logger.info("Applied conversation summary for user %d", user_id)

    async def add_message(self, message: Message) -> None:
        await self.database.save_message(message)

    async def clear_context(self, user_id: int) -> int:
        count = await self.database.clear_conversation(user_id)
        logger.info("Cleared %d messages for user %d", count, user_id)
        return count

    def estimate_total_tokens(self, messages: list[Message]) -> int:
        return sum(m.estimate_tokens() for m in messages)

    async def get_context_stats(self, user_id: int) -> dict:
        messages = await self.database.get_conversation_history(
            user_id, limit=self.config.max_messages
        )
        total_tokens = self.estimate_total_tokens(messages)
        return {
            "message_count": len(messages),
            "max_messages": self.config.max_messages,
            "estimated_tokens": total_tokens,
            "max_tokens": self.config.max_tokens,
            "utilization": round(total_tokens / self.config.max_tokens * 100, 1)
            if self.config.max_tokens > 0
            else 0,
        }
