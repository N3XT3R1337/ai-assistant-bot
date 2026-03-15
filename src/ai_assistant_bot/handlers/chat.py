import logging

from aiogram import Router
from aiogram.fsm.context import FSMContext
from aiogram.types import Message

from ai_assistant_bot.models.message import Message as ChatMessage
from ai_assistant_bot.models.persona import (
    PersonaType,
    create_custom_persona,
    get_persona,
)
from ai_assistant_bot.services.context_manager import ContextManager
from ai_assistant_bot.services.database import DatabaseService
from ai_assistant_bot.services.openai_service import OpenAIService

logger = logging.getLogger(__name__)

chat_router = Router(name="chat")


async def _resolve_persona_prompt(
    user_id: int, database: DatabaseService, state: FSMContext
) -> str:
    user = await database.get_or_create_user(user_id)
    persona_key = user.active_persona

    state_data = await state.get_data()
    if persona_key == PersonaType.CUSTOM.value:
        custom_prompt = state_data.get("custom_prompt", "")
        if custom_prompt:
            persona = create_custom_persona(custom_prompt)
            return persona.system_prompt

    persona = get_persona(persona_key)
    return persona.system_prompt


@chat_router.message()
async def handle_message(
    message: Message,
    database: DatabaseService,
    openai_service: OpenAIService,
    context_manager: ContextManager,
    state: FSMContext,
    **kwargs,
) -> None:
    if not message.text or not message.from_user:
        return

    user = message.from_user
    await database.get_or_create_user(
        telegram_id=user.id,
        username=user.username or "",
        first_name=user.first_name or "",
        last_name=user.last_name or "",
    )
    await database.increment_message_count(user.id)

    user_message = ChatMessage.user(message.text, user_id=user.id)
    await context_manager.add_message(user_message)

    if await context_manager.should_summarize(user.id):
        await _perform_summarization(user.id, openai_service, context_manager)

    context_messages = await context_manager.get_context_messages(user.id)
    persona_prompt = await _resolve_persona_prompt(user.id, database, state)

    typing_msg = await message.answer("\u270d\ufe0f <i>Thinking...</i>")

    try:
        if kwargs.get("streaming", True):
            response_text = await _handle_streaming_response(
                message, typing_msg, context_messages, persona_prompt, openai_service
            )
        else:
            response_text = await openai_service.generate_response(
                context_messages, persona_prompt
            )
            await typing_msg.edit_text(response_text)
    except Exception as e:
        logger.error("Error generating response for user %d: %s", user.id, str(e))
        await typing_msg.edit_text(
            "\u274c An error occurred while generating a response. "
            "Please try again later."
        )
        return

    assistant_message = ChatMessage.assistant(response_text)
    assistant_message.user_id = user.id
    await context_manager.add_message(assistant_message)


async def _handle_streaming_response(
    original_message: Message,
    typing_msg: Message,
    context_messages: list[ChatMessage],
    persona_prompt: str,
    openai_service: OpenAIService,
) -> str:
    full_response = ""
    chunk_buffer = ""
    update_interval = 15

    char_count = 0
    async for chunk in openai_service.generate_stream(
        context_messages, persona_prompt
    ):
        full_response += chunk
        chunk_buffer += chunk
        char_count += len(chunk)

        if char_count >= update_interval:
            try:
                display_text = full_response
                if len(display_text) > 4000:
                    display_text = display_text[-4000:]
                await typing_msg.edit_text(display_text or "\u270d\ufe0f")
            except Exception:
                pass
            char_count = 0
            chunk_buffer = ""

    if full_response:
        try:
            display_text = full_response
            if len(display_text) > 4000:
                display_text = display_text[-4000:]
            await typing_msg.edit_text(display_text)
        except Exception:
            pass

    return full_response


async def _perform_summarization(
    user_id: int,
    openai_service: OpenAIService,
    context_manager: ContextManager,
) -> None:
    try:
        messages = await context_manager.get_context_messages(user_id)
        if len(messages) < 5:
            return
        summary = await openai_service.summarize_conversation(messages)
        if summary:
            await context_manager.apply_summary(user_id, summary)
    except Exception as e:
        logger.error("Summarization failed for user %d: %s", user_id, str(e))
