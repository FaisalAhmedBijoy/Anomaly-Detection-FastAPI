import uuid
import json
from typing import Optional
from datetime import datetime
from sqlalchemy.orm import Session

from .model import AuditLog
from .schema import AuditLogResponse
from app.utils.hashing import chain_hash, verify_hash_chain
from app.core.logging import get_logger

logger = get_logger(__name__)


class AuditService:
    """Service for audit logging operations."""
    
    @staticmethod
    def log_event(
        db: Session,
        actor_id: str,
        action: str,
        entity_type: str,
        entity_id: str,
        payload: dict
    ) -> AuditLogResponse:
        """Log an audit event with hash-chain integrity."""
        
        audit_id = str(uuid.uuid4())
        payload_json = json.dumps(payload, default=str)
        
        # Get the last audit log to chain hashes
        last_log = db.query(AuditLog).order_by(
            AuditLog.timestamp.desc()
        ).first()
        
        previous_hash = last_log.current_hash if last_log else None
        
        # Create current hash by chaining
        current_data = {
            "actor_id": actor_id,
            "action": action,
            "entity_type": entity_type,
            "entity_id": entity_id,
            "payload": payload,
            "timestamp": datetime.utcnow().isoformat()
        }
        current_hash = chain_hash(previous_hash, current_data)
        
        # Create audit log entry
        db_log = AuditLog(
            id=audit_id,
            actor_id=actor_id,
            action=action,
            entity_type=entity_type,
            entity_id=entity_id,
            payload_json=payload_json,
            previous_hash=previous_hash,
            current_hash=current_hash
        )
        
        db.add(db_log)
        db.commit()
        db.refresh(db_log)
        
        logger.info(
            f"Audit event logged: {action} on {entity_type} {entity_id} "
            f"by {actor_id}"
        )
        
        return AuditLogResponse.model_validate(db_log)
    
    @staticmethod
    def get_audit_logs(
        db: Session,
        skip: int = 0,
        limit: int = 100,
        actor_id: Optional[str] = None,
        action: Optional[str] = None,
        entity_type: Optional[str] = None,
        entity_id: Optional[str] = None
    ) -> tuple[int, list[AuditLogResponse]]:
        """Get audit logs with filtering."""
        query = db.query(AuditLog)
        
        if actor_id:
            query = query.filter(AuditLog.actor_id == actor_id)
        
        if action:
            query = query.filter(AuditLog.action == action)
        
        if entity_type:
            query = query.filter(AuditLog.entity_type == entity_type)
        
        if entity_id:
            query = query.filter(AuditLog.entity_id == entity_id)
        
        total = query.count()
        logs = query.order_by(AuditLog.timestamp.desc()).offset(skip).limit(limit).all()
        
        return total, [AuditLogResponse.model_validate(log) for log in logs]
    
    @staticmethod
    def get_audit_log(db: Session, log_id: str) -> Optional[AuditLogResponse]:
        """Get a single audit log."""
        log = db.query(AuditLog).filter(AuditLog.id == log_id).first()
        return AuditLogResponse.model_validate(log) if log else None
    
    @staticmethod
    def verify_integrity(db: Session) -> tuple[bool, int, str]:
        """Verify the integrity of the entire hash-chain.
        
        Returns:
            (is_valid, total_records, message)
        """
        logs = db.query(AuditLog).order_by(AuditLog.timestamp.asc()).all()
        
        if not logs:
            return True, 0, "No audit logs to verify"
        
        # Convert to dict for verification
        log_dicts = [
            {
                "id": log.id,
                "actor_id": log.actor_id,
                "action": log.action,
                "entity_type": log.entity_type,
                "entity_id": log.entity_id,
                "payload_json": log.payload_json,
                "timestamp": log.timestamp.isoformat(),
                "previous_hash": log.previous_hash,
                "current_hash": log.current_hash
            }
            for log in logs
        ]
        
        # Verify the chain
        is_valid = verify_hash_chain(log_dicts)
        
        if is_valid:
            message = f"Hash chain verified successfully for {len(logs)} records"
        else:
            message = "Hash chain verification FAILED - possible tampering detected"
            logger.error(message)
        
        return is_valid, len(logs), message
