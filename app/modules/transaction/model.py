from sqlalchemy import Column, String, Float, Integer, DateTime, Boolean
from sqlalchemy.sql import func

from app.core.database import Base


class Transaction(Base):
    """Transaction model."""
    __tablename__ = "transactions"
    
    id = Column(String, primary_key=True, index=True)
    external_transaction_id = Column(String, unique=True, index=True)
    account_id = Column(String, index=True)
    wallet_type = Column(String)  # e.g., "digital_wallet", "bank_account"
    transaction_type = Column(String)  # e.g., "transfer", "payment", "withdrawal"
    merchant_category = Column(String)
    amount = Column(Float)
    currency = Column(String, default="USD")
    country = Column(String)
    ip_address = Column(String)
    device_id = Column(String)
    account_age_days = Column(Integer, default=0)
    transaction_frequency = Column(Integer, default=0)  # transactions in last 24h
    is_international = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    anomaly_score = Column(Float, default=0.0)
    is_flagged = Column(Boolean, default=False)
    
    def __repr__(self):
        return f"<Transaction {self.id}>"
