from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional


class TransactionBase(BaseModel):
    """Base transaction schema."""
    external_transaction_id: str
    account_id: str
    wallet_type: str
    transaction_type: str
    merchant_category: str
    amount: float = Field(..., gt=0)
    currency: str = "USD"
    country: str
    ip_address: str
    device_id: str
    account_age_days: int = 0
    transaction_frequency: int = 0
    is_international: bool = False


class TransactionCreate(TransactionBase):
    """Schema for creating transaction."""
    pass


class TransactionResponse(TransactionBase):
    """Schema for transaction response."""
    id: str
    created_at: datetime
    anomaly_score: float
    is_flagged: bool
    
    class Config:
        from_attributes = True


class TransactionList(BaseModel):
    """Schema for transaction list response."""
    total: int
    items: list[TransactionResponse]


class BulkTransactionCreate(BaseModel):
    """Schema for bulk transaction creation."""
    transactions: list[TransactionCreate]
