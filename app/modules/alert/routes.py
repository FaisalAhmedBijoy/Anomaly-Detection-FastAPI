from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user
from .schema import AlertResponse, AlertList, AlertReview
from .service import AlertService
from app.modules.audit.service import AuditService

router = APIRouter(
    prefix="/alerts",
    tags=["alerts"],
)


@router.get("", response_model=AlertList)
def list_alerts(
    skip: int = 0,
    limit: int = 100,
    status: str = None,
    severity: str = None,
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user)
):
    """List alerts with filtering."""
    total, alerts = AlertService.get_alerts(
        db=db,
        skip=skip,
        limit=limit,
        status=status,
        severity=severity
    )
    return {"total": total, "items": alerts}


@router.get("/{alert_id}", response_model=AlertResponse)
def get_alert(
    alert_id: str,
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user)
):
    """Get alert details."""
    alert = AlertService.get_alert(db=db, alert_id=alert_id)
    
    if not alert:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Alert not found"
        )
    
    return alert


@router.post("/{alert_id}/review", response_model=AlertResponse)
def review_alert(
    alert_id: str,
    review_data: AlertReview,
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user)
):
    """Review and update alert status."""
    audit_service = AuditService()
    
    try:
        alert = AlertService.review_alert(
            db=db,
            alert_id=alert_id,
            status=review_data.status,
            reviewer_id=user_id,
            notes=review_data.notes,
            audit_service=audit_service
        )
        return alert
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
