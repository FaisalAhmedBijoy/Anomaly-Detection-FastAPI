# Quick Start Guide - AML Oversight System

## One-Command Setup

```bash
# 1. Navigate to project
cd /Users/faisal/Documents/RND/Anomaly-Detection-FastAPI

# 2. Create and activate virtual environment
python3 -m venv venv
source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Setup environment
cp .env.example .env

# 5. Run the application
uvicorn app.main:app --reload
```

## Access the Application

- **API Documentation**: http://localhost:8000/docs
- **Alternative Docs**: http://localhost:8000/redoc
- **Health Check**: http://localhost:8000/health

## First Test: Ingest a Transaction

```bash
curl -X POST http://localhost:8000/transactions/ingest \
  -H "Content-Type: application/json" \
  -d '{
    "external_transaction_id": "TXN001",
    "account_id": "ACC001",
    "wallet_type": "retail_wallet",
    "transaction_type": "wire_transfer",
    "merchant_category": "Finance",
    "amount": 50000.00,
    "currency": "USD",
    "country": "US",
    "ip_address": "192.168.1.1",
    "device_id": "DEV001",
    "account_age_days": 90
  }'
```

Expected Response (with flagged alert):
```json
{
  "transaction_id": 1,
  "anomaly_score": 0.85,
  "is_flagged": true,
  "alert_id": 1
}
```

## Verify Everything Works

```bash
# Check alerts
curl http://localhost:8000/alerts

# Get transaction details
curl http://localhost:8000/transactions/1

# Verify audit trail integrity
curl http://localhost:8000/audit/verify

# Review the alert
curl -X POST http://localhost:8000/alerts/1/review \
  -H "Content-Type: application/json" \
  -d '{
    "status": "approved",
    "reviewer_id": "REVIEWER001",
    "notes": "Verified legitimate transaction"
  }'

# View audit trail
curl http://localhost:8000/audit/trail
```

## Test Bulk Ingest

```bash
curl -X POST http://localhost:8000/transactions/bulk-ingest \
  -H "Content-Type: application/json" \
  -d '{
    "transactions": [
      {
        "external_transaction_id": "TXN002",
        "account_id": "ACC001",
        "wallet_type": "retail_wallet",
        "transaction_type": "payment",
        "amount": 250.00,
        "currency": "USD",
        "country": "US",
        "account_age_days": 365
      },
      {
        "external_transaction_id": "TXN003",
        "account_id": "ACC002",
        "wallet_type": "government_account",
        "transaction_type": "disbursement",
        "amount": 75000.00,
        "currency": "USD",
        "country": "US",
        "account_age_days": 730
      }
    ]
  }'
```

## Key Features to Explore

1. **Anomaly Detection**: High amounts from retail wallets are flagged
2. **Audit Trail**: Every action is logged with hash chain
3. **Alert Management**: Review alerts as approved/dismissed/escalated
4. **Integrity Verification**: Verify audit trail hasn't been tampered with

## Project Files Overview

- **app/main.py**: FastAPI application entry point
- **app/services/anomaly_service.py**: IsolationForest ML model
- **app/services/audit_service.py**: Immutable audit trail with hashing
- **app/services/alert_service.py**: Alert management and workflow
- **app/routers/**: API endpoints for transactions, alerts, audit
- **app/models/**: SQLAlchemy ORM models
- **app/schemas/**: Pydantic request/response schemas

## Troubleshooting

**Port Already in Use:**
```bash
uvicorn app.main:app --reload --port 8001
```

**Database Issues:**
```bash
# Fresh database
rm test.db
# Restart server - will recreate
```

**Import Errors:**
```bash
# Reinstall dependencies
pip install -r requirements.txt --force-reinstall
```

## Next Steps

1. Read [README.md](README.md) for detailed documentation
2. Read [PROJECT_STRUCTURE.txt](PROJECT_STRUCTURE.txt) for architecture overview
3. Explore [Interactive API Docs](http://localhost:8000/docs)
4. Test all endpoints and review the source code

## Key Concepts

### Real-Time Anomaly Detection
- Uses IsolationForest ML algorithm from scikit-learn
- Analyzes transaction features: amount, type, wallet, location, age
- Flags suspicious transactions instantly
- Extensible for custom models (LSTM, etc.)

### Immutable Audit Trail
- SHA-256 hash chain design
- Each record links to previous via cryptographic hash
- Tampering is immediately detectable
- All sensitive actions are logged

### Complete Workflows
- Ingest transaction → Auto-detect anomaly → Create alert → Review alert → Update status → Audit trail
- All steps create immutable audit entries

Happy exploring! 🚀
