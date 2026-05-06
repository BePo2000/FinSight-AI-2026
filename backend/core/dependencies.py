from typing import Optional

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from core.logging_config import get_logger
from core.security import SecurityError, decode_access_token
from database import execute_query


logger = get_logger(__name__)
bearer_scheme = HTTPBearer(auto_error=False)


def get_current_user(credentials: Optional[HTTPAuthorizationCredentials] = Depends(bearer_scheme)) -> dict:
    if credentials is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Authentication token is required")

    try:
        payload = decode_access_token(credentials.credentials)
    except SecurityError as exc:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(exc)) from exc

    user_result = execute_query(
        "SELECT id, full_name, email, role, is_active FROM users WHERE id = %s AND is_active = 1",
        (payload["sub"],),
    )

    if user_result is None:
        logger.error("Database lookup failed while validating current user")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to validate user")
    if not user_result:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User is not active")

    user = user_result[0]
    user["id"] = int(user["id"])
    return user


def require_admin(current_user: dict = Depends(get_current_user)) -> dict:
    if current_user.get("role") != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admin access is required")
    return current_user
