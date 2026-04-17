from sqlalchemy import Column, String, DateTime, Integer, ForeignKey, Boolean
from sqlalchemy.sql import func

from app.core.database import Base


class Alert(Base):
    """Alert model."""
    __tablename__ = "alerts"
    
    id = Column(String, primary_key=True, index=True)
    transaction_id = Column(String, ForeignKey("transactions.id"), index=True)
    severity = Column(String)  # "low", "medium", "high", "critical"
    reason = Column(String)
    status = Column(String, default="open")  # "open", "approved", "escalated", "dismissed"
    reviewer_id = Column(String, nullable=True)
    reviewed_at = Column(DateTime(timezone=True), nullable=True)
    notes = Column(String, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    def __repr__(self):
        return f"<Alert {self.id}>"
