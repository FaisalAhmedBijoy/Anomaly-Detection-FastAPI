from fastapi import Depends, HTTPException, status
from sqlalchemy.orm import Session

from .database import get_db
from .config import settings


def verify_api_key(x_api_key: str = None) -> str:
    """Verify API key from header."""
    if not x_api_key or x_api_key != settings.API_KEY:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid API key"
        )
    return x_api_key


def get_current_user(db: Session = Depends(get_db)) -> str:
    """Get current user (can be extended with JWT)."""
    return "system_user"
