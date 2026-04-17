import uuid
from datetime import datetime
from typing import Optional
from sqlalchemy.orm import Session

from .model import Alert
from .schema import AlertCreate, AlertResponse
from app.core.logging import get_logger

logger = get_logger(__name__)


class AlertService:
    """Service for alert operations."""
    
    @staticmethod
    def create_alert(
        db: Session,
        transaction_id: str,
        severity: str,
        reason: str,
        audit_service: Optional['AuditService'] = None,
        user_id: str = "system",
        notes: Optional[str] = None
    ) -> AlertResponse:
        """Create a new alert."""
        
        alert_id = str(uuid.uuid4())
        
        db_alert = Alert(
            id=alert_id,
            transaction_id=transaction_id,
            severity=severity,
            reason=reason,
            notes=notes,
            status="open"
        )
        
        db.add(db_alert)
        db.commit()
        db.refresh(db_alert)
        
        # Log to audit trail
        if audit_service:
            audit_service.log_event(
                db=db,
                actor_id=user_id,
                action="ALERT_CREATED",
                entity_type="Alert",
                entity_id=alert_id,
                payload={
                    "transaction_id": transaction_id,
                    "severity": severity,
                    "reason": reason
                }
            )
        
        logger.info(f"Alert created: {alert_id} (severity: {severity})")
        
        return AlertResponse.model_validate(db_alert)
    
    @staticmethod
    def review_alert(
        db: Session,
        alert_id: str,
        status: str,
        reviewer_id: str,
        notes: Optional[str] = None,
        audit_service: Optional['AuditService'] = None
    ) -> AlertResponse:
        """Review and update alert status."""
        
        alert = db.query(Alert).filter(Alert.id == alert_id).first()
        if not alert:
            raise ValueError(f"Alert {alert_id} not found")
        
        alert.status = status
        alert.reviewer_id = reviewer_id
        alert.reviewed_at = datetime.utcnow()
        alert.notes = notes or alert.notes
        
        db.commit()
        db.refresh(alert)
        
        # Log to audit trail
        if audit_service:
            audit_service.log_event(
                db=db,
                actor_id=reviewer_id,
                action="ALERT_REVIEWED",
                entity_type="Alert",
                entity_id=alert_id,
                payload={
                    "status": status,
                    "notes": notes
                }
            )
        
        logger.info(f"Alert {alert_id} reviewed with status: {status}")
        
        return AlertResponse.model_validate(alert)
    
    @staticmethod
    def get_alerts(
        db: Session,
        skip: int = 0,
        limit: int = 100,
        status: Optional[str] = None,
        severity: Optional[str] = None
    ) -> tuple[int, list[AlertResponse]]:
        """Get alerts with filtering."""
        query = db.query(Alert)
        
        if status:
            query = query.filter(Alert.status == status)
        
        if severity:
            query = query.filter(Alert.severity == severity)
        
        total = query.count()
        alerts = query.order_by(Alert.created_at.desc()).offset(skip).limit(limit).all()
        
        return total, [AlertResponse.model_validate(a) for a in alerts]
    
    @staticmethod
    def get_alert(db: Session, alert_id: str) -> Optional[AlertResponse]:
        """Get a single alert."""
        alert = db.query(Alert).filter(Alert.id == alert_id).first()
        return AlertResponse.model_validate(alert) if alert else None
