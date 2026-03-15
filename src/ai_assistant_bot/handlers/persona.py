from aiogram import F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message
from aiogram.utils.keyboard import InlineKeyboardBuilder

from ai_assistant_bot.models.persona import (
    PersonaState,
    PersonaType,
    create_custom_persona,
    get_all_personas,
    get_persona,
)
from ai_assistant_bot.services.database import DatabaseService

persona_router = Router(name="persona")


def build_persona_keyboard() -> InlineKeyboardBuilder:
    builder = InlineKeyboardBuilder()
    personas = get_all_personas()
    for key, persona in personas.items():
        builder.button(
            text=f"{persona.emoji} {persona.name}",
            callback_data=f"persona:{key}",
        )
    builder.button(text="\u2728 Custom Persona", callback_data="persona:custom")
    builder.adjust(2)
    return builder


@persona_router.message(Command("persona"))
async def cmd_persona(message: Message, state: FSMContext, **kwargs) -> None:
    keyboard = build_persona_keyboard()
    await message.answer(
        "<b>Choose a Persona</b> \U0001f3ad\n\n"
        "Select an AI persona to change how I respond:",
        reply_markup=keyboard.as_markup(),
    )
    await state.set_state(PersonaState.choosing)


@persona_router.callback_query(
    PersonaState.choosing, F.data.startswith("persona:")
)
async def on_persona_selected(
    callback: CallbackQuery,
    state: FSMContext,
    database: DatabaseService,
    **kwargs,
) -> None:
    persona_key = callback.data.split(":", 1)[1]

    if persona_key == "custom":
        await callback.message.edit_text(
            "\u2728 <b>Custom Persona</b>\n\n"
            "Send me a description of how you want the AI to behave. "
            "For example:\n\n"
            "<i>'You are a pirate captain who explains everything using "
            "nautical metaphors.'</i>"
        )
        await state.set_state(PersonaState.custom_input)
        await callback.answer()
        return

    user_id = callback.from_user.id
    persona = get_persona(persona_key)

    await database.update_user_persona(user_id, persona_key)
    await state.update_data(active_persona=persona_key)
    await state.set_state(PersonaState.active)

    await callback.message.edit_text(
        f"{persona.emoji} <b>Persona Changed</b>\n\n"
        f"Now using: <b>{persona.name}</b>\n"
        f"{persona.description}\n\n"
        "Send me a message to start chatting!"
    )
    await callback.answer(f"Switched to {persona.name}")


@persona_router.message(PersonaState.custom_input)
async def on_custom_persona_input(
    message: Message,
    state: FSMContext,
    database: DatabaseService,
    **kwargs,
) -> None:
    custom_prompt = message.text
    if not custom_prompt or len(custom_prompt) < 10:
        await message.answer(
            "\u26a0\ufe0f Please provide a more detailed description "
            "(at least 10 characters)."
        )
        return

    if len(custom_prompt) > 1000:
        await message.answer(
            "\u26a0\ufe0f Description is too long. "
            "Please keep it under 1000 characters."
        )
        return

    user_id = message.from_user.id
    persona = create_custom_persona(custom_prompt)

    await database.update_user_persona(user_id, PersonaType.CUSTOM.value)
    await state.update_data(
        active_persona=PersonaType.CUSTOM.value,
        custom_prompt=custom_prompt,
    )
    await state.set_state(PersonaState.active)

    await message.answer(
        f"{persona.emoji} <b>Custom Persona Created</b>\n\n"
        f"Your custom AI persona is now active.\n\n"
        "Send me a message to start chatting!"
    )
