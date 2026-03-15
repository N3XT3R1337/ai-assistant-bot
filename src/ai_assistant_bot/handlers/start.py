from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message

from ai_assistant_bot.services.context_manager import ContextManager
from ai_assistant_bot.services.database import DatabaseService

start_router = Router(name="start")


@start_router.message(Command("start"))
async def cmd_start(
    message: Message, database: DatabaseService, **kwargs
) -> None:
    user = message.from_user
    if not user:
        return

    await database.get_or_create_user(
        telegram_id=user.id,
        username=user.username or "",
        first_name=user.first_name or "",
        last_name=user.last_name or "",
    )

    welcome_text = (
        f"<b>Welcome, {user.first_name or 'there'}!</b> \U0001f44b\n\n"
        "I'm your AI assistant powered by OpenAI. Here's what I can do:\n\n"
        "\U0001f4ac <b>Chat</b> \u2014 Just send me a message\n"
        "\U0001f3ad <b>Personas</b> \u2014 /persona to switch modes\n"
        "\U0001f4ca <b>Stats</b> \u2014 /stats to see your usage\n"
        "\U0001f5d1 <b>Clear</b> \u2014 /clear to reset conversation\n"
        "\u2753 <b>Help</b> \u2014 /help for all commands\n\n"
        "Let's get started! Send me a message."
    )
    await message.answer(welcome_text)


@start_router.message(Command("help"))
async def cmd_help(message: Message, **kwargs) -> None:
    help_text = (
        "<b>Available Commands</b> \U0001f4cb\n\n"
        "/start \u2014 Start the bot\n"
        "/help \u2014 Show this help message\n"
        "/persona \u2014 Choose an AI persona\n"
        "/clear \u2014 Clear conversation history\n"
        "/stats \u2014 View your usage statistics\n"
        "/context \u2014 View context window info\n\n"
        "<b>Personas</b> \U0001f3ad\n"
        "\U0001f916 Default \u2014 General-purpose assistant\n"
        "\U0001f4bb Coder \u2014 Programming expert\n"
        "\u270d\ufe0f Writer \u2014 Creative writing\n"
        "\U0001f4ca Analyst \u2014 Data analysis\n"
        "\U0001f393 Tutor \u2014 Patient teacher\n"
        "\u2728 Custom \u2014 Your own persona\n\n"
        "Just send a message to start chatting!"
    )
    await message.answer(help_text)


@start_router.message(Command("stats"))
async def cmd_stats(
    message: Message, database: DatabaseService, **kwargs
) -> None:
    user = message.from_user
    if not user:
        return

    stats = await database.get_user_stats(user.id)
    if not stats:
        await message.answer("No stats available. Start chatting first!")
        return

    stats_text = (
        "<b>Your Statistics</b> \U0001f4ca\n\n"
        f"\U0001f464 User: @{stats['username'] or user.first_name}\n"
        f"\U0001f4e8 Messages sent: {stats['message_count']}\n"
        f"\U0001f4be Stored messages: {stats['stored_messages']}\n"
        f"\U0001f4b0 Total tokens: {stats['total_tokens']}\n"
        f"\U0001f3ad Active persona: {stats['active_persona']}\n"
        f"\U0001f4c5 Member since: {stats['member_since'][:10]}"
    )
    await message.answer(stats_text)


@start_router.message(Command("context"))
async def cmd_context(
    message: Message, context_manager: ContextManager, **kwargs
) -> None:
    user = message.from_user
    if not user:
        return

    stats = await context_manager.get_context_stats(user.id)
    context_text = (
        "<b>Context Window</b> \U0001f4dd\n\n"
        f"\U0001f4ac Messages: {stats['message_count']}/{stats['max_messages']}\n"
        f"\U0001f4b0 Tokens: {stats['estimated_tokens']}/{stats['max_tokens']}\n"
        f"\U0001f4ca Utilization: {stats['utilization']}%\n\n"
        "Use /clear to reset the conversation context."
    )
    await message.answer(context_text)


@start_router.message(Command("clear"))
async def cmd_clear(
    message: Message, context_manager: ContextManager, **kwargs
) -> None:
    user = message.from_user
    if not user:
        return

    count = await context_manager.clear_context(user.id)
    await message.answer(
        f"\U0001f5d1 Cleared {count} messages from your conversation history."
    )
