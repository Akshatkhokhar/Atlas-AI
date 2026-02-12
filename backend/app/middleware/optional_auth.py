from typing import Optional
from fastapi import Security
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from app.services.auth import AuthService
from app.models.user import UserResponse
from app.utils.logger import setup_logger

logger = setup_logger("optional_auth")

security = HTTPBearer(auto_error=False)


async def get_current_user_optional(
    credentials: Optional[HTTPAuthorizationCredentials] = Security(security)
) -> Optional[UserResponse]:
    if not credentials:
        logger.info("No credentials provided, using anonymous access")
        return None
    
    token = credentials.credentials
    
    payload = AuthService.decode_token(token)
    if not payload:
        logger.warning("Invalid or expired token, using anonymous access")
        return None
    
    user_id = payload.get("sub")
    user = AuthService.get_user_by_id(user_id)
    
    if not user:
        logger.warning(f"User not found: {user_id}, using anonymous access")
        return None
    
    return user
