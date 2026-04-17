from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class AlertBase(BaseModel):
    """Base alert schema."""
    transaction_id: str
    severity: str
    reason: str
    notes: Optional[str] = None


class AlertCreate(AlertBase):
    """Schema for creating alert."""
    pass


class AlertReview(BaseModel):
    """Schema for reviewing alert."""
    status: str  # "approved", "escalated", "dismissed"
    notes: Optional[str] = None


class AlertResponse(AlertBase):
    """Schema for alert response."""
    id: str
    status: str
    reviewer_id: Optional[str]
    reviewed_at: Optional[datetime]
    created_at: datetime
    
    class Config:
        from_attributes = True


class AlertList(BaseModel):
    """Schema for alert list response."""
    total: int
    items: list[AlertResponse]
