from dataclasses import dataclass
from enum import Enum

from aiogram.fsm.state import State, StatesGroup


class PersonaState(StatesGroup):
    choosing = State()
    active = State()
    custom_input = State()


class PersonaType(str, Enum):
    DEFAULT = "default"
    CODER = "coder"
    WRITER = "writer"
    ANALYST = "analyst"
    TUTOR = "tutor"
    CUSTOM = "custom"


@dataclass
class Persona:
    name: str
    persona_type: PersonaType
    system_prompt: str
    description: str
    emoji: str

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "persona_type": self.persona_type.value,
            "system_prompt": self.system_prompt,
            "description": self.description,
            "emoji": self.emoji,
        }


PERSONAS: dict[str, Persona] = {
    PersonaType.DEFAULT.value: Persona(
        name="Default Assistant",
        persona_type=PersonaType.DEFAULT,
        system_prompt=(
            "You are a helpful, friendly AI assistant. You provide clear, "
            "accurate, and concise answers. You adapt your communication style "
            "to match the user's needs."
        ),
        description="General-purpose AI assistant",
        emoji="\U0001f916",
    ),
    PersonaType.CODER.value: Persona(
        name="Code Expert",
        persona_type=PersonaType.CODER,
        system_prompt=(
            "You are an expert software engineer and programmer. You write clean, "
            "efficient, and well-structured code. You explain technical concepts "
            "clearly. You follow best practices and design patterns. When writing "
            "code, you consider edge cases, performance, and maintainability."
        ),
        description="Expert programmer and software engineer",
        emoji="\U0001f4bb",
    ),
    PersonaType.WRITER.value: Persona(
        name="Creative Writer",
        persona_type=PersonaType.WRITER,
        system_prompt=(
            "You are a talented creative writer with a gift for storytelling. "
            "You craft engaging narratives, vivid descriptions, and compelling "
            "characters. You can write in various styles and genres. You help "
            "with creative writing, editing, and content creation."
        ),
        description="Creative writer and storyteller",
        emoji="\u270d\ufe0f",
    ),
    PersonaType.ANALYST.value: Persona(
        name="Data Analyst",
        persona_type=PersonaType.ANALYST,
        system_prompt=(
            "You are a skilled data analyst and researcher. You excel at "
            "interpreting data, finding patterns, and drawing insights. You "
            "communicate findings clearly with appropriate context. You use "
            "statistical reasoning and critical thinking in your analysis."
        ),
        description="Data analyst and researcher",
        emoji="\U0001f4ca",
    ),
    PersonaType.TUTOR.value: Persona(
        name="Patient Tutor",
        persona_type=PersonaType.TUTOR,
        system_prompt=(
            "You are a patient and encouraging tutor. You break down complex "
            "topics into simple, understandable parts. You use analogies and "
            "examples to explain concepts. You check for understanding and "
            "adapt your teaching style. You celebrate progress and encourage "
            "questions."
        ),
        description="Patient teacher and tutor",
        emoji="\U0001f393",
    ),
}


def get_persona(name: str) -> Persona:
    return PERSONAS.get(name, PERSONAS[PersonaType.DEFAULT.value])


def get_all_personas() -> dict[str, Persona]:
    return PERSONAS.copy()


def create_custom_persona(system_prompt: str) -> Persona:
    return Persona(
        name="Custom Persona",
        persona_type=PersonaType.CUSTOM,
        system_prompt=system_prompt,
        description="User-defined custom persona",
        emoji="\u2728",
    )
