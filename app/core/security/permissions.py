"""
Permissions and RBAC utilities
"""

from enum import Enum
from typing import List
from functools import wraps
from fastapi import HTTPException, status


class UserRole(str, Enum):
    """User roles"""
    ADMIN = "admin"
    USER = "user"
    PREMIUM = "premium"


class Permission(str, Enum):
    """System permissions"""
    READ_OWN = "read:own"
    WRITE_OWN = "write:own"
    DELETE_OWN = "delete:own"
    READ_ALL = "read:all"
    WRITE_ALL = "write:all"
    DELETE_ALL = "delete:all"
    UPLOAD_DOCUMENTS = "upload:documents"
    COMPARE_DOCUMENTS = "compare:documents"
    EXPORT_RESULTS = "export:results"


# Role to permissions mapping
ROLE_PERMISSIONS = {
    UserRole.ADMIN: [
        Permission.READ_ALL,
        Permission.WRITE_ALL,
        Permission.DELETE_ALL,
        Permission.UPLOAD_DOCUMENTS,
        Permission.COMPARE_DOCUMENTS,
        Permission.EXPORT_RESULTS,
    ],
    UserRole.PREMIUM: [
        Permission.READ_OWN,
        Permission.WRITE_OWN,
        Permission.DELETE_OWN,
        Permission.UPLOAD_DOCUMENTS,
        Permission.COMPARE_DOCUMENTS,
        Permission.EXPORT_RESULTS,
    ],
    UserRole.USER: [
        Permission.READ_OWN,
        Permission.WRITE_OWN,
        Permission.DELETE_OWN,
        Permission.UPLOAD_DOCUMENTS,
        Permission.COMPARE_DOCUMENTS,
    ],
}


def has_permission(user_role: UserRole, required_permission: Permission) -> bool:
    """Check if user role has required permission"""
    role_perms = ROLE_PERMISSIONS.get(user_role, [])
    return required_permission in role_perms


def require_permission(required_permission: Permission):
    """Decorator to require specific permission"""
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            # This would be implemented with actual user context
            # For now, it's a placeholder
            current_user_role = kwargs.get("current_user_role", UserRole.USER)
            
            if not has_permission(current_user_role, required_permission):
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail=f"Permission {required_permission} required"
                )
            
            return await func(*args, **kwargs)
        return wrapper
    return decorator
