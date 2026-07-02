"""FastAPI dependencies — extend with auth when ready."""

from typing import Annotated

from fastapi import Depends, Header, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings, get_settings
from app.core.database import get_db

DbSession = Annotated[AsyncSession, Depends(get_db)]
AppSettings = Annotated[Settings, Depends(get_settings)]


async def optional_auth_user_id(
    x_user_id: str | None = Header(default=None, alias="X-User-Id"),
) -> str | None:
    """
    Placeholder auth dependency.
    Returns user id from header when auth is disabled (dev).
    Replace with JWT validation when auth_enabled=True.
    """
    settings = get_settings()
    if not settings.auth_enabled:
        return x_user_id or "anonymous"
    if not x_user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required",
        )
    return x_user_id


OptionalUserId = Annotated[str | None, Depends(optional_auth_user_id)]
