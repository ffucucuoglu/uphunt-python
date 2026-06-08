from __future__ import annotations

from typing import Any


class UpHuntError(Exception):
    """Raised for any non-2xx response from the UpHunt API.

    Attributes:
        status_code: HTTP status code of the failed response.
        body: Parsed JSON body (dict) when available, otherwise the raw text.
    """

    def __init__(self, message: str, status_code: int, body: Any = None) -> None:
        super().__init__(message)
        self.status_code = status_code
        self.body = body
