"""SSO integration.

All calls to the AASTU Gibi Gubae SSO live here.
Never log or store the raw password.
"""

import httpx

from app.core.config import get_settings


class SSOError(Exception):
    """Raised when the SSO request fails or returns an unexpected payload."""


async def sign_in(student_id: str, password: str) -> dict:
    """Authenticate a user against the SSO service.

    TODO: Confirm request/response field names with the SSO team.
    The SRS states sign-in is via SSO (student ID + password) and the SSO
    returns full profile info plus a token.
    """
    settings = get_settings()
    async with httpx.AsyncClient(base_url=settings.sso_base_url, timeout=60) as client:
        response = await client.post(
            "/auth/sign-in",
            json={"studentId": student_id, "password": password},
        )
        response.raise_for_status()
        data = response.json()
        if not isinstance(data, dict):
            raise SSOError("Unexpected SSO response format")
        return data
