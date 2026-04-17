from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.database import init_db, SessionLocal
from app.core.config import settings
from app.core.logging import get_logger
from app.modules.transaction import routes as transaction_routes
from app.modules.alert import routes as alert_routes
from app.modules.audit import routes as audit_routes
from app.utils.ml import detector

logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan context manager."""
    # Startup
    logger.info("Starting up AML Oversight System...")
    init_db()
    logger.info("Database initialized")
    
    # Train anomaly detection model with seed data
    db = SessionLocal()
    try:
        _train_detector_on_startup(db)
    finally:
        db.close()
    
    logger.info("Application started successfully")
    
    yield
    
    # Shutdown
    logger.info("Shutting down AML Oversight System...")


def _train_detector_on_startup(db):
    """Train the anomaly detector with seed transaction data."""
    from app.modules.transaction.model import Transaction
    
    # Get existing transactions or create seed data
    existing_transactions = db.query(Transaction).limit(100).all()
    
    if existing_transactions:
        transactions_data = [
            {
                "amount": t.amount,
                "account_age_days": t.account_age_days,
                "transaction_frequency": t.transaction_frequency,
                "merchant_category": t.merchant_category,
                "device_id": t.device_id,
                "is_international": t.is_international
            }
            for t in existing_transactions
        ]
        detector.train(transactions_data)
        logger.info(f"Detector trained on {len(transactions_data)} historical transactions")
    else:
        # Create seed data for training
        seed_transactions = [
            {
                "amount": 50 + (i % 1000),
                "account_age_days": 100 + i,
                "transaction_frequency": i % 20,
                "merchant_category": "retail" if i % 2 == 0 else "e_commerce",
                "device_id": f"device_{i % 10}",
                "is_international": False
            }
            for i in range(50)
        ]
        detector.train(seed_transactions)
        logger.info("Detector trained on seed data")


app = FastAPI(
    title="AML Oversight System",
    description="AI-Driven Oversight System for Real-Time Anomaly Detection and Immutable Audit Trail",
    version="1.0.0",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(transaction_routes.router)
app.include_router(alert_routes.router)
app.include_router(audit_routes.router)


@app.get("/health", tags=["health"])
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION
    }


@app.get("/", tags=["root"])
async def root():
    """Root endpoint."""
    return {
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "docs": "/docs",
        "health": "/health"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
