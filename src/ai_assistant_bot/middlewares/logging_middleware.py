import logging
import time
from typing import Any, Awaitable, Callable

from aiogram import BaseMiddleware
from aiogram.types import Message

logger = logging.getLogger(__name__)


class LoggingMiddleware(BaseMiddleware):
    def __init__(self):
        super().__init__()

    async def __call__(
        self,
        handler: Callable[[Message, dict[str, Any]], Awaitable[Any]],
        event: Message,
        data: dict[str, Any],
    ) -> Any:
        start_time = time.monotonic()

        user = event.from_user
        user_info = f"{user.id}" if user else "unknown"
        username = f"@{user.username}" if user and user.username else user_info

        logger.info(
            "Incoming message from %s (id=%s): %s",
            username,
            user_info,
            event.text[:100] if event.text else "<non-text>",
        )

        try:
            result = await handler(event, data)
            elapsed = time.monotonic() - start_time
            logger.info(
                "Handled message from %s in %.2fs",
                username,
                elapsed,
            )
            return result
        except Exception as e:
            elapsed = time.monotonic() - start_time
            logger.error(
                "Error handling message from %s after %.2fs: %s",
                username,
                elapsed,
                str(e),
            )
            raise
