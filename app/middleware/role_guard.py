from fastapi import HTTPException, status, Depends
from app.models.user import User
from app.utils.auth import get_current_user


def require_roles(*roles: str):
    """
    Factory that returns a FastAPI dependency enforcing role-based access.
    Usage: Depends(require_roles("admin", "analyst"))
    """
    def role_checker(current_user: User = Depends(get_current_user)) -> User:
        if current_user.role not in roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Access denied. Required role(s): {list(roles)}"
            )
        return current_user
    return role_checker


# Convenience helpers
require_admin = require_roles("admin")
require_analyst_or_admin = require_roles("admin", "analyst")
require_any = require_roles("admin", "analyst", "viewer")
