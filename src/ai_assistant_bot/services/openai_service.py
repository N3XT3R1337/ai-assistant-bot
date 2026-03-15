import logging
from collections.abc import AsyncGenerator

from openai import AsyncOpenAI

from ai_assistant_bot.config import OpenAIConfig
from ai_assistant_bot.models.message import Message

logger = logging.getLogger(__name__)


class OpenAIService:
    def __init__(self, config: OpenAIConfig):
        self.config = config
        self.client = AsyncOpenAI(api_key=config.api_key)

    async def generate_response(
        self, messages: list[Message], persona_prompt: str | None = None
    ) -> str:
        openai_messages = []
        if persona_prompt:
            openai_messages.append({"role": "system", "content": persona_prompt})

        for msg in messages:
            openai_messages.append(msg.to_openai_format())

        try:
            response = await self.client.chat.completions.create(
                model=self.config.model,
                messages=openai_messages,
                max_tokens=self.config.max_tokens,
                temperature=self.config.temperature,
            )
            return response.choices[0].message.content or ""
        except Exception as e:
            logger.error("OpenAI API error: %s", str(e))
            raise

    async def generate_stream(
        self, messages: list[Message], persona_prompt: str | None = None
    ) -> AsyncGenerator[str, None]:
        openai_messages = []
        if persona_prompt:
            openai_messages.append({"role": "system", "content": persona_prompt})

        for msg in messages:
            openai_messages.append(msg.to_openai_format())

        try:
            stream = await self.client.chat.completions.create(
                model=self.config.model,
                messages=openai_messages,
                max_tokens=self.config.max_tokens,
                temperature=self.config.temperature,
                stream=True,
            )
            async for chunk in stream:
                if chunk.choices and chunk.choices[0].delta.content:
                    yield chunk.choices[0].delta.content
        except Exception as e:
            logger.error("OpenAI streaming error: %s", str(e))
            raise

    async def summarize_conversation(self, messages: list[Message]) -> str:
        summary_prompt = (
            "Summarize the following conversation concisely, preserving key "
            "context, decisions, and any important details that would be needed "
            "to continue the conversation naturally."
        )

        summary_messages = [
            {"role": "system", "content": summary_prompt},
            {
                "role": "user",
                "content": "\n".join(
                    f"{m.role.value}: {m.content}" for m in messages
                ),
            },
        ]

        try:
            response = await self.client.chat.completions.create(
                model=self.config.model,
                messages=summary_messages,
                max_tokens=500,
                temperature=0.3,
            )
            return response.choices[0].message.content or ""
        except Exception as e:
            logger.error("Summarization error: %s", str(e))
            return ""

    async def close(self) -> None:
        await self.client.close()
