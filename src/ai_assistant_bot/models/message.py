from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum


class MessageRole(str, Enum):
    SYSTEM = "system"
    USER = "user"
    ASSISTANT = "assistant"


@dataclass
class Message:
    role: MessageRole
    content: str
    user_id: int = 0
    token_count: int = 0
    created_at: datetime = field(default_factory=datetime.utcnow)
    message_id: int | None = None

    def to_openai_format(self) -> dict[str, str]:
        return {"role": self.role.value, "content": self.content}

    def to_dict(self) -> dict:
        return {
            "message_id": self.message_id,
            "role": self.role.value,
            "content": self.content,
            "user_id": self.user_id,
            "token_count": self.token_count,
            "created_at": self.created_at.isoformat(),
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Message":
        return cls(
            message_id=data.get("message_id"),
            role=MessageRole(data["role"]),
            content=data["content"],
            user_id=data.get("user_id", 0),
            token_count=data.get("token_count", 0),
            created_at=datetime.fromisoformat(data["created_at"])
            if isinstance(data.get("created_at"), str)
            else data.get("created_at", datetime.utcnow()),
        )

    @classmethod
    def system(cls, content: str) -> "Message":
        return cls(role=MessageRole.SYSTEM, content=content)

    @classmethod
    def user(cls, content: str, user_id: int = 0) -> "Message":
        return cls(role=MessageRole.USER, content=content, user_id=user_id)

    @classmethod
    def assistant(cls, content: str) -> "Message":
        return cls(role=MessageRole.ASSISTANT, content=content)

    def estimate_tokens(self) -> int:
        self.token_count = len(self.content) // 4 + 1
        return self.token_count
