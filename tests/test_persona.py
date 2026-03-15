import pytest

from ai_assistant_bot.models.persona import (
    Persona,
    PersonaType,
    create_custom_persona,
    get_all_personas,
    get_persona,
)


def test_get_default_persona():
    persona = get_persona("default")
    assert persona.name == "Default Assistant"
    assert persona.persona_type == PersonaType.DEFAULT
    assert len(persona.system_prompt) > 0


def test_get_all_personas():
    personas = get_all_personas()
    assert len(personas) >= 5
    assert "default" in personas
    assert "coder" in personas
    assert "writer" in personas
    assert "analyst" in personas
    assert "tutor" in personas


def test_get_unknown_persona_returns_default():
    persona = get_persona("nonexistent")
    assert persona.persona_type == PersonaType.DEFAULT


def test_create_custom_persona():
    prompt = "You are a friendly pirate who speaks in nautical terms."
    persona = create_custom_persona(prompt)
    assert persona.persona_type == PersonaType.CUSTOM
    assert persona.system_prompt == prompt
    assert persona.name == "Custom Persona"


def test_persona_to_dict():
    persona = get_persona("coder")
    data = persona.to_dict()
    assert data["name"] == "Code Expert"
    assert data["persona_type"] == "coder"
    assert "system_prompt" in data
    assert "description" in data
    assert "emoji" in data


def test_each_persona_has_unique_emoji():
    personas = get_all_personas()
    emojis = [p.emoji for p in personas.values()]
    assert len(emojis) == len(set(emojis))


def test_persona_descriptions_not_empty():
    personas = get_all_personas()
    for key, persona in personas.items():
        assert len(persona.description) > 0, f"Persona {key} has empty description"
        assert len(persona.system_prompt) > 0, f"Persona {key} has empty system_prompt"
