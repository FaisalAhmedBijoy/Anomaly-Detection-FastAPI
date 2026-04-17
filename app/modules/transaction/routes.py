from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user
from .schema import TransactionCreate, TransactionResponse, TransactionList, BulkTransactionCreate
from .service import TransactionService
from app.modules.audit.service import AuditService

router = APIRouter(
    prefix="/transactions",
    tags=["transactions"],
)


@router.post("/ingest", response_model=TransactionResponse)
def ingest_transaction(
    transaction_data: TransactionCreate,
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user)
):
    """Ingest a single transaction."""
    audit_service = AuditService()
    return TransactionService.create_transaction(
        db=db,
        transaction_data=transaction_data,
        audit_service=audit_service,
        user_id=user_id
    )


@router.post("/bulk-ingest")
def bulk_ingest_transactions(
    bulk_data: BulkTransactionCreate,
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user)
):
    """Ingest multiple transactions."""
    audit_service = AuditService()
    results = []
    
    for transaction_data in bulk_data.transactions:
        try:
            result = TransactionService.create_transaction(
                db=db,
                transaction_data=transaction_data,
                audit_service=audit_service,
                user_id=user_id
            )
            results.append({"status": "success", "data": result})
        except Exception as e:
            results.append({
                "status": "error",
                "error": str(e),
                "external_id": transaction_data.external_transaction_id
            })
    
    return {
        "total": len(bulk_data.transactions),
        "successful": sum(1 for r in results if r["status"] == "success"),
        "failed": sum(1 for r in results if r["status"] == "error"),
        "results": results
    }


@router.get("", response_model=TransactionList)
def list_transactions(
    skip: int = 0,
    limit: int = 100,
    is_flagged: bool = None,
    account_id: str = None,
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user)
):
    """List transactions with filtering."""
    total, transactions = TransactionService.get_transactions(
        db=db,
        skip=skip,
        limit=limit,
        is_flagged=is_flagged,
        account_id=account_id
    )
    return {"total": total, "items": transactions}


@router.get("/{transaction_id}", response_model=TransactionResponse)
def get_transaction(
    transaction_id: str,
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user)
):
    """Get transaction details."""
    transaction = TransactionService.get_transaction(db=db, transaction_id=transaction_id)
    
    if not transaction:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Transaction not found"
        )
    
    return transaction
