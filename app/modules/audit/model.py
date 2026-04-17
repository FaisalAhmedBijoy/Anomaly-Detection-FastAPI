from sqlalchemy import Column, String, DateTime, Text
from sqlalchemy.sql import func

from app.core.database import Base


class AuditLog(Base):
    """Audit log model with hash-chain for immutability."""
    __tablename__ = "audit_logs"
    
    id = Column(String, primary_key=True, index=True)
    actor_id = Column(String, index=True)
    action = Column(String)
    entity_type = Column(String)
    entity_id = Column(String, index=True)
    payload_json = Column(Text)  # JSON string of event payload
    timestamp = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    previous_hash = Column(String, nullable=True)
    current_hash = Column(String, unique=True, index=True)
    
    def __repr__(self):
        return f"<AuditLog {self.id}>"
