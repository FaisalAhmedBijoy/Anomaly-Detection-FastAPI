from pydantic import BaseModel
from datetime import datetime
from typing import Any, Optional


class AuditLogBase(BaseModel):
    """Base audit log schema."""
    actor_id: str
    action: str
    entity_type: str
    entity_id: str
    payload_json: str


class AuditLogCreate(BaseModel):
    """Schema for creating audit log."""
    actor_id: str
    action: str
    entity_type: str
    entity_id: str
    payload: dict


class AuditLogResponse(AuditLogBase):
    """Schema for audit log response."""
    id: str
    timestamp: datetime
    previous_hash: Optional[str]
    current_hash: str
    
    class Config:
        from_attributes = True


class AuditLogList(BaseModel):
    """Schema for audit log list response."""
    total: int
    items: list[AuditLogResponse]


class AuditVerification(BaseModel):
    """Schema for audit trail verification response."""
    is_valid: bool
    total_records: int
    message: str
