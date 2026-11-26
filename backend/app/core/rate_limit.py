"""
Shiksha Nigrani - In-Memory & Redis Rate Limiting
Prevents automated spam, brute-force login attempts, and duplicate voting.
"""
import time
from collections import defaultdict
from typing import Dict, List
from fastapi import HTTPException, status, Request


class InMemoryRateLimiter:
    """
    Sliding window token-bucket rate limiter.
    Provides immediate local rate limiting without requiring external Redis in dev/test.
    """
    def __init__(self, requests_limit: int = 60, time_window_seconds: int = 60):
        self.requests_limit = requests_limit
        self.time_window = time_window_seconds
        self.request_history: Dict[str, List[float]] = defaultdict(list)

    def check_rate_limit(self, client_key: str) -> None:
        now = time.time()
        window_start = now - self.time_window
        # Filter requests within current window
        self.request_history[client_key] = [
            t for t in self.request_history[client_key] if t > window_start
        ]

        if len(self.request_history[client_key]) >= self.requests_limit:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail=f"Rate limit exceeded. Maximum {self.requests_limit} requests allowed per {self.time_window} seconds.",
            )

        self.request_history[client_key].append(now)


# Standard limiter instances
standard_api_limiter = InMemoryRateLimiter(requests_limit=120, time_window_seconds=60)
auth_api_limiter = InMemoryRateLimiter(requests_limit=10, time_window_seconds=60)
voting_api_limiter = InMemoryRateLimiter(requests_limit=5, time_window_seconds=60)


def limit_request(limiter: InMemoryRateLimiter):
    """FastAPI dependency to rate limit by client IP address."""
    def dependency(request: Request):
        client_ip = request.client.host if request.client else "unknown"
        limiter.check_rate_limit(client_ip)
    return dependency
