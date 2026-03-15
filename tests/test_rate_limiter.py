import time
from unittest.mock import patch

import pytest

from ai_assistant_bot.services.rate_limiter import RateLimiter


def test_allows_requests_under_limit():
    limiter = RateLimiter(max_requests=3, window_seconds=60)

    for _ in range(3):
        allowed, wait = limiter.check_rate_limit(1)
        assert allowed is True
        assert wait == 0.0
        limiter.record_request(1)


def test_blocks_requests_over_limit():
    limiter = RateLimiter(max_requests=2, window_seconds=60)

    limiter.record_request(1)
    limiter.record_request(1)

    allowed, wait = limiter.check_rate_limit(1)
    assert allowed is False
    assert wait > 0


def test_remaining_requests():
    limiter = RateLimiter(max_requests=5, window_seconds=60)
    assert limiter.get_remaining_requests(1) == 5

    limiter.record_request(1)
    limiter.record_request(1)
    assert limiter.get_remaining_requests(1) == 3


def test_reset_user():
    limiter = RateLimiter(max_requests=3, window_seconds=60)
    limiter.record_request(1)
    limiter.record_request(1)

    limiter.reset_user(1)
    assert limiter.get_remaining_requests(1) == 3


def test_block_and_unblock_user():
    limiter = RateLimiter(max_requests=10, window_seconds=60)

    limiter.block_user(1, duration=30.0)
    allowed, wait = limiter.check_rate_limit(1)
    assert allowed is False
    assert wait > 0

    limiter.unblock_user(1)
    allowed, wait = limiter.check_rate_limit(1)
    assert allowed is True


def test_user_stats():
    limiter = RateLimiter(max_requests=5, window_seconds=60)
    limiter.record_request(42)
    limiter.record_request(42)

    stats = limiter.get_user_stats(42)
    assert stats["requests_used"] == 2
    assert stats["requests_remaining"] == 3
    assert stats["window_seconds"] == 60
    assert stats["is_blocked"] is False


def test_independent_users():
    limiter = RateLimiter(max_requests=2, window_seconds=60)

    limiter.record_request(1)
    limiter.record_request(1)

    allowed_user1, _ = limiter.check_rate_limit(1)
    allowed_user2, _ = limiter.check_rate_limit(2)

    assert allowed_user1 is False
    assert allowed_user2 is True


def test_window_expiry():
    limiter = RateLimiter(max_requests=2, window_seconds=1)

    limiter.record_request(1)
    limiter.record_request(1)

    with patch("ai_assistant_bot.services.rate_limiter.time") as mock_time:
        mock_time.time.return_value = time.time() + 2
        allowed, wait = limiter.check_rate_limit(1)
        assert allowed is True
