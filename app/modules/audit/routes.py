from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user
from .schema import AuditLogResponse, AuditLogList, AuditVerification
from .service import AuditService

router = APIRouter(
    prefix="/audit",
    tags=["audit"],
)


@router.get("/trail", response_model=AuditLogList)
def get_audit_trail(
    skip: int = 0,
    limit: int = 100,
    actor_id: str = None,
    action: str = None,
    entity_type: str = None,
    entity_id: str = None,
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user)
):
    """Get audit trail with filtering."""
    total, logs = AuditService.get_audit_logs(
        db=db,
        skip=skip,
        limit=limit,
        actor_id=actor_id,
        action=action,
        entity_type=entity_type,
        entity_id=entity_id
    )
    return {"total": total, "items": logs}


@router.get("/trail/{record_id}", response_model=AuditLogResponse)
def get_audit_record(
    record_id: str,
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user)
):
    """Get a single audit record."""
    record = AuditService.get_audit_log(db=db, log_id=record_id)
    
    if not record:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Audit record not found"
        )
    
    return record


@router.get("/verify", response_model=AuditVerification)
def verify_audit_integrity(
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user)
):
    """Verify the integrity of the audit hash-chain."""
    is_valid, total_records, message = AuditService.verify_integrity(db=db)
    
    return {
        "is_valid": is_valid,
        "total_records": total_records,
        "message": message
    }
