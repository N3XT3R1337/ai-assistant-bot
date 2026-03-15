from typing import Any, Awaitable, Callable

from aiogram import BaseMiddleware
from aiogram.types import Message

from ai_assistant_bot.services.rate_limiter import RateLimiter


class RateLimitMiddleware(BaseMiddleware):
    def __init__(self, rate_limiter: RateLimiter):
        self.rate_limiter = rate_limiter
        super().__init__()

    async def __call__(
        self,
        handler: Callable[[Message, dict[str, Any]], Awaitable[Any]],
        event: Message,
        data: dict[str, Any],
    ) -> Any:
        if not event.from_user:
            return await handler(event, data)

        user_id = event.from_user.id
        allowed, wait_time = self.rate_limiter.check_rate_limit(user_id)

        if not allowed:
            wait_rounded = round(wait_time, 1)
            await event.answer(
                f"\u23f3 Rate limit exceeded. Please wait {wait_rounded} seconds "
                f"before sending another message."
            )
            return None

        self.rate_limiter.record_request(user_id)
        data["rate_limiter"] = self.rate_limiter
        return await handler(event, data)
