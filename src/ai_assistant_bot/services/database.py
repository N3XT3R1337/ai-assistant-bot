import aiosqlite
from datetime import datetime
from pathlib import Path

from ai_assistant_bot.models.message import Message, MessageRole
from ai_assistant_bot.models.user import User


class DatabaseService:
    def __init__(self, db_path: str):
        self.db_path = db_path
        self._db: aiosqlite.Connection | None = None

    async def initialize(self) -> None:
        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
        self._db = await aiosqlite.connect(self.db_path)
        self._db.row_factory = aiosqlite.Row
        await self._create_tables()

    async def close(self) -> None:
        if self._db:
            await self._db.close()
            self._db = None

    async def _create_tables(self) -> None:
        await self._db.executescript(
            """
            CREATE TABLE IF NOT EXISTS users (
                telegram_id INTEGER PRIMARY KEY,
                username TEXT DEFAULT '',
                first_name TEXT DEFAULT '',
                last_name TEXT DEFAULT '',
                active_persona TEXT DEFAULT 'default',
                message_count INTEGER DEFAULT 0,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS messages (
                message_id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                token_count INTEGER DEFAULT 0,
                created_at TEXT NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users(telegram_id)
            );

            CREATE INDEX IF NOT EXISTS idx_messages_user_id
                ON messages(user_id);
            CREATE INDEX IF NOT EXISTS idx_messages_created_at
                ON messages(created_at);
            """
        )
        await self._db.commit()

    async def get_or_create_user(
        self,
        telegram_id: int,
        username: str = "",
        first_name: str = "",
        last_name: str = "",
    ) -> User:
        cursor = await self._db.execute(
            "SELECT * FROM users WHERE telegram_id = ?", (telegram_id,)
        )
        row = await cursor.fetchone()

        if row:
            user = User(
                telegram_id=row["telegram_id"],
                username=row["username"],
                first_name=row["first_name"],
                last_name=row["last_name"],
                active_persona=row["active_persona"],
                message_count=row["message_count"],
                created_at=datetime.fromisoformat(row["created_at"]),
                updated_at=datetime.fromisoformat(row["updated_at"]),
            )
            if username != user.username or first_name != user.first_name:
                user.username = username
                user.first_name = first_name
                user.last_name = last_name
                user.updated_at = datetime.utcnow()
                await self._db.execute(
                    """UPDATE users SET username=?, first_name=?, last_name=?,
                       updated_at=? WHERE telegram_id=?""",
                    (username, first_name, last_name, user.updated_at.isoformat(), telegram_id),
                )
                await self._db.commit()
            return user

        now = datetime.utcnow()
        user = User(
            telegram_id=telegram_id,
            username=username,
            first_name=first_name,
            last_name=last_name,
            created_at=now,
            updated_at=now,
        )
        await self._db.execute(
            """INSERT INTO users (telegram_id, username, first_name, last_name,
               active_persona, message_count, created_at, updated_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                user.telegram_id,
                user.username,
                user.first_name,
                user.last_name,
                user.active_persona,
                user.message_count,
                user.created_at.isoformat(),
                user.updated_at.isoformat(),
            ),
        )
        await self._db.commit()
        return user

    async def update_user_persona(self, telegram_id: int, persona: str) -> None:
        now = datetime.utcnow().isoformat()
        await self._db.execute(
            "UPDATE users SET active_persona=?, updated_at=? WHERE telegram_id=?",
            (persona, now, telegram_id),
        )
        await self._db.commit()

    async def increment_message_count(self, telegram_id: int) -> None:
        now = datetime.utcnow().isoformat()
        await self._db.execute(
            """UPDATE users SET message_count = message_count + 1,
               updated_at=? WHERE telegram_id=?""",
            (now, telegram_id),
        )
        await self._db.commit()

    async def save_message(self, message: Message) -> int:
        message.estimate_tokens()
        cursor = await self._db.execute(
            """INSERT INTO messages (user_id, role, content, token_count, created_at)
               VALUES (?, ?, ?, ?, ?)""",
            (
                message.user_id,
                message.role.value,
                message.content,
                message.token_count,
                message.created_at.isoformat(),
            ),
        )
        await self._db.commit()
        message.message_id = cursor.lastrowid
        return cursor.lastrowid

    async def get_conversation_history(
        self, user_id: int, limit: int = 20
    ) -> list[Message]:
        cursor = await self._db.execute(
            """SELECT * FROM messages WHERE user_id = ?
               ORDER BY created_at DESC LIMIT ?""",
            (user_id, limit),
        )
        rows = await cursor.fetchall()
        messages = []
        for row in reversed(rows):
            messages.append(
                Message(
                    message_id=row["message_id"],
                    role=MessageRole(row["role"]),
                    content=row["content"],
                    user_id=row["user_id"],
                    token_count=row["token_count"],
                    created_at=datetime.fromisoformat(row["created_at"]),
                )
            )
        return messages

    async def clear_conversation(self, user_id: int) -> int:
        cursor = await self._db.execute(
            "DELETE FROM messages WHERE user_id = ?", (user_id,)
        )
        await self._db.commit()
        return cursor.rowcount

    async def get_message_count(self, user_id: int) -> int:
        cursor = await self._db.execute(
            "SELECT COUNT(*) as count FROM messages WHERE user_id = ?", (user_id,)
        )
        row = await cursor.fetchone()
        return row["count"] if row else 0

    async def delete_oldest_messages(self, user_id: int, keep_count: int) -> int:
        cursor = await self._db.execute(
            """DELETE FROM messages WHERE user_id = ? AND message_id NOT IN (
                SELECT message_id FROM messages WHERE user_id = ?
                ORDER BY created_at DESC LIMIT ?
            )""",
            (user_id, user_id, keep_count),
        )
        await self._db.commit()
        return cursor.rowcount

    async def get_user_stats(self, telegram_id: int) -> dict:
        user_cursor = await self._db.execute(
            "SELECT * FROM users WHERE telegram_id = ?", (telegram_id,)
        )
        user_row = await user_cursor.fetchone()
        if not user_row:
            return {}

        msg_cursor = await self._db.execute(
            "SELECT COUNT(*) as count FROM messages WHERE user_id = ?",
            (telegram_id,),
        )
        msg_row = await msg_cursor.fetchone()

        token_cursor = await self._db.execute(
            "SELECT COALESCE(SUM(token_count), 0) as total FROM messages WHERE user_id = ?",
            (telegram_id,),
        )
        token_row = await token_cursor.fetchone()

        return {
            "username": user_row["username"],
            "message_count": user_row["message_count"],
            "stored_messages": msg_row["count"],
            "total_tokens": token_row["total"],
            "active_persona": user_row["active_persona"],
            "member_since": user_row["created_at"],
        }
