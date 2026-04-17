import uuid
from datetime import datetime
from typing import Optional, List
from sqlalchemy.orm import Session

from .model import Transaction
from .schema import TransactionCreate, TransactionResponse
from app.utils.ml import detector
from app.core.logging import get_logger
from app.modules.alert.service import AlertService
from app.modules.audit.service import AuditService
from app.core.config import settings

logger = get_logger(__name__)


class TransactionService:
    """Service for transaction operations."""
    
    @staticmethod
    def create_transaction(
        db: Session,
        transaction_data: TransactionCreate,
        audit_service: Optional['AuditService'] = None,
        user_id: str = "system"
    ) -> TransactionResponse:
        """Create a new transaction with anomaly detection."""
        
        # Generate ID
        transaction_id = str(uuid.uuid4())
        
        # Extract features and run anomaly detection
        is_anomalous, anomaly_score = detector.predict(transaction_data.model_dump())
        
        # Determine if flagged
        is_flagged = is_anomalous or anomaly_score > settings.ANOMALY_THRESHOLD
        
        # Create transaction record
        db_transaction = Transaction(
            id=transaction_id,
            external_transaction_id=transaction_data.external_transaction_id,
            account_id=transaction_data.account_id,
            wallet_type=transaction_data.wallet_type,
            transaction_type=transaction_data.transaction_type,
            merchant_category=transaction_data.merchant_category,
            amount=transaction_data.amount,
            currency=transaction_data.currency,
            country=transaction_data.country,
            ip_address=transaction_data.ip_address,
            device_id=transaction_data.device_id,
            account_age_days=transaction_data.account_age_days,
            transaction_frequency=transaction_data.transaction_frequency,
            is_international=transaction_data.is_international,
            anomaly_score=anomaly_score,
            is_flagged=is_flagged
        )
        
        db.add(db_transaction)
        db.commit()
        db.refresh(db_transaction)
        
        # Log to audit trail
        if audit_service:
            audit_service.log_event(
                db=db,
                actor_id=user_id,
                action="TRANSACTION_CREATED",
                entity_type="Transaction",
                entity_id=transaction_id,
                payload={
                    "amount": transaction_data.amount,
                    "is_flagged": is_flagged,
                    "anomaly_score": anomaly_score
                }
            )
        
        # Create alert if flagged
        if is_flagged:
            alert_service = AlertService()
            alert_service.create_alert(
                db=db,
                transaction_id=transaction_id,
                severity="high" if anomaly_score > 0.8 else "medium",
                reason=f"Anomaly detected (score: {anomaly_score:.2f})",
                audit_service=audit_service,
                user_id=user_id
            )
            logger.warning(
                f"Anomalous transaction detected: {transaction_id} "
                f"(score: {anomaly_score:.2f})"
            )
        
        return TransactionResponse.model_validate(db_transaction)
    
    @staticmethod
    def get_transactions(
        db: Session,
        skip: int = 0,
        limit: int = 100,
        is_flagged: Optional[bool] = None,
        account_id: Optional[str] = None
    ) -> tuple[int, List[TransactionResponse]]:
        """Get transactions with filtering."""
        query = db.query(Transaction)
        
        if is_flagged is not None:
            query = query.filter(Transaction.is_flagged == is_flagged)
        
        if account_id:
            query = query.filter(Transaction.account_id == account_id)
        
        total = query.count()
        transactions = query.order_by(Transaction.created_at.desc()).offset(skip).limit(limit).all()
        
        return total, [TransactionResponse.model_validate(t) for t in transactions]
    
    @staticmethod
    def get_transaction(db: Session, transaction_id: str) -> Optional[TransactionResponse]:
        """Get a single transaction."""
        transaction = db.query(Transaction).filter(
            Transaction.id == transaction_id
        ).first()
        
        return TransactionResponse.model_validate(transaction) if transaction else None
    
    @staticmethod
    def get_transaction_by_external_id(
        db: Session,
        external_id: str
    ) -> Optional[TransactionResponse]:
        """Get transaction by external ID."""
        transaction = db.query(Transaction).filter(
            Transaction.external_transaction_id == external_id
        ).first()
        
        return TransactionResponse.model_validate(transaction) if transaction else None
