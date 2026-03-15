import asyncio
import logging
import sys

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage

from ai_assistant_bot.config import AppConfig
from ai_assistant_bot.handlers import chat_router, persona_router, start_router
from ai_assistant_bot.middlewares import LoggingMiddleware, RateLimitMiddleware
from ai_assistant_bot.services.context_manager import ContextManager
from ai_assistant_bot.services.database import DatabaseService
from ai_assistant_bot.services.openai_service import OpenAIService
from ai_assistant_bot.services.rate_limiter import RateLimiter

logger = logging.getLogger(__name__)


def setup_logging(level: str) -> None:
    logging.basicConfig(
        level=getattr(logging, level.upper(), logging.INFO),
        format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        stream=sys.stdout,
    )


async def create_bot(config: AppConfig) -> tuple[Bot, Dispatcher]:
    bot = Bot(
        token=config.telegram.bot_token,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )

    storage = MemoryStorage()
    dp = Dispatcher(storage=storage)

    database = DatabaseService(config.database.path)
    await database.initialize()

    openai_service = OpenAIService(config.openai)
    rate_limiter = RateLimiter(
        max_requests=config.rate_limit.max_requests,
        window_seconds=config.rate_limit.window_seconds,
    )
    context_manager = ContextManager(config.context, database)

    dp.message.middleware(LoggingMiddleware())
    dp.message.middleware(RateLimitMiddleware(rate_limiter))

    dp.include_router(start_router)
    dp.include_router(persona_router)
    dp.include_router(chat_router)

    dp["database"] = database
    dp["openai_service"] = openai_service
    dp["context_manager"] = context_manager
    dp["rate_limiter"] = rate_limiter
    dp["streaming"] = config.openai.streaming

    async def on_startup() -> None:
        bot_info = await bot.me()
        logger.info(
            "Bot started: @%s (id=%d)", bot_info.username, bot_info.id
        )

    async def on_shutdown() -> None:
        logger.info("Shutting down bot...")
        await openai_service.close()
        await database.close()
        logger.info("Bot stopped")

    dp.startup.register(on_startup)
    dp.shutdown.register(on_shutdown)

    return bot, dp


async def run_bot() -> None:
    config = AppConfig.from_env()

    errors = config.validate()
    if errors:
        for error in errors:
            logger.error("Configuration error: %s", error)
        sys.exit(1)

    setup_logging(config.log_level)
    logger.info("Starting AI Assistant Bot...")

    bot, dp = await create_bot(config)

    try:
        await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())
    finally:
        await bot.session.close()


def main() -> None:
    try:
        asyncio.run(run_bot())
    except KeyboardInterrupt:
        logger.info("Bot stopped by user")
    except Exception as e:
        logger.critical("Fatal error: %s", str(e))
        sys.exit(1)
