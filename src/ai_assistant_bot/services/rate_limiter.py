import time
from collections import defaultdict
from dataclasses import dataclass, field


@dataclass
class UserRateInfo:
    timestamps: list[float] = field(default_factory=list)
    blocked_until: float = 0.0


class RateLimiter:
    def __init__(self, max_requests: int = 10, window_seconds: int = 60):
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self._users: dict[int, UserRateInfo] = defaultdict(UserRateInfo)

    def _cleanup_old_timestamps(self, user_id: int) -> None:
        now = time.time()
        cutoff = now - self.window_seconds
        info = self._users[user_id]
        info.timestamps = [ts for ts in info.timestamps if ts > cutoff]

    def check_rate_limit(self, user_id: int) -> tuple[bool, float]:
        now = time.time()
        info = self._users[user_id]

        if info.blocked_until > now:
            return False, info.blocked_until - now

        self._cleanup_old_timestamps(user_id)

        if len(info.timestamps) >= self.max_requests:
            oldest = info.timestamps[0]
            wait_time = oldest + self.window_seconds - now
            if wait_time > 0:
                return False, wait_time
            info.timestamps.pop(0)

        return True, 0.0

    def record_request(self, user_id: int) -> None:
        self._users[user_id].timestamps.append(time.time())

    def get_remaining_requests(self, user_id: int) -> int:
        self._cleanup_old_timestamps(user_id)
        used = len(self._users[user_id].timestamps)
        return max(0, self.max_requests - used)

    def block_user(self, user_id: int, duration: float) -> None:
        self._users[user_id].blocked_until = time.time() + duration

    def unblock_user(self, user_id: int) -> None:
        self._users[user_id].blocked_until = 0.0

    def reset_user(self, user_id: int) -> None:
        if user_id in self._users:
            del self._users[user_id]

    def get_user_stats(self, user_id: int) -> dict:
        self._cleanup_old_timestamps(user_id)
        info = self._users[user_id]
        now = time.time()
        return {
            "requests_used": len(info.timestamps),
            "requests_remaining": max(0, self.max_requests - len(info.timestamps)),
            "window_seconds": self.window_seconds,
            "is_blocked": info.blocked_until > now,
            "blocked_remaining": max(0, info.blocked_until - now),
        }
